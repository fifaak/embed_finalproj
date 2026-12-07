// ============================================================================
// SleepGuardian G31 — ESP32-S3 #2 Standalone Gateway Firmware (Zero Docker)
//
// Runs on ESP32-S3 DevKitC-1 N16R8 inside the Gateway 3D-printed enclosure:
//   - WIFI_AP_STA: SoftAP (192.168.4.1) for Sensor Nodes + STA Wi-Fi for Cloud
//   - Embedded MQTT Broker (:1883 via PicoMQTT) with allow-list & auth (M3/E5)
//   - I2C Room Sensors: ENS160+AHT21 + BH1750 polled every 5 s (M1)
//   - Local SG90 Alert Flag via Direct LEDC PWM on GPIO2 (0..70 deg, 600 ms release) (M2)
//   - Closed-Loop Policy Engine: 20/30s talking_alarm -> local SG90 + Alert (M4)
//   - Commit-before-ACK cumulative app ACK + (node_id, boot_id, seq) dedup (E4)
//   - Direct ThingSpeak MQTT TLS :8883 + Discord/Telegram HTTPS outbox (M5/M6/E5)
//   - HTTP REST API (:80) for Next.js Dashboard (DATA_SOURCE=gateway)
// ============================================================================

#include <Arduino.h>
#include <WiFi.h>
#include <Wire.h>
#include <WebServer.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <LittleFS.h>
#include <PicoMQTT.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <time.h>
#include <math.h>
#include <algorithm>

#include "gateway_config.h"
#include "types.h"
#include "tls_roots.h"
#include "gateway_web.h"
#include "gateway_3d.h"

#if __has_include("secrets.h")
#include "secrets.h"
#else
#warning "include/secrets.h not found — compiling with placeholder credentials."
#include "secrets.h.example"
#endif

// Fallbacks if an older secrets.h is present
#ifndef GW_AP_SSID
#define GW_AP_SSID "SleepGuardian-GW"
#endif
#ifndef GW_AP_PASSWORD
#define GW_AP_PASSWORD "sleepguardian123"
#endif
#ifndef STA_WIFI_SSID
#define STA_WIFI_SSID ""
#endif
#ifndef STA_WIFI_PASSWORD
#define STA_WIFI_PASSWORD ""
#endif
#ifndef THINGSPEAK_CHANNEL_ID
#define THINGSPEAK_CHANNEL_ID ""
#endif
#ifndef THINGSPEAK_MQTT_CLIENT_ID
#define THINGSPEAK_MQTT_CLIENT_ID ""
#endif
#ifndef THINGSPEAK_MQTT_USERNAME
#define THINGSPEAK_MQTT_USERNAME ""
#endif
#ifndef THINGSPEAK_MQTT_PASSWORD
#define THINGSPEAK_MQTT_PASSWORD ""
#endif
#ifndef DISCORD_BOT_TOKEN
#define DISCORD_BOT_TOKEN ""
#endif
#ifndef DISCORD_CHANNEL_ID
#define DISCORD_CHANNEL_ID ""
#endif
#ifndef TELEGRAM_BOT_TOKEN
#define TELEGRAM_BOT_TOKEN ""
#endif
#ifndef TELEGRAM_CHAT_ID
#define TELEGRAM_CHAT_ID ""
#endif

// ============================================================================
// Data Structures (PSRAM-backed rings & per-node state)
// ============================================================================
struct TelemetryRecord {
    int64_t ts_ms;
    int64_t rx_ms;
    char node_id[20];
    char boot_id[16];
    uint32_t seq;
    uint8_t muted;
    SoundLabelId label;
    float p_snore;
    float p_talking_alarm;
    float p_ambient;
    float rms_dbfs;
    uint8_t presence;
    float ax, ay, az;
    uint32_t motion_count;
    float motion_rms_g;
    uint8_t replayed;
};

struct NodeState {
    bool in_use;
    char node_id[20];
    char boot_id[16];
    char fw_version[28];
    char model_version[24];
    int64_t boot_ts_ms;
    int64_t last_seen_ms;
    uint32_t max_seq;
    uint64_t seen_mask;       // Bitmask for last 64 seq numbers (strict dedup)
    uint8_t muted;
    uint8_t presence;
    int16_t rssi;
    uint16_t free_heap_kb;
    uint16_t backlog;
    SoundLabelId last_label;
    float last_p_snore;
    float last_p_alarm;
    float last_p_ambient;
    float last_rms_dbfs;
    float ax, ay, az;
    uint32_t last_motion_count;
    float last_motion_rms_g;
    char hw_json[256];

    // Delivery counters (E4)
    uint32_t packets_rx;
    uint32_t dups_dropped;
    uint32_t out_of_order;
    uint32_t malformed_rejected;
    uint32_t acks_sent;
    uint32_t replayed_cnt;
    uint32_t seq_gaps;
    float lat_ring[GW_LAT_SAMPLES];
    uint16_t lat_count;
    uint16_t lat_head;

    // Policy cooldowns (seconds since boot)
    uint32_t last_snore_evt_s;
    uint32_t last_alarm_evt_s;
};

struct EventRecord {
    char id[32];
    int64_t ts_ms;
    char node_id[20];
    char type[16];       // "sound_alert" | "snore_marker"
    char label[20];
    float confidence;
    char detail[96];
    char notify_status[24]; // "queued" | "sent" | "not_applicable"
    char servo[12];         // "raised" | "none"
    int64_t acked_at_ms;
};

enum OutboxTarget : uint8_t {
    TARGET_THINGSPEAK = 0,
    TARGET_DISCORD = 1,
    TARGET_TELEGRAM = 2
};

struct OutboxItem {
    bool in_use;
    OutboxTarget target;
    uint8_t attempts;
    char event_id[32];
    char title[64];
    char body[320];
};

// --- Allow-list ---
static const char* kAllowedNodes[] = {
    "node-01", "node-02", "node-03", "node-sim-01", "node-sim-02"
};

// --- Global Mutexes & Buffers ---
static SemaphoreHandle_t mI2c   = nullptr;
static SemaphoreHandle_t mState = nullptr;

static NodeState*       g_nodes   = nullptr;
static EnvSnapshot*     g_envRing = nullptr;
static TelemetryRecord* g_telRing = nullptr;
static EventRecord*     g_events  = nullptr;
static OutboxItem*      g_outbox  = nullptr;

static uint32_t g_envHead = 0, g_envCount = 0;
static uint32_t g_telHead = 0, g_telCount = 0;
static uint32_t g_evtHead = 0, g_evtCount = 0;
static uint32_t g_evtCounter = 0;

// Gateway Hardware Detection Flags
static bool g_hasBh1750 = false;
static bool g_hasAht21 = false;
static bool g_hasPca9685 = false;
static uint8_t g_ens160Addr = 0;
static EnvSnapshot g_latestEnv{0, NAN, NAN, NAN, -1, -1, -1};

// Flag Actuator State
static volatile bool g_flagRaised = false;
static int64_t g_flagSinceMs = 0;
static char g_flagEventId[32] = "";
static char g_flagReason[64] = "boot_rest";

// Cloud / Uplink Health
static volatile bool g_staConnected = false;
static volatile bool g_cloudConnected = false;
static volatile bool g_notifyReachable = false;
static uint32_t g_tsSentCount = 0;
static uint32_t g_notifySentCount = 0;
static int64_t g_lastTsPushMs = 0;
static int64_t g_lastNotifySentMs = 0;
static uint32_t g_bootMillis = 0;

static WebServer g_http(GW_HTTP_PORT);

// ============================================================================
// Time & Utility Helpers
// ============================================================================
// Returns the current time in ms: UTC epoch if the clock is set (NTP), otherwise
// millis() since boot. Callers must tolerate either time base.
static int64_t nowMs() {
    struct timeval tv{};
    gettimeofday(&tv, nullptr);
    if (tv.tv_sec >= static_cast<time_t>(GW_MIN_VALID_EPOCH_SEC)) {
        return static_cast<int64_t>(tv.tv_sec) * 1000LL + (tv.tv_usec / 1000LL);
    }
    return static_cast<int64_t>(millis());
}

// Returns true if `s` is non-null and non-empty.
static bool hasStr(const char* s) { return s != nullptr && s[0] != '\0'; }
// Config checks: return true when the required secrets.h values are set for
// ThingSpeak (this one), Discord, Telegram, or any notifier (the next four).
static bool cloudConfigured() {
    return hasStr(THINGSPEAK_CHANNEL_ID) && hasStr(THINGSPEAK_MQTT_USERNAME) && hasStr(THINGSPEAK_MQTT_PASSWORD);
}
static bool discordConfigured() { return hasStr(DISCORD_BOT_TOKEN) && hasStr(DISCORD_CHANNEL_ID); }
static bool telegramConfigured() { return hasStr(TELEGRAM_BOT_TOKEN) && hasStr(TELEGRAM_CHAT_ID); }
static bool notifyConfigured() { return discordConfigured() || telegramConfigured(); }

// Returns true if `nodeId` is in the kAllowedNodes allow-list (M3/E5).
static bool isNodeAllowed(const char* nodeId) {
    if (!hasStr(nodeId)) return false;
    for (const char* allowed : kAllowedNodes) {
        if (strcmp(nodeId, allowed) == 0) return true;
    }
    return false;
}

// Returns the p-th percentile (0-100) of up to GW_LAT_SAMPLES values in `arr`
// (sorted copy, nearest rank), rounded to 2 decimals. Returns 0 if `count` is 0.
static float calcPercentile(const float* arr, uint16_t count, float p) {
    if (count == 0) return 0.0f;
    float tmp[GW_LAT_SAMPLES];
    const uint16_t n = (count > GW_LAT_SAMPLES) ? GW_LAT_SAMPLES : count;
    memcpy(tmp, arr, n * sizeof(float));
    std::sort(tmp, tmp + n);
    int idx = static_cast<int>(roundf((p / 100.0f) * static_cast<float>(n - 1)));
    if (idx < 0) idx = 0;
    if (idx >= n) idx = n - 1;
    return roundf(tmp[idx] * 100.0f) / 100.0f;
}

// ============================================================================
// Low-Level I2C & Gateway Sensor Drivers (ENS160 + AHT21 + BH1750 + PCA9685)
// ============================================================================
// Returns true if a device ACKs at the given 7-bit I2C address.
// Does not take mI2c — caller is responsible for bus locking.
static bool i2cProbe(uint8_t addr) {
    Wire.beginTransmission(addr);
    return Wire.endTransmission() == 0;
}

// Writes one byte `val` to register `reg` of device `addr`. Returns true on ACK.
// Does not take mI2c — caller is responsible for bus locking.
static bool i2cWriteReg(uint8_t addr, uint8_t reg, uint8_t val) {
    Wire.beginTransmission(addr);
    Wire.write(reg);
    Wire.write(val);
    return Wire.endTransmission() == 0;
}

// Puts the PCA9685 to sleep, sets the 50 Hz servo prescaler, then wakes it with
// auto-increment. No-op if not detected. Does not take mI2c (called from setup).
static void pca9685Init() {
    if (!g_hasPca9685) return;
    i2cWriteReg(GW_PCA9685_ADDR, 0x00, 0x10); // Sleep
    i2cWriteReg(GW_PCA9685_ADDR, 0xFE, 121);  // 50 Hz prescaler
    i2cWriteReg(GW_PCA9685_ADDR, 0x00, 0x20); // Wake + auto-increment
    delay(5);
}

// Sets the PCA9685 servo channel (GW_PCA9685_SERVO_CH, despite the name) to turn
// on at tick 0 and off at `offTick` (0-4095). 0 stops the pulse. No-op if not detected.
static void pca9685SetCh0(uint16_t offTick) {
    if (!g_hasPca9685) return;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return;
    Wire.beginTransmission(GW_PCA9685_ADDR);
    Wire.write(static_cast<uint8_t>(0x06 + 4 * GW_PCA9685_SERVO_CH)); // LEDn_ON_L (CH4 = 0x16)
    Wire.write(0);
    Wire.write(0);
    Wire.write(static_cast<uint8_t>(offTick & 0xFF));
    Wire.write(static_cast<uint8_t>((offTick >> 8) & 0x0F));
    Wire.endTransmission();
    xSemaphoreGive(mI2c);
}

// Configures LEDC channels 0/1/2 and attaches them to the Gateway R/G/B LED pins.
static void gwLedInit() {
    ledcSetup(0, GW_LED_PWM_FREQ_HZ, GW_LED_PWM_RES_BITS);
    ledcSetup(1, GW_LED_PWM_FREQ_HZ, GW_LED_PWM_RES_BITS);
    ledcSetup(2, GW_LED_PWM_FREQ_HZ, GW_LED_PWM_RES_BITS);
    ledcAttachPin(GW_PIN_LED_R, 0);
    ledcAttachPin(GW_PIN_LED_G, 1);
    ledcAttachPin(GW_PIN_LED_B, 2);
}

// Sets the Gateway RGB LED colour (0-255 per channel); inverts for common-anode.
static void gwLedSetRgb(uint8_t r, uint8_t g, uint8_t b) {
    if (GW_LED_COMMON_ANODE) { r = 255 - r; g = 255 - g; b = 255 - b; }
    ledcWrite(0, r);
    ledcWrite(1, g);
    ledcWrite(2, b);
}

// Attaches the buzzer pin to its LEDC channel and starts silent.
static void gwBuzzerInit() {
    ledcSetup(GW_BUZZER_LEDC_CH, GW_BUZZER_FREQ_HZ, 8);
    ledcAttachPin(GW_PIN_BUZZER, GW_BUZZER_LEDC_CH);
    ledcWrite(GW_BUZZER_LEDC_CH, 0);
}

// Beeps `count` times (`onMs` on, `offMs` gap). Blocks the caller for the whole pattern.
static void gwBuzzerBeep(uint8_t count, uint16_t onMs = 150, uint16_t offMs = 90) {
    for (uint8_t i = 0; i < count; ++i) {
        ledcWriteTone(GW_BUZZER_LEDC_CH, GW_BUZZER_FREQ_HZ);
        vTaskDelay(pdMS_TO_TICKS(onMs));
        ledcWriteTone(GW_BUZZER_LEDC_CH, 0);
        ledcWrite(GW_BUZZER_LEDC_CH, 0);
        if (i + 1 < count) vTaskDelay(pdMS_TO_TICKS(offMs));
    }
}

// Sets up the direct 50 Hz / 14-bit LEDC PWM for the SG90 and initialises the
// optional PCA9685 driver.
static void servoInit() {
    ledcSetup(GW_SERVO_LEDC_CH, 50, 14);
    ledcAttachPin(GW_PIN_SERVO_DIRECT, GW_SERVO_LEDC_CH);
    pca9685Init();
}

// Moves the SG90 alert flag up/down (angle clamped to 0-70 deg) via both direct PWM
// and PCA9685, records flag state/event/reason, releases PWM after GW_SERVO_RELEASE_MS,
// then gives LED + buzzer feedback. Blocks for the release delay (and beeps when raised).
static void setFlagPosition(bool up, const char* eventId, const char* reason) {
    const int angle = up ? GW_SERVO_ANGLE_UP : GW_SERVO_ANGLE_DOWN;
    const int clamped = (angle < 0) ? 0 : ((angle > 70) ? 70 : angle);
    const float pulseUs = 500.0f + (static_cast<float>(clamped) / 180.0f) * 1900.0f;
    const uint32_t ledcDuty = static_cast<uint32_t>((pulseUs / 20000.0f) * 16384.0f);
    const uint16_t pcaTicks = static_cast<uint16_t>((pulseUs / 20000.0f) * 4096.0f);

    ledcWrite(GW_SERVO_LEDC_CH, ledcDuty);
    pca9685SetCh0(pcaTicks);

    g_flagRaised = up;
    g_flagSinceMs = nowMs();
    strncpy(g_flagEventId, eventId ? eventId : "", sizeof(g_flagEventId) - 1);
    strncpy(g_flagReason, reason ? reason : "", sizeof(g_flagReason) - 1);

    Serial.printf("[GW-SERVO] Flag -> %s (%d deg, reason=%s)\n",
                  up ? "RAISED" : "DOWN", clamped, g_flagReason);

    // Release PWM after reaching angle to prevent buzz/heat (M7)
    vTaskDelay(pdMS_TO_TICKS(GW_SERVO_RELEASE_MS));
    ledcWrite(GW_SERVO_LEDC_CH, 0);
    pca9685SetCh0(0);

    // Audible & visual feedback on Gateway LED (GPIO4/5/6) + Buzzer (GPIO1)
    if (up) {
        gwLedSetRgb(255, 60, 0);
        gwBuzzerBeep(2, 160, 90);
    } else {
        ledcWriteTone(GW_BUZZER_LEDC_CH, 0);
        ledcWrite(GW_BUZZER_LEDC_CH, 0);
        gwLedSetRgb(0, 180, 40);
    }
}

// Triggers an AHT21 measurement, waits ~85 ms, and returns temperature (°C) and
// humidity (%RH). Returns false if absent, busy, the mutex times out, or I2C fails.
static bool readAht21(float& tempC, float& rhPct) {
    if (!g_hasAht21) return false;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    Wire.beginTransmission(GW_AHT21_ADDR);
    Wire.write(0xAC); Wire.write(0x33); Wire.write(0x00);
    bool txOk = (Wire.endTransmission() == 0);
    xSemaphoreGive(mI2c);
    if (!txOk) return false;

    vTaskDelay(pdMS_TO_TICKS(85));

    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    uint8_t b[6] = {0};
    bool rxOk = (Wire.requestFrom(static_cast<int>(GW_AHT21_ADDR), 6) == 6);
    if (rxOk) {
        for (int i = 0; i < 6; ++i) b[i] = Wire.read();
    }
    xSemaphoreGive(mI2c);
    if (!rxOk || (b[0] & 0x80)) return false;

    const uint32_t rawRh = (static_cast<uint32_t>(b[1]) << 12) | (static_cast<uint32_t>(b[2]) << 4) | (b[3] >> 4);
    const uint32_t rawT  = (static_cast<uint32_t>(b[3] & 0x0F) << 16) | (static_cast<uint32_t>(b[4]) << 8) | b[5];
    rhPct = (static_cast<float>(rawRh) * 100.0f) / 1048576.0f;
    tempC = (static_cast<float>(rawT) * 200.0f) / 1048576.0f - 50.0f;
    return true;
}

// Writes temperature/humidity compensation (if valid), then reads AQI, TVOC (ppb)
// and eCO2 (ppm) from the ENS160. Returns true only if the read succeeded and
// eCO2 >= 400 (sensor warmed up).
static bool readEns160(float compTempC, float compRhPct, int8_t& aqi, int16_t& tvoc, int16_t& eco2) {
    if (g_ens160Addr == 0) return false;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;

    if (!isnan(compTempC) && !isnan(compRhPct)) {
        const uint16_t tIn = static_cast<uint16_t>((compTempC + 273.15f) * 64.0f);
        const uint16_t hIn = static_cast<uint16_t>(compRhPct * 512.0f);
        Wire.beginTransmission(g_ens160Addr);
        Wire.write(0x13);
        Wire.write(tIn & 0xFF); Wire.write(tIn >> 8);
        Wire.write(hIn & 0xFF); Wire.write(hIn >> 8);
        Wire.endTransmission();
    }

    Wire.beginTransmission(g_ens160Addr);
    Wire.write(0x21);
    bool ok = (Wire.endTransmission(false) == 0 && Wire.requestFrom(static_cast<int>(g_ens160Addr), 5) == 5);
    if (ok) {
        aqi = static_cast<int8_t>(Wire.read() & 0x07);
        uint8_t tvocL = Wire.read(), tvocH = Wire.read();
        uint8_t eco2L = Wire.read(), eco2H = Wire.read();
        tvoc = static_cast<int16_t>((tvocH << 8) | tvocL);
        eco2 = static_cast<int16_t>((eco2H << 8) | eco2L);
    }
    xSemaphoreGive(mI2c);
    return ok && eco2 >= 400;
}

// Starts a one-time high-res BH1750 measurement, waits ~130 ms and returns light in lux.
// Returns false if absent, the mutex times out, or I2C fails.
static bool readBh1750(float& lux) {
    if (!g_hasBh1750) return false;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    Wire.beginTransmission(GW_BH1750_ADDR);
    Wire.write(0x20);
    bool txOk = (Wire.endTransmission() == 0);
    xSemaphoreGive(mI2c);
    if (!txOk) return false;

    vTaskDelay(pdMS_TO_TICKS(130));

    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    bool rxOk = (Wire.requestFrom(static_cast<int>(GW_BH1750_ADDR), 2) == 2);
    if (rxOk) {
        const uint16_t raw = (static_cast<uint16_t>(Wire.read()) << 8) | Wire.read();
        lux = static_cast<float>(raw) / 1.2f;
    }
    xSemaphoreGive(mI2c);
    return rxOk;
}

static bool g_i2cBusHealthy = true;

// Checks SDA/SCL idle levels (tries 9-clock bus recovery if SDA is stuck LOW),
// starts Wire, and if the bus is healthy scans it and detects/initialises
// ENS160, AHT21, BH1750 and PCA9685. If the bus is still stuck, marks it unhealthy
// and returns early so Wi-Fi can still boot. Called from setup() without mI2c.
static void initGatewayI2c() {
    // Check raw I2C line state before Wire.begin so a stuck-LOW bus never hangs boot
    pinMode(GW_I2C_SDA, INPUT_PULLUP);
    pinMode(GW_I2C_SCL, INPUT_PULLUP);
    delay(5);
    int sdaLevel = digitalRead(GW_I2C_SDA);
    int sclLevel = digitalRead(GW_I2C_SCL);
    Serial.printf("[GW-I2C] Bus idle check: SDA(GPIO%d)=%s SCL(GPIO%d)=%s\n",
                  GW_I2C_SDA, sdaLevel ? "HIGH" : "LOW!",
                  GW_I2C_SCL, sclLevel ? "HIGH" : "LOW!");

    if (sdaLevel == LOW && sclLevel == HIGH) {
        // Attempt standard 9-clock I2C bus recovery
        pinMode(GW_I2C_SCL, OUTPUT);
        for (int i = 0; i < 9; ++i) {
            digitalWrite(GW_I2C_SCL, LOW);  delayMicroseconds(5);
            digitalWrite(GW_I2C_SCL, HIGH); delayMicroseconds(5);
        }
        pinMode(GW_I2C_SCL, INPUT_PULLUP);
        delay(2);
        sdaLevel = digitalRead(GW_I2C_SDA);
        sclLevel = digitalRead(GW_I2C_SCL);
        Serial.printf("[GW-I2C] After 9-clk recovery: SDA=%s SCL=%s\n",
                      sdaLevel ? "HIGH" : "LOW!", sclLevel ? "HIGH" : "LOW!");
    }

    Wire.begin(GW_I2C_SDA, GW_I2C_SCL, GW_I2C_CLOCK_HZ);
    Wire.setTimeOut(15);
    delay(25);

    if (sdaLevel == LOW || sclLevel == LOW) {
        g_i2cBusHealthy = false;
        Serial.println("[GW-I2C] ERROR: Bus stuck LOW (check PCA9685 VCC=3.3V, GND, SDA/SCL) — skipping full scan so Wi-Fi still boots");
        return;
    }
    g_i2cBusHealthy = true;

    Serial.printf("[GW-I2C] Scan (SDA=%d SCL=%d): ", GW_I2C_SDA, GW_I2C_SCL);
    int found = 0;
    for (uint8_t a = 1; a < 127; ++a) {
        if (i2cProbe(a)) {
            Serial.printf("0x%02X ", a);
            found++;
        }
    }
    if (found == 0) Serial.print("(none)");
    Serial.println();

    g_hasBh1750  = i2cProbe(GW_BH1750_ADDR);
    g_hasAht21   = i2cProbe(GW_AHT21_ADDR);
    g_hasPca9685 = i2cProbe(GW_PCA9685_ADDR);
    if (i2cProbe(GW_ENS160_ADDR_PRIMARY)) g_ens160Addr = GW_ENS160_ADDR_PRIMARY;
    else if (i2cProbe(GW_ENS160_ADDR_FALLBACK)) g_ens160Addr = GW_ENS160_ADDR_FALLBACK;

    if (g_ens160Addr != 0) {
        i2cWriteReg(g_ens160Addr, 0x10, 0x02);
        Serial.printf("[GW-ENV] ENS160 @0x%02X standard mode\n", g_ens160Addr);
    }
    if (g_hasAht21) {
        Wire.beginTransmission(GW_AHT21_ADDR);
        Wire.write(0xBE); Wire.write(0x08); Wire.write(0x00);
        Wire.endTransmission();
        Serial.println("[GW-ENV] AHT21 @0x38 ready");
    }
    if (g_hasBh1750)  Serial.println("[GW-ENV] BH1750 @0x23 ready");
    if (g_hasPca9685) Serial.println("[GW-ACT] PCA9685 @0x40 ready");
}

// ============================================================================
// State Helpers, LittleFS Persistence & Outbox Queue
// ============================================================================
// Returns the NodeState for `nodeId`, allocating a free slot if new.
// Returns nullptr if all GW_MAX_NODES slots are used. Caller must hold mState.
static NodeState* findOrCreateNodeLocked(const char* nodeId) {
    for (int i = 0; i < GW_MAX_NODES; ++i) {
        if (g_nodes[i].in_use && strcmp(g_nodes[i].node_id, nodeId) == 0) return &g_nodes[i];
    }
    for (int i = 0; i < GW_MAX_NODES; ++i) {
        if (!g_nodes[i].in_use) {
            memset(&g_nodes[i], 0, sizeof(NodeState));
            g_nodes[i].in_use = true;
            strncpy(g_nodes[i].node_id, nodeId, sizeof(g_nodes[i].node_id) - 1);
            return &g_nodes[i];
        }
    }
    return nullptr;
}

// Adds an item to the first free outbox slot for uplink_task to send.
// Returns false if the outbox is full. Caller must hold mState.
static bool enqueueOutboxLocked(OutboxTarget target, const char* eventId, const char* title, const char* body) {
    for (int i = 0; i < GW_OUTBOX_CAP; ++i) {
        if (!g_outbox[i].in_use) {
            g_outbox[i].in_use = true;
            g_outbox[i].target = target;
            g_outbox[i].attempts = 0;
            strncpy(g_outbox[i].event_id, eventId ? eventId : "", sizeof(g_outbox[i].event_id) - 1);
            strncpy(g_outbox[i].title, title ? title : "", sizeof(g_outbox[i].title) - 1);
            strncpy(g_outbox[i].body, body ? body : "", sizeof(g_outbox[i].body) - 1);
            return true;
        }
    }
    return false;
}

// Serialises the event ring (oldest first) to /events.json on LittleFS.
// Takes mState itself — do not call while holding it.
static void persistEventsToFlash() {
    JsonDocument doc;
    JsonArray arr = doc.to<JsonArray>();
    if (xSemaphoreTake(mState, pdMS_TO_TICKS(100)) != pdTRUE) return;
    const uint32_t n = (g_evtCount < GW_EVENTS_CAP) ? g_evtCount : GW_EVENTS_CAP;
    const uint32_t start = (g_evtHead + GW_EVENTS_CAP - n) % GW_EVENTS_CAP;
    for (uint32_t i = 0; i < n; ++i) {
        const EventRecord& e = g_events[(start + i) % GW_EVENTS_CAP];
        JsonObject o = arr.add<JsonObject>();
        o["id"] = e.id;
        o["ts"] = e.ts_ms;
        o["node_id"] = e.node_id;
        o["type"] = e.type;
        o["label"] = e.label;
        o["confidence"] = e.confidence;
        o["detail"] = e.detail;
        o["telegram"] = e.notify_status;
        o["servo"] = e.servo;
        o["acked_at"] = e.acked_at_ms;
    }
    xSemaphoreGive(mState);

    File f = LittleFS.open("/events.json", "w");
    if (f) {
        serializeJson(doc, f);
        f.close();
    }
}

// Restores events from /events.json into the event ring at boot (no-op if missing).
// Called from setup() before tasks start, so it does not take mState.
static void loadEventsFromFlash() {
    if (!LittleFS.exists("/events.json")) return;
    File f = LittleFS.open("/events.json", "r");
    if (!f) return;
    JsonDocument doc;
    if (deserializeJson(doc, f) == DeserializationError::Ok && doc.is<JsonArray>()) {
        for (JsonObject o : doc.as<JsonArray>()) {
            EventRecord& e = g_events[g_evtHead];
            memset(&e, 0, sizeof(EventRecord));
            strncpy(e.id, o["id"] | "", sizeof(e.id) - 1);
            e.ts_ms = o["ts"] | 0LL;
            strncpy(e.node_id, o["node_id"] | "", sizeof(e.node_id) - 1);
            strncpy(e.type, o["type"] | "system", sizeof(e.type) - 1);
            strncpy(e.label, o["label"] | "", sizeof(e.label) - 1);
            e.confidence = o["confidence"] | 0.0f;
            strncpy(e.detail, o["detail"] | "", sizeof(e.detail) - 1);
            strncpy(e.notify_status, o["telegram"] | "not_applicable", sizeof(e.notify_status) - 1);
            strncpy(e.servo, o["servo"] | "none", sizeof(e.servo) - 1);
            e.acked_at_ms = o["acked_at"] | 0LL;
            g_evtHead = (g_evtHead + 1) % GW_EVENTS_CAP;
            if (g_evtCount < GW_EVENTS_CAP) g_evtCount++;
            g_evtCounter++;
        }
        Serial.printf("[GW-FS] Restored %u events from LittleFS\n", static_cast<unsigned>(g_evtCount));
    }
    f.close();
}

// ============================================================================
// Closed-Loop Policy Engine (M4)
// ============================================================================
// Closed-loop policy for one committed telemetry record (skipped when muted):
//   - snore >= GW_SNORE_CONF_MIN: log a snore_marker event (cooldown), never raises the flag.
//   - talking_alarm >= GW_ALARM_CONF_MIN in >= GW_ALARM_MIN_HITS of the last
//     GW_ALARM_WINDOW_S seconds (optionally requiring presence), outside the cooldown:
//     log a sound_alert, queue Discord/Telegram alerts and raise the SG90 flag.
// Persists events to flash when they change.
static void evaluatePolicy(const char* nodeId, const TelemetryRecord& rec) {
    if (rec.muted) return;

    const uint32_t upS = millis() / 1000UL;
    bool shouldRaiseFlag = false;
    char alertEvtId[32] = "";
    char alertDetail[96] = "";
    bool eventsChanged = false;

    if (xSemaphoreTake(mState, pdMS_TO_TICKS(100)) != pdTRUE) return;
    NodeState* ns = findOrCreateNodeLocked(nodeId);
    if (!ns) {
        xSemaphoreGive(mState);
        return;
    }

    // 1. Snore: informational marker only (NEVER raises SG90 flag)
    if (rec.label == LABEL_SNORE && rec.p_snore >= GW_SNORE_CONF_MIN) {
        if (ns->last_snore_evt_s == 0 || (upS - ns->last_snore_evt_s) >= GW_SNORE_COOLDOWN_S) {
            ns->last_snore_evt_s = upS;
            EventRecord& e = g_events[g_evtHead];
            memset(&e, 0, sizeof(EventRecord));
            snprintf(e.id, sizeof(e.id), "snore-%s-%u", nodeId, static_cast<unsigned>(++g_evtCounter));
            e.ts_ms = rec.rx_ms;
            strncpy(e.node_id, nodeId, sizeof(e.node_id) - 1);
            strcpy(e.type, "snore_marker");
            strcpy(e.label, "snore");
            e.confidence = rec.p_snore;
            strcpy(e.detail, "Informational marker");
            strcpy(e.notify_status, "not_applicable");
            strcpy(e.servo, "none");
            g_evtHead = (g_evtHead + 1) % GW_EVENTS_CAP;
            if (g_evtCount < GW_EVENTS_CAP) g_evtCount++;
            eventsChanged = true;
        }
        xSemaphoreGive(mState);
        if (eventsChanged) persistEventsToFlash();
        return;
    }

    // 2. Talking/Alarm: p >= 0.80 for >= 20 of last 30 s
    if (rec.label == LABEL_TALKING_ALARM && rec.p_talking_alarm >= GW_ALARM_CONF_MIN) {
        if (GW_REQUIRE_PRESENCE && rec.presence != 1) {
            xSemaphoreGive(mState);
            return;
        }
        const int64_t sinceMs = rec.rx_ms - static_cast<int64_t>(GW_ALARM_WINDOW_S) * 1000LL;
        int hits = 0;
        const uint32_t total = (g_telCount < GW_TEL_RING_CAP) ? g_telCount : GW_TEL_RING_CAP;
        for (uint32_t i = 0; i < total; ++i) {
            const uint32_t idx = (g_telHead + GW_TEL_RING_CAP - 1 - i) % GW_TEL_RING_CAP;
            const TelemetryRecord& t = g_telRing[idx];
            if (t.rx_ms < sinceMs) break;
            if (strcmp(t.node_id, nodeId) == 0 &&
                t.label == LABEL_TALKING_ALARM &&
                t.p_talking_alarm >= GW_ALARM_CONF_MIN) {
                hits++;
            }
        }
        if (hits >= GW_ALARM_MIN_HITS &&
            (ns->last_alarm_evt_s == 0 || (upS - ns->last_alarm_evt_s) >= GW_ALARM_COOLDOWN_S)) {
            ns->last_alarm_evt_s = upS;

            EventRecord& e = g_events[g_evtHead];
            memset(&e, 0, sizeof(EventRecord));
            snprintf(e.id, sizeof(e.id), "evt-%s-%u", nodeId, static_cast<unsigned>(++g_evtCounter));
            e.ts_ms = rec.rx_ms;
            strncpy(e.node_id, nodeId, sizeof(e.node_id) - 1);
            strcpy(e.type, "sound_alert");
            strcpy(e.label, "talking_alarm");
            e.confidence = rec.p_talking_alarm;
            snprintf(e.detail, sizeof(e.detail), "talking_alarm (%d/%ds, conf %.2f)",
                     hits, GW_ALARM_WINDOW_S, rec.p_talking_alarm);
            strcpy(e.notify_status, notifyConfigured() ? "queued" : "not_applicable");
            strcpy(e.servo, "raised");

            strncpy(alertEvtId, e.id, sizeof(alertEvtId) - 1);
            strncpy(alertDetail, e.detail, sizeof(alertDetail) - 1);

            g_evtHead = (g_evtHead + 1) % GW_EVENTS_CAP;
            if (g_evtCount < GW_EVENTS_CAP) g_evtCount++;
            eventsChanged = true;
            shouldRaiseFlag = true;

            char msg[300];
            snprintf(msg, sizeof(msg),
                     "SleepGuardian Alert (%s): Alarm or loud talking detected (%s). "
                     "Local SG90 flag raised. Open dashboard to acknowledge. (No raw audio recorded.)",
                     nodeId, alertDetail);
            char title[64];
            snprintf(title, sizeof(title), "Sound Alert @ %s", nodeId);
            if (discordConfigured())  enqueueOutboxLocked(TARGET_DISCORD, alertEvtId, title, msg);
            if (telegramConfigured()) enqueueOutboxLocked(TARGET_TELEGRAM, alertEvtId, title, msg);
        }
    }
    xSemaphoreGive(mState);

    if (eventsChanged) persistEventsToFlash();
    if (shouldRaiseFlag) {
        Serial.printf("[GW-POLICY] EVENT sound_alert %s: %s\n", alertEvtId, alertDetail);
        setFlagPosition(true, alertEvtId, alertDetail);
    }
}

// ============================================================================
// Embedded MQTT Broker (PicoMQTT::Server on :1883)
// ============================================================================
// Embedded MQTT broker. auth() enforces MQTT_PASSWORD when it is set and not the
// "CHANGE_ME" placeholder; otherwise every client is accepted (E5).
class SleepGuardianBroker : public PicoMQTT::Server {
protected:
    PicoMQTT::ConnectReturnCode auth(const char* /*client_id*/, const char* username, const char* password) override {
        // E5: Enforce password when configured and not placeholder
        if (hasStr(MQTT_PASSWORD) && strcmp(MQTT_PASSWORD, "CHANGE_ME") != 0) {
            if (!username || !password || strcmp(password, MQTT_PASSWORD) != 0) {
                Serial.printf("[GW-MQTT] Auth rejected for user='%s'\n", username ? username : "(null)");
                return PicoMQTT::CRC_BAD_USERNAME_OR_PASSWORD;
            }
        }
        return PicoMQTT::CRC_ACCEPTED;
    }
};

static SleepGuardianBroker g_broker;

// Handles sg/v1/node/<id>/status: updates muted/backlog/rssi of an allowed node.
// Ignores unknown nodes and malformed JSON.
static void handleNodeStatus(const char* nodeId, const String& payload) {
    if (!isNodeAllowed(nodeId)) return;
    JsonDocument doc;
    if (deserializeJson(doc, payload) != DeserializationError::Ok) return;
    if (xSemaphoreTake(mState, pdMS_TO_TICKS(50)) != pdTRUE) return;
    NodeState* ns = findOrCreateNodeLocked(nodeId);
    if (ns) {
        if (!doc["muted"].isNull())   ns->muted = doc["muted"].as<int>() ? 1 : 0;
        if (!doc["backlog"].isNull()) ns->backlog = doc["backlog"].as<uint16_t>();
        if (!doc["rssi"].isNull())    ns->rssi = doc["rssi"].as<int16_t>();
    }
    xSemaphoreGive(mState);
}

// Handles sg/v1/node/<id>/telemetry:
//   1. Validates allow-list, size, JSON, privacy (no raw-audio keys), node_id/topic,
//      boot_id, seq, label and probabilities; rejects are counted and get no ACK.
//   2. Dedups by (boot_id, seq) with a 64-entry bitmask; a new boot_id resets it.
//   3. Stores new packets in node state + telemetry ring, then publishes a cumulative
//      ACK (max seq, dup flag, gw_ts_ms) — commit-before-ACK (E4).
//   4. Records ACK latency and runs evaluatePolicy() for newly inserted packets.
static void handleNodeTelemetry(const char* topicNode, const String& payload) {
    const int64_t tStartUs = esp_timer_get_time();
    if (!isNodeAllowed(topicNode)) {
        Serial.printf("[GW-RX] Reject unknown node '%s'\n", topicNode);
        return;
    }

    auto reject = [&](const char* reason) {
        if (xSemaphoreTake(mState, pdMS_TO_TICKS(50)) == pdTRUE) {
            NodeState* ns = findOrCreateNodeLocked(topicNode);
            if (ns) ns->malformed_rejected++;
            xSemaphoreGive(mState);
        }
        Serial.printf("[GW-RX] Reject from %s: %s\n", topicNode, reason);
    };

    if (payload.length() == 0 || payload.length() > 4096) {
        reject("bad payload size");
        return;
    }

    JsonDocument doc;
    if (deserializeJson(doc, payload) != DeserializationError::Ok || !doc.is<JsonObject>()) {
        reject("malformed JSON");
        return;
    }

    // M7 Privacy boundary check: strictly reject raw audio keys
    if (!doc["waveform"].isNull() || !doc["pcm"].isNull() || !doc["raw_audio"].isNull()) {
        reject("privacy violation: raw audio key");
        return;
    }

    const char* nodeId = doc["node_id"] | "";
    const char* bootId = doc["boot_id"] | "";
    if (strcmp(nodeId, topicNode) != 0) { reject("node_id/topic mismatch"); return; }
    if (!hasStr(bootId)) { reject("missing boot_id"); return; }
    if (doc["seq"].isNull() || doc["seq"].as<int64_t>() < 0) { reject("bad seq"); return; }
    const uint32_t seq = doc["seq"].as<uint32_t>();

    const char* labelStr = doc["label"] | "ambient";
    SoundLabelId labelId = LABEL_AMBIENT;
    if (strcmp(labelStr, "snore") == 0) labelId = LABEL_SNORE;
    else if (strcmp(labelStr, "talking_alarm") == 0) labelId = LABEL_TALKING_ALARM;
    else if (strcmp(labelStr, "ambient") != 0) { reject("bad label"); return; }

    const float pSnore = doc["p_snore"] | 0.0f;
    const float pAlarm = doc["p_talking_alarm"] | 0.0f;
    const float pAmb   = doc["p_ambient"] | 0.0f;
    if (isnan(pSnore) || isnan(pAlarm) || isnan(pAmb) ||
        pSnore < 0.0f || pSnore > 1.05f || pAlarm < 0.0f || pAlarm > 1.05f || pAmb < 0.0f || pAmb > 1.05f) {
        reject("probability out of range");
        return;
    }

    const int64_t rxMs = nowMs();
    int64_t pktTs = doc["ts"] | 0LL;
    if (pktTs < 1000000000000LL) pktTs = rxMs;

    TelemetryRecord rec{};
    rec.ts_ms = pktTs;
    rec.rx_ms = rxMs;
    strncpy(rec.node_id, nodeId, sizeof(rec.node_id) - 1);
    strncpy(rec.boot_id, bootId, sizeof(rec.boot_id) - 1);
    rec.seq = seq;
    rec.muted = (doc["muted"] | 0) ? 1 : 0;
    rec.label = labelId;
    rec.p_snore = pSnore;
    rec.p_talking_alarm = pAlarm;
    rec.p_ambient = pAmb;
    rec.rms_dbfs = doc["rms_dbfs"] | -60.0f;
    rec.presence = (doc["presence"] | 0) ? 1 : 0;
    rec.ax = doc["ax"] | 0.0f;
    rec.ay = doc["ay"] | 0.0f;
    rec.az = doc["az"] | 1.0f;
    rec.motion_count = doc["motion_count"] | 0U;
    rec.motion_rms_g = doc["motion_rms_g"] | 0.0f;
    rec.replayed = (doc["replayed"] | 0) ? 1 : 0;

    bool inserted = false;
    uint32_t cumulativeSeq = seq;

    if (xSemaphoreTake(mState, pdMS_TO_TICKS(100)) == pdTRUE) {
        NodeState* ns = findOrCreateNodeLocked(nodeId);
        if (ns) {
            const bool newBoot = (strcmp(ns->boot_id, bootId) != 0);
            if (newBoot) {
                strncpy(ns->boot_id, bootId, sizeof(ns->boot_id) - 1);
                ns->boot_ts_ms = rxMs;
                ns->max_seq = seq;
                ns->seen_mask = 1ULL;
                inserted = true;
            } else if (seq > ns->max_seq) {
                const uint32_t diff = seq - ns->max_seq;
                if (diff > 1) ns->seq_gaps += (diff - 1);
                ns->seen_mask = (diff >= 64) ? 1ULL : ((ns->seen_mask << diff) | 1ULL);
                ns->max_seq = seq;
                inserted = true;
            } else {
                const uint32_t back = ns->max_seq - seq;
                if (back < 64 && ((ns->seen_mask & (1ULL << back)) == 0)) {
                    ns->seen_mask |= (1ULL << back);
                    ns->out_of_order++;
                    inserted = true;
                } else {
                    ns->dups_dropped++;
                    inserted = false;
                }
            }

            cumulativeSeq = ns->max_seq;
            if (inserted) {
                ns->packets_rx++;
                if (rec.replayed) ns->replayed_cnt++;
                ns->last_seen_ms = rxMs;
                ns->muted = rec.muted;
                ns->presence = rec.presence;
                ns->last_label = rec.label;
                ns->last_p_snore = rec.p_snore;
                ns->last_p_alarm = rec.p_talking_alarm;
                ns->last_p_ambient = rec.p_ambient;
                ns->last_rms_dbfs = rec.rms_dbfs;
                ns->ax = rec.ax; ns->ay = rec.ay; ns->az = rec.az;
                ns->last_motion_count = rec.motion_count;
                ns->last_motion_rms_g = rec.motion_rms_g;
                if (!doc["rssi"].isNull()) ns->rssi = doc["rssi"].as<int16_t>();
                if (!doc["free_heap_kb"].isNull()) ns->free_heap_kb = doc["free_heap_kb"].as<uint16_t>();
                strncpy(ns->fw_version, doc["fw_version"] | "3.0.0", sizeof(ns->fw_version) - 1);
                strncpy(ns->model_version, doc["model_version"] | "sg-dsp-v2", sizeof(ns->model_version) - 1);
                if (doc["hw"].is<JsonObject>()) {
                    serializeJson(doc["hw"], ns->hw_json, sizeof(ns->hw_json));
                }

                g_telRing[g_telHead] = rec;
                g_telHead = (g_telHead + 1) % GW_TEL_RING_CAP;
                if (g_telCount < GW_TEL_RING_CAP) g_telCount++;
            }
        }
        xSemaphoreGive(mState);
    }

    // E4: Commit-before-ACK — publish cumulative ACK only after storage commit
    JsonDocument ackDoc;
    ackDoc["boot_id"] = bootId;
    ackDoc["seq"] = cumulativeSeq;
    ackDoc["status"] = "committed";
    ackDoc["dup"] = !inserted;
    ackDoc["gw_ts_ms"] = rxMs;

    char ackTopic[64];
    char ackBuf[160];
    snprintf(ackTopic, sizeof(ackTopic), "sg/v1/node/%s/ack", nodeId);
    serializeJson(ackDoc, ackBuf, sizeof(ackBuf));
    g_broker.publish(ackTopic, ackBuf, 1, false);

    const float latMs = static_cast<float>(esp_timer_get_time() - tStartUs) / 1000.0f;
    if (xSemaphoreTake(mState, pdMS_TO_TICKS(50)) == pdTRUE) {
        NodeState* ns = findOrCreateNodeLocked(nodeId);
        if (ns) {
            ns->acks_sent++;
            ns->lat_ring[ns->lat_head] = latMs;
            ns->lat_head = (ns->lat_head + 1) % GW_LAT_SAMPLES;
            if (ns->lat_count < GW_LAT_SAMPLES) ns->lat_count++;
        }
        xSemaphoreGive(mState);
    }

    if (inserted) {
        if (seq <= 5 || (seq % 2) == 0) {
            Serial.printf("[GW-RX] %s seq=%u label=%s rms=%.1f mot=%u ack_ms=%.2f\n",
                          nodeId, static_cast<unsigned>(seq), labelToStr(rec.label),
                          rec.rms_dbfs, static_cast<unsigned>(rec.motion_count), latMs);
        }
        evaluatePolicy(nodeId, rec);
    }
}

// ============================================================================
// Task 1 (Core 0, P3): env_task — 5 s Room I2C Sensors + 20 s ThingSpeak Enqueue
// ============================================================================
// Every GW_ENV_POLL_MS: re-probes I2C (initialising hot-plugged devices), reads
// AHT21/ENS160/BH1750 into the env ring, and every GW_CLOUD_PERIOD_S queues a
// ThingSpeak update (field1-8: eCO2, TVOC, temp, RH, lux, presence, alerts in 15 min,
// online nodes).
static void env_task(void* /*pv*/) {
    uint32_t lastCloudS = 0;
    for (;;) {
        if (g_i2cBusHealthy && xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) == pdTRUE) {
            const bool prevPca = g_hasPca9685;
            const bool prevAht = g_hasAht21;
            const uint8_t prevEns = g_ens160Addr;

            g_hasBh1750  = i2cProbe(GW_BH1750_ADDR);
            g_hasAht21   = i2cProbe(GW_AHT21_ADDR);
            g_hasPca9685 = i2cProbe(GW_PCA9685_ADDR);
            g_ens160Addr = i2cProbe(GW_ENS160_ADDR_PRIMARY) ? GW_ENS160_ADDR_PRIMARY
                         : (i2cProbe(GW_ENS160_ADDR_FALLBACK) ? GW_ENS160_ADDR_FALLBACK : 0);

            // Auto-initialize hot-plugged I2C devices so PCA9685 wakes out of SLEEP mode
            if (g_hasPca9685 && !prevPca) {
                i2cWriteReg(GW_PCA9685_ADDR, 0x00, 0x10);
                i2cWriteReg(GW_PCA9685_ADDR, 0xFE, 121);
                i2cWriteReg(GW_PCA9685_ADDR, 0x00, 0x20);
            }
            if (g_ens160Addr != 0 && prevEns == 0) {
                i2cWriteReg(g_ens160Addr, 0x10, 0x02);
            }
            if (g_hasAht21 && !prevAht) {
                Wire.beginTransmission(GW_AHT21_ADDR);
                Wire.write(0xBE); Wire.write(0x08); Wire.write(0x00);
                Wire.endTransmission();
            }
            xSemaphoreGive(mI2c);
        }

        EnvSnapshot snap{nowMs(), NAN, NAN, NAN, -1, -1, -1};
        float t = NAN, h = NAN, l = NAN;
        int8_t aqi = -1; int16_t tvoc = -1, eco2 = -1;
        if (readAht21(t, h)) { snap.temp_c = t; snap.rh_pct = h; }
        if (readEns160(t, h, aqi, tvoc, eco2)) { snap.aqi = aqi; snap.tvoc_ppb = tvoc; snap.eco2_ppm = eco2; }
        if (readBh1750(l)) { snap.lux = l; }

        const uint32_t upS = millis() / 1000UL;
        if (xSemaphoreTake(mState, pdMS_TO_TICKS(50)) == pdTRUE) {
            g_latestEnv = snap;
            g_envRing[g_envHead] = snap;
            g_envHead = (g_envHead + 1) % GW_ENV_RING_CAP;
            if (g_envCount < GW_ENV_RING_CAP) g_envCount++;

            // Enqueue ThingSpeak 8-field numeric-only snapshot every >= 20 s
            if (cloudConfigured() && (upS - lastCloudS) >= GW_CLOUD_PERIOD_S) {
                lastCloudS = upS;
                int onlineNodes = 0, anyPresence = 0, alerts15m = 0;
                const int64_t now = nowMs();
                for (int i = 0; i < GW_MAX_NODES; ++i) {
                    if (g_nodes[i].in_use && (now - g_nodes[i].last_seen_ms) <= 15000LL) {
                        onlineNodes++;
                        if (g_nodes[i].presence) anyPresence = 1;
                    }
                }
                const uint32_t nEv = (g_evtCount < GW_EVENTS_CAP) ? g_evtCount : GW_EVENTS_CAP;
                for (uint32_t i = 0; i < nEv; ++i) {
                    const EventRecord& e = g_events[i];
                    if (strcmp(e.type, "sound_alert") == 0 && (now - e.ts_ms) <= 900000LL) alerts15m++;
                }

                char tsBody[256];
                int pos = 0;
                auto addInt = [&](int idx, int val, bool valid) {
                    if (!valid) return;
                    pos += snprintf(tsBody + pos, sizeof(tsBody) - pos, "%sfield%d=%d", pos ? "&" : "", idx, val);
                };
                auto addFloat = [&](int idx, const char* fmt, float val, bool valid) {
                    if (!valid) return;
                    pos += snprintf(tsBody + pos, sizeof(tsBody) - pos, "%sfield%d=", pos ? "&" : "", idx);
                    pos += snprintf(tsBody + pos, sizeof(tsBody) - pos, fmt, val);
                };
                addInt(1, snap.eco2_ppm, snap.eco2_ppm >= 0);
                addInt(2, snap.tvoc_ppb, snap.tvoc_ppb >= 0);
                addFloat(3, "%.2f", snap.temp_c, !isnan(snap.temp_c));
                addFloat(4, "%.1f", snap.rh_pct, !isnan(snap.rh_pct));
                addFloat(5, "%.1f", snap.lux, !isnan(snap.lux));
                addInt(6, anyPresence, true);
                addInt(7, alerts15m, true);
                addInt(8, onlineNodes, true);
                enqueueOutboxLocked(TARGET_THINGSPEAK, "", "thingspeak", tsBody);
            }
            xSemaphoreGive(mState);
        }

        vTaskDelay(pdMS_TO_TICKS(GW_ENV_POLL_MS));
    }
}

// ============================================================================
// Task 2 (Core 0, P2): uplink_task — STA Wi-Fi + NTP + ThingSpeak TLS + Alerts
// ============================================================================
// Publishes `body` (field1=..&field2=..) to ThingSpeak over MQTT TLS (CA-verified),
// then disconnects. Updates cloud status/counters; returns true on success.
static bool sendThingSpeakTls(const char* body) {
    if (!cloudConfigured() || WiFi.status() != WL_CONNECTED) return false;
    WiFiClientSecure tls;
    tls.setCACert(THINGSPEAK_ROOT_CA); // E5: CA-verified TLS 1.2+ (DigiCert Global Root G2)
    PubSubClient client(tls);
    client.setServer(GW_THINGSPEAK_HOST, GW_THINGSPEAK_PORT);
    const char* cid = hasStr(THINGSPEAK_MQTT_CLIENT_ID) ? THINGSPEAK_MQTT_CLIENT_ID : "sg-esp32-gw";
    if (!client.connect(cid, THINGSPEAK_MQTT_USERNAME, THINGSPEAK_MQTT_PASSWORD)) {
        g_cloudConnected = false;
        return false;
    }
    char topic[64];
    snprintf(topic, sizeof(topic), "channels/%s/publish", THINGSPEAK_CHANNEL_ID);
    const bool ok = client.publish(topic, body);
    client.disconnect();
    g_cloudConnected = ok;
    if (ok) {
        g_tsSentCount++;
        g_lastTsPushMs = nowMs();
    }
    return ok;
}

// Posts an embed (`title`, `text`) to the Discord channel via the Bot API over HTTPS.
// Returns true on a 2xx response and updates notify status/counters.
static bool sendDiscordAlert(const char* title, const char* text) {
    if (!discordConfigured() || WiFi.status() != WL_CONNECTED) return false;
    WiFiClientSecure tls;
    tls.setCACert(DISCORD_ROOT_CA); // E5: CA-verified HTTPS (GlobalSign Root CA)
    HTTPClient http;
    char url[128];
    snprintf(url, sizeof(url), "https://discord.com/api/v10/channels/%s/messages", DISCORD_CHANNEL_ID);
    if (!http.begin(tls, url)) return false;

    char authHdr[160];
    snprintf(authHdr, sizeof(authHdr), "Bot %s", DISCORD_BOT_TOKEN);
    http.addHeader("Authorization", authHdr);
    http.addHeader("Content-Type", "application/json");
    http.addHeader("User-Agent", "SleepGuardianESP32 (3.0)");

    JsonDocument doc;
    JsonArray embeds = doc["embeds"].to<JsonArray>();
    JsonObject emb = embeds.add<JsonObject>();
    emb["title"] = title;
    emb["description"] = text;
    emb["color"] = 0xE11D48;
    emb["footer"]["text"] = "SleepGuardian G31 ESP32 Gateway · No raw audio recorded";

    String payload;
    serializeJson(doc, payload);
    const int code = http.POST(payload);
    http.end();
    const bool ok = (code >= 200 && code < 300);
    g_notifyReachable = ok;
    if (ok) {
        g_notifySentCount++;
        g_lastNotifySentMs = nowMs();
    }
    return ok;
}

// Sends `text` to the Telegram chat via the Bot API over HTTPS.
// Returns true on HTTP 200 and updates notify status/counters.
static bool sendTelegramAlert(const char* text) {
    if (!telegramConfigured() || WiFi.status() != WL_CONNECTED) return false;
    WiFiClientSecure tls;
    tls.setCACert(TELEGRAM_ROOT_CA); // E5: CA-verified HTTPS (Go Daddy Root CA G2)
    HTTPClient http;
    char url[160];
    snprintf(url, sizeof(url), "https://api.telegram.org/bot%s/sendMessage", TELEGRAM_BOT_TOKEN);
    if (!http.begin(tls, url)) return false;
    http.addHeader("Content-Type", "application/json");

    JsonDocument doc;
    doc["chat_id"] = TELEGRAM_CHAT_ID;
    doc["text"] = text;
    String payload;
    serializeJson(doc, payload);
    const int code = http.POST(payload);
    http.end();
    const bool ok = (code == 200);
    g_notifyReachable = ok;
    if (ok) {
        g_notifySentCount++;
        g_lastNotifySentMs = nowMs();
    }
    return ok;
}

// Keeps STA Wi-Fi connected when configured (scans to fix curly/straight apostrophe
// SSID mismatches) and starts NTP once. Then sends one outbox item per loop
// (ThingSpeak throttled to GW_CLOUD_PERIOD_S): on success it removes the item and marks
// the event "sent"; on failure it retries (dropped after 10 attempts) with
// exponential backoff of 1-60 s.
static void uplink_task(void* /*pv*/) {
    bool ntpStarted = false;
    uint32_t backoffMs = 1000;
    uint32_t lastTsSendMs = 0;

    for (;;) {
        // Maintain upstream STA Wi-Fi if configured
        if (hasStr(STA_WIFI_SSID) && strcmp(STA_WIFI_SSID, "YOUR_DORM_WIFI_SSID") != 0) {
            if (WiFi.status() != WL_CONNECTED) {
                g_staConnected = false;
                String targetSsid = STA_WIFI_SSID;
                const int nFound = WiFi.scanNetworks(false, false, false, 200);
                if (nFound > 0) {
                    bool exactMatch = false;
                    for (int i = 0; i < nFound; ++i) {
                        const String s = WiFi.SSID(i);
                        if (s == targetSsid) { exactMatch = true; break; }
                    }
                    if (!exactMatch) {
                        Serial.printf("[GW-STA] Scan (%d APs): ", nFound);
                        for (int i = 0; i < nFound; ++i) {
                            const String s = WiFi.SSID(i);
                            Serial.printf("'%s'(%d) ", s.c_str(), WiFi.RSSI(i));
                            // Auto-match curly vs straight apostrophe (e.g. iPhone hotspot)
                            String normS = s; normS.replace("\xe2\x80\x99", "'");
                            String normT = targetSsid; normT.replace("\xe2\x80\x99", "'");
                            if (normS.equalsIgnoreCase(normT)) {
                                targetSsid = s;
                            }
                        }
                        Serial.println();
                    }
                }
                WiFi.scanDelete();
                WiFi.begin(targetSsid.c_str(), STA_WIFI_PASSWORD);
                const uint32_t t0 = millis();
                while (WiFi.status() != WL_CONNECTED && (millis() - t0) < 8000) {
                    vTaskDelay(pdMS_TO_TICKS(250));
                }
            }
            if (WiFi.status() == WL_CONNECTED) {
                if (!g_staConnected) {
                    g_staConnected = true;
                    Serial.printf("[GW-STA] Connected to '%s' IP=%s\n",
                                  STA_WIFI_SSID, WiFi.localIP().toString().c_str());
                }
                if (!ntpStarted) {
                    configTime(0, 0, GW_NTP_SERVER_1, GW_NTP_SERVER_2);
                    ntpStarted = true;
                }
            }
        }

        // Drain outbox queue with strict 20 s ThingSpeak throttle & exponential backoff
        if (WiFi.status() == WL_CONNECTED) {
            int idx = -1;
            OutboxItem item{};
            if (xSemaphoreTake(mState, pdMS_TO_TICKS(50)) == pdTRUE) {
                for (int i = 0; i < GW_OUTBOX_CAP; ++i) {
                    if (!g_outbox[i].in_use) continue;
                    if (g_outbox[i].target == TARGET_THINGSPEAK &&
                        lastTsSendMs != 0 && (millis() - lastTsSendMs) < (GW_CLOUD_PERIOD_S * 1000UL)) {
                        continue;
                    }
                    idx = i;
                    item = g_outbox[i];
                    break;
                }
                xSemaphoreGive(mState);
            }

            if (idx >= 0) {
                bool ok = false;
                if (item.target == TARGET_THINGSPEAK) ok = sendThingSpeakTls(item.body);
                else if (item.target == TARGET_DISCORD) ok = sendDiscordAlert(item.title, item.body);
                else if (item.target == TARGET_TELEGRAM) ok = sendTelegramAlert(item.body);

                bool markEventSent = false;
                if (xSemaphoreTake(mState, pdMS_TO_TICKS(50)) == pdTRUE) {
                    if (ok) {
                        g_outbox[idx].in_use = false;
                        if (item.target == TARGET_THINGSPEAK) lastTsSendMs = millis();
                        if (hasStr(item.event_id)) {
                            for (uint32_t e = 0; e < GW_EVENTS_CAP; ++e) {
                                if (strcmp(g_events[e].id, item.event_id) == 0) {
                                    strcpy(g_events[e].notify_status, "sent");
                                    markEventSent = true;
                                    break;
                                }
                            }
                        }
                        backoffMs = 1000;
                    } else {
                        g_outbox[idx].attempts++;
                        if (g_outbox[idx].attempts >= 10) g_outbox[idx].in_use = false;
                        backoffMs = (backoffMs * 2 > 60000) ? 60000 : (backoffMs * 2);
                    }
                    xSemaphoreGive(mState);
                }
                if (markEventSent) persistEventsToFlash();
            }
        }

        vTaskDelay(pdMS_TO_TICKS(backoffMs));
    }
}

// ============================================================================
// HTTP REST API (:80) for Next.js Dashboard (DATA_SOURCE=gateway)
// ============================================================================
// Sends `doc` as a JSON response with permissive CORS headers.
static void sendCorsJson(int code, const JsonDocument& doc) {
    String out;
    serializeJson(doc, out);
    g_http.sendHeader("Access-Control-Allow-Origin", "*");
    g_http.sendHeader("Access-Control-Allow-Methods", "GET,POST,OPTIONS");
    g_http.sendHeader("Access-Control-Allow-Headers", "Content-Type");
    g_http.send(code, "application/json", out);
}

// GET /api/health — firmware version, uptime, IPs, configured services, flag, free heap.
static void handleApiHealth() {
    JsonDocument doc;
    doc["ok"] = true;
    doc["fw_version"] = GW_FW_VERSION;
    doc["uptime_s"] = (millis() - g_bootMillis) / 1000UL;
    doc["ap_ip"] = WiFi.softAPIP().toString();
    doc["sta_ip"] = g_staConnected ? WiFi.localIP().toString() : "";
    doc["sta_connected"] = g_staConnected;
    doc["cloud"] = cloudConfigured() ? "live" : "unconfigured";
    doc["discord"] = discordConfigured() ? "live" : "unconfigured";
    doc["telegram"] = telegramConfigured() ? "live" : "unconfigured";
    doc["flag"] = g_flagRaised ? "raised" : "down";
    doc["free_heap_kb"] = esp_get_free_heap_size() / 1024;
    sendCorsJson(200, doc);
}

// GET /api/state and /api/live — current env, per-node state and delivery stats,
// open alerts, flag, pipeline totals, cloud status and Gateway hardware health.
static void handleApiState() {
    JsonDocument doc;
    const int64_t now = nowMs();
    doc["now"] = now;
    doc["uptime_s"] = (millis() - g_bootMillis) / 1000UL;

    if (xSemaphoreTake(mState, pdMS_TO_TICKS(100)) == pdTRUE) {
        // Local Gateway Env
        JsonObject env = doc["env"].to<JsonObject>();
        env["ts"] = g_latestEnv.ts_ms;
        if (!isnan(g_latestEnv.temp_c)) env["temp_c"] = roundf(g_latestEnv.temp_c * 100.0f) / 100.0f; else env["temp_c"] = nullptr;
        if (!isnan(g_latestEnv.rh_pct)) env["rh_pct"] = roundf(g_latestEnv.rh_pct * 10.0f) / 10.0f; else env["rh_pct"] = nullptr;
        if (!isnan(g_latestEnv.lux))    env["lux"]    = roundf(g_latestEnv.lux * 10.0f) / 10.0f; else env["lux"] = nullptr;
        if (g_latestEnv.eco2_ppm >= 0)  env["co2_ppm"] = g_latestEnv.eco2_ppm; else env["co2_ppm"] = nullptr;
        if (g_latestEnv.tvoc_ppb >= 0)  env["tvoc_ppb"] = g_latestEnv.tvoc_ppb; else env["tvoc_ppb"] = nullptr;
        if (g_latestEnv.aqi >= 0)       env["aqi"] = g_latestEnv.aqi; else env["aqi"] = nullptr;

        // Nodes + Pipeline Totals
        uint32_t rxTot = 0, dupTot = 0, rejTot = 0, ackTot = 0;
        JsonArray nodes = doc["nodes"].to<JsonArray>();
        for (int i = 0; i < GW_MAX_NODES; ++i) {
            const NodeState& ns = g_nodes[i];
            if (!ns.in_use) continue;
            rxTot += ns.packets_rx;
            dupTot += ns.dups_dropped;
            rejTot += ns.malformed_rejected;
            ackTot += ns.acks_sent;

            JsonObject n = nodes.add<JsonObject>();
            const int64_t ageMs = now - ns.last_seen_ms;
            n["node_id"] = ns.node_id;
            n["boot_id"] = ns.boot_id;
            n["seq"] = ns.max_seq;
            n["status"] = (ageMs <= 15000LL) ? "online" : ((ageMs <= 60000LL) ? "stale" : "offline");
            n["muted"] = ns.muted != 0;
            n["presence"] = ns.presence != 0;
            n["rssi_dbm"] = ns.rssi;
            n["free_heap_kb"] = ns.free_heap_kb;
            n["backlog"] = ns.backlog;
            n["fw_version"] = ns.fw_version;
            n["model_version"] = ns.model_version;
            n["label"] = labelToStr(ns.last_label);
            n["p_snore"] = ns.last_p_snore;
            n["p_talking_alarm"] = ns.last_p_alarm;
            n["p_ambient"] = ns.last_p_ambient;
            n["rms_dbfs"] = ns.last_rms_dbfs;
            n["motion_count"] = ns.last_motion_count;
            n["motion_rms_g"] = ns.last_motion_rms_g;
            n["packets_received"] = ns.packets_rx;
            n["duplicates_dropped"] = ns.dups_dropped;
            n["seq_gaps"] = ns.seq_gaps;
            n["ack_latency_p50_ms"] = calcPercentile(ns.lat_ring, ns.lat_count, 50.0f);
            n["ack_latency_p95_ms"] = calcPercentile(ns.lat_ring, ns.lat_count, 95.0f);
            if (ns.hw_json[0] == '{') {
                JsonDocument hwDoc;
                if (deserializeJson(hwDoc, ns.hw_json) == DeserializationError::Ok) {
                    n["hw"] = hwDoc.as<JsonObject>();
                }
            }
        }

        // Open Alerts & Outbox Depth
        int openAlerts = 0;
        const uint32_t nEv = (g_evtCount < GW_EVENTS_CAP) ? g_evtCount : GW_EVENTS_CAP;
        for (uint32_t i = 0; i < nEv; ++i) {
            if (strcmp(g_events[i].type, "sound_alert") == 0 && g_events[i].acked_at_ms == 0) openAlerts++;
        }
        int outboxDepth = 0;
        for (int i = 0; i < GW_OUTBOX_CAP; ++i) if (g_outbox[i].in_use) outboxDepth++;

        doc["open_alerts"] = openAlerts;
        JsonObject flag = doc["flag"].to<JsonObject>();
        flag["state"] = g_flagRaised ? "raised" : "down";
        flag["angle"] = g_flagRaised ? GW_SERVO_ANGLE_UP : GW_SERVO_ANGLE_DOWN;
        flag["since"] = g_flagSinceMs;
        flag["event_id"] = g_flagEventId;
        flag["reason"] = g_flagReason;

        JsonObject pipe = doc["pipeline"].to<JsonObject>();
        pipe["rx"] = rxTot + dupTot + rejTot;
        pipe["committed"] = rxTot;
        pipe["duplicates"] = dupTot;
        pipe["rejected"] = rejTot;
        pipe["acks"] = ackTot;

        JsonObject cloud = doc["cloud"].to<JsonObject>();
        cloud["connected"] = g_cloudConnected;
        cloud["configured"] = cloudConfigured();
        cloud["notify_channel"] = discordConfigured() ? "discord" : (telegramConfigured() ? "telegram" : "none");
        cloud["queue_depth"] = outboxDepth;
        cloud["ts_sent"] = g_tsSentCount;
        cloud["notify_sent"] = g_notifySentCount;

        JsonObject gwHw = doc["gateway_hw"].to<JsonObject>();
        gwHw["ens160"]  = (g_ens160Addr != 0) ? "ok" : "unavailable";
        gwHw["aht21"]   = g_hasAht21 ? "ok" : "unavailable";
        gwHw["bh1750"]  = g_hasBh1750 ? "ok" : "unavailable";
        gwHw["pca9685"] = g_hasPca9685 ? "ok" : "unavailable";
        gwHw["sg90"]    = "ok";
        gwHw["rgb_led"] = "ok";
        gwHw["buzzer"]  = "ok";

        xSemaphoreGive(mState);
    }

    sendCorsJson(200, doc);
}

// GET /api/dashboard — everything in /api/state plus Gateway info and compact history
// (last 24 env, last 45 telemetry, last 20 events) in a single request.
static void handleApiDashboard() {
    JsonDocument doc;
    const int64_t now = nowMs();
    doc["now"] = now;
    doc["uptime_s"] = (millis() - g_bootMillis) / 1000UL;
    doc["sta_ip"] = g_staConnected ? WiFi.localIP().toString() : "";
    doc["ap_ip"] = WiFi.softAPIP().toString();
    doc["gw_free_heap_kb"] = esp_get_free_heap_size() / 1024;
    doc["gw_psram_kb"] = ESP.getPsramSize() / 1024;
    doc["gw_fw_version"] = GW_FW_VERSION;

    if (xSemaphoreTake(mState, pdMS_TO_TICKS(100)) == pdTRUE) {
        JsonObject env = doc["env"].to<JsonObject>();
        env["ts"] = g_latestEnv.ts_ms;
        if (!isnan(g_latestEnv.temp_c)) env["temp_c"] = roundf(g_latestEnv.temp_c * 100.0f) / 100.0f; else env["temp_c"] = nullptr;
        if (!isnan(g_latestEnv.rh_pct)) env["rh_pct"] = roundf(g_latestEnv.rh_pct * 10.0f) / 10.0f; else env["rh_pct"] = nullptr;
        if (!isnan(g_latestEnv.lux))    env["lux"]    = roundf(g_latestEnv.lux * 10.0f) / 10.0f; else env["lux"] = nullptr;
        if (g_latestEnv.eco2_ppm >= 0)  env["co2_ppm"] = g_latestEnv.eco2_ppm; else env["co2_ppm"] = nullptr;
        if (g_latestEnv.tvoc_ppb >= 0)  env["tvoc_ppb"] = g_latestEnv.tvoc_ppb; else env["tvoc_ppb"] = nullptr;
        if (g_latestEnv.aqi >= 0)       env["aqi"] = g_latestEnv.aqi; else env["aqi"] = nullptr;

        uint32_t rxTot = 0, dupTot = 0, rejTot = 0, ackTot = 0;
        JsonArray nodes = doc["nodes"].to<JsonArray>();
        for (int i = 0; i < GW_MAX_NODES; ++i) {
            const NodeState& ns = g_nodes[i];
            if (!ns.in_use) continue;
            rxTot += ns.packets_rx;
            dupTot += ns.dups_dropped;
            rejTot += ns.malformed_rejected;
            ackTot += ns.acks_sent;

            JsonObject n = nodes.add<JsonObject>();
            const int64_t ageMs = now - ns.last_seen_ms;
            n["node_id"] = ns.node_id;
            n["boot_id"] = ns.boot_id;
            n["seq"] = ns.max_seq;
            n["status"] = (ageMs <= 15000LL) ? "online" : ((ageMs <= 60000LL) ? "stale" : "offline");
            n["muted"] = ns.muted != 0;
            n["presence"] = ns.presence != 0;
            n["rssi_dbm"] = ns.rssi;
            n["free_heap_kb"] = ns.free_heap_kb;
            n["backlog"] = ns.backlog;
            n["fw_version"] = ns.fw_version;
            n["model_version"] = ns.model_version;
            n["label"] = labelToStr(ns.last_label);
            n["p_snore"] = ns.last_p_snore;
            n["p_talking_alarm"] = ns.last_p_alarm;
            n["p_ambient"] = ns.last_p_ambient;
            n["rms_dbfs"] = ns.last_rms_dbfs;
            n["motion_count"] = ns.last_motion_count;
            n["motion_rms_g"] = ns.last_motion_rms_g;
            n["packets_received"] = ns.packets_rx;
            n["duplicates_dropped"] = ns.dups_dropped;
            n["seq_gaps"] = ns.seq_gaps;
            n["ack_latency_p50_ms"] = calcPercentile(ns.lat_ring, ns.lat_count, 50.0f);
            n["ack_latency_p95_ms"] = calcPercentile(ns.lat_ring, ns.lat_count, 95.0f);
            if (ns.hw_json[0] == '{') {
                JsonDocument hwDoc;
                if (deserializeJson(hwDoc, ns.hw_json) == DeserializationError::Ok) {
                    n["hw"] = hwDoc.as<JsonObject>();
                }
            }
        }

        int openAlerts = 0;
        const uint32_t nEv = (g_evtCount < GW_EVENTS_CAP) ? g_evtCount : GW_EVENTS_CAP;
        for (uint32_t i = 0; i < nEv; ++i) {
            if (strcmp(g_events[i].type, "sound_alert") == 0 && g_events[i].acked_at_ms == 0) openAlerts++;
        }
        int outboxDepth = 0;
        for (int i = 0; i < GW_OUTBOX_CAP; ++i) if (g_outbox[i].in_use) outboxDepth++;

        doc["open_alerts"] = openAlerts;
        JsonObject flag = doc["flag"].to<JsonObject>();
        flag["state"] = g_flagRaised ? "raised" : "down";
        flag["angle"] = g_flagRaised ? GW_SERVO_ANGLE_UP : GW_SERVO_ANGLE_DOWN;
        flag["since"] = g_flagSinceMs;
        flag["event_id"] = g_flagEventId;
        flag["reason"] = g_flagReason;

        JsonObject pipe = doc["pipeline"].to<JsonObject>();
        pipe["rx"] = rxTot + dupTot + rejTot;
        pipe["committed"] = rxTot;
        pipe["duplicates"] = dupTot;
        pipe["rejected"] = rejTot;
        pipe["acks"] = ackTot;

        JsonObject cloud = doc["cloud"].to<JsonObject>();
        cloud["connected"] = g_cloudConnected;
        cloud["configured"] = cloudConfigured();
        cloud["notify_channel"] = discordConfigured() ? "discord" : (telegramConfigured() ? "telegram" : "none");
        cloud["queue_depth"] = outboxDepth;
        cloud["ts_sent"] = g_tsSentCount;
        cloud["notify_sent"] = g_notifySentCount;

        JsonObject gwHw = doc["gateway_hw"].to<JsonObject>();
        gwHw["ens160"]  = (g_ens160Addr != 0) ? "ok" : "unavailable";
        gwHw["aht21"]   = g_hasAht21 ? "ok" : "unavailable";
        gwHw["bh1750"]  = g_hasBh1750 ? "ok" : "unavailable";
        gwHw["pca9685"] = g_hasPca9685 ? "ok" : "unavailable";
        gwHw["sg90"]    = "ok";
        gwHw["rgb_led"] = "ok";
        gwHw["buzzer"]  = "ok";

        // Compact history (last 24 env + last 45 telemetry points)
        JsonArray envArr = doc["env_history"].to<JsonArray>();
        const uint32_t maxEnv = (g_envCount < 24) ? g_envCount : 24;
        const uint32_t envStart = (g_envHead + GW_ENV_RING_CAP - maxEnv) % GW_ENV_RING_CAP;
        for (uint32_t i = 0; i < maxEnv; ++i) {
            const EnvSnapshot& e = g_envRing[(envStart + i) % GW_ENV_RING_CAP];
            JsonObject o = envArr.add<JsonObject>();
            o["t"] = e.ts_ms;
            if (!isnan(e.temp_c)) o["temp_c"] = roundf(e.temp_c * 100.0f) / 100.0f; else o["temp_c"] = nullptr;
            if (!isnan(e.rh_pct)) o["rh_pct"] = roundf(e.rh_pct * 10.0f) / 10.0f; else o["rh_pct"] = nullptr;
            if (!isnan(e.lux))    o["lux"]    = roundf(e.lux * 10.0f) / 10.0f; else o["lux"] = nullptr;
            if (e.eco2_ppm >= 0)  o["co2_ppm"] = e.eco2_ppm; else o["co2_ppm"] = nullptr;
            if (e.tvoc_ppb >= 0)  o["tvoc_ppb"] = e.tvoc_ppb; else o["tvoc_ppb"] = nullptr;
        }

        JsonArray telArr = doc["telemetry"].to<JsonArray>();
        const uint32_t maxTel = (g_telCount < 45) ? g_telCount : 45;
        const uint32_t telStart = (g_telHead + GW_TEL_RING_CAP - maxTel) % GW_TEL_RING_CAP;
        for (uint32_t i = 0; i < maxTel; ++i) {
            const TelemetryRecord& t = g_telRing[(telStart + i) % GW_TEL_RING_CAP];
            JsonObject o = telArr.add<JsonObject>();
            o["t"] = t.rx_ms;
            o["node_id"] = t.node_id;
            o["seq"] = t.seq;
            o["label"] = t.muted ? "muted" : labelToStr(t.label);
            o["rms_dbfs"] = t.rms_dbfs;
            o["p_snore"] = t.p_snore;
            o["p_talking_alarm"] = t.p_talking_alarm;
            o["motion_count"] = t.motion_count;
        }

        JsonArray evtArr = doc["events"].to<JsonArray>();
        const uint32_t maxEv = (nEv < 20) ? nEv : 20;
        for (uint32_t i = 0; i < maxEv; ++i) {
            const uint32_t idx = (g_evtHead + GW_EVENTS_CAP - 1 - i) % GW_EVENTS_CAP;
            const EventRecord& e = g_events[idx];
            JsonObject o = evtArr.add<JsonObject>();
            o["id"] = e.id;
            o["ts"] = e.ts_ms;
            o["node_id"] = e.node_id;
            o["type"] = e.type;
            o["label"] = e.label;
            o["confidence"] = e.confidence;
            o["detail"] = e.detail;
            o["notify_status"] = e.notify_status;
            o["servo"] = e.servo;
            if (e.acked_at_ms > 0) o["acked_at"] = e.acked_at_ms; else o["acked_at"] = nullptr;
        }
        xSemaphoreGive(mState);
    }

    sendCorsJson(200, doc);
}

// GET /api/history — up to the last 120 env snapshots and 120 telemetry records.
static void handleApiHistory() {
    JsonDocument doc;
    JsonArray envArr = doc["env"].to<JsonArray>();
    JsonArray telArr = doc["telemetry"].to<JsonArray>();

    if (xSemaphoreTake(mState, pdMS_TO_TICKS(100)) == pdTRUE) {
        const uint32_t maxEnv = (g_envCount < 120) ? g_envCount : 120;
        const uint32_t envStart = (g_envHead + GW_ENV_RING_CAP - maxEnv) % GW_ENV_RING_CAP;
        for (uint32_t i = 0; i < maxEnv; ++i) {
            const EnvSnapshot& e = g_envRing[(envStart + i) % GW_ENV_RING_CAP];
            JsonObject o = envArr.add<JsonObject>();
            o["t"] = e.ts_ms;
            if (!isnan(e.temp_c)) o["temp_c"] = roundf(e.temp_c * 100.0f) / 100.0f; else o["temp_c"] = nullptr;
            if (!isnan(e.rh_pct)) o["rh_pct"] = roundf(e.rh_pct * 10.0f) / 10.0f; else o["rh_pct"] = nullptr;
            if (!isnan(e.lux))    o["lux"]    = roundf(e.lux * 10.0f) / 10.0f; else o["lux"] = nullptr;
            if (e.eco2_ppm >= 0)  o["co2_ppm"] = e.eco2_ppm; else o["co2_ppm"] = nullptr;
            if (e.tvoc_ppb >= 0)  o["tvoc_ppb"] = e.tvoc_ppb; else o["tvoc_ppb"] = nullptr;
        }

        const uint32_t maxTel = (g_telCount < 120) ? g_telCount : 120;
        const uint32_t telStart = (g_telHead + GW_TEL_RING_CAP - maxTel) % GW_TEL_RING_CAP;
        for (uint32_t i = 0; i < maxTel; ++i) {
            const TelemetryRecord& t = g_telRing[(telStart + i) % GW_TEL_RING_CAP];
            JsonObject o = telArr.add<JsonObject>();
            o["t"] = t.rx_ms;
            o["node_id"] = t.node_id;
            o["seq"] = t.seq;
            o["label"] = t.muted ? "muted" : labelToStr(t.label);
            o["rms_dbfs"] = t.rms_dbfs;
            o["p_snore"] = t.p_snore;
            o["p_talking_alarm"] = t.p_talking_alarm;
            o["motion_count"] = t.motion_count;
            o["presence"] = t.presence;
        }
        xSemaphoreGive(mState);
    }

    sendCorsJson(200, doc);
}

// GET /api/events — all stored events, newest first.
static void handleApiEvents() {
    JsonDocument doc;
    JsonArray arr = doc["events"].to<JsonArray>();
    if (xSemaphoreTake(mState, pdMS_TO_TICKS(100)) == pdTRUE) {
        const uint32_t n = (g_evtCount < GW_EVENTS_CAP) ? g_evtCount : GW_EVENTS_CAP;
        for (uint32_t i = 0; i < n; ++i) {
            const uint32_t idx = (g_evtHead + GW_EVENTS_CAP - 1 - i) % GW_EVENTS_CAP;
            const EventRecord& e = g_events[idx];
            JsonObject o = arr.add<JsonObject>();
            o["id"] = e.id;
            o["ts"] = e.ts_ms;
            o["node_id"] = e.node_id;
            o["type"] = e.type;
            o["label"] = e.label;
            o["confidence"] = e.confidence;
            o["detail"] = e.detail;
            o["telegram"] = e.notify_status;
            o["servo"] = e.servo;
            if (e.acked_at_ms > 0) o["acked_at"] = e.acked_at_ms; else o["acked_at"] = nullptr;
        }
        xSemaphoreGive(mState);
    }
    sendCorsJson(200, doc);
}

// POST /api/flag {"action":"up"|"down"} — manually moves the SG90 flag.
// Returns 400 on invalid JSON or action.
static void handleApiFlag() {
    JsonDocument body;
    if (deserializeJson(body, g_http.arg("plain")) != DeserializationError::Ok) {
        JsonDocument err; err["ok"] = false; err["error"] = "invalid JSON";
        sendCorsJson(400, err);
        return;
    }
    const char* action = body["action"] | "down";
    if (strcmp(action, "up") != 0 && strcmp(action, "down") != 0) {
        JsonDocument err; err["ok"] = false; err["error"] = "action must be 'up' or 'down'";
        sendCorsJson(400, err);
        return;
    }
    const bool up = (strcmp(action, "up") == 0);
    setFlagPosition(up, "", "manual dashboard test");
    JsonDocument res;
    res["ok"] = true;
    res["flag"] = up ? "raised" : "down";
    sendCorsJson(200, res);
}

// GET /api/i2c — scans the Gateway I2C bus and returns the responding addresses.
static void handleApiI2cScan() {
    JsonDocument doc;
    doc["sda"] = GW_I2C_SDA;
    doc["scl"] = GW_I2C_SCL;
    JsonArray addrs = doc["found"].to<JsonArray>();
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(200)) == pdTRUE) {
        for (uint8_t a = 1; a < 127; ++a) {
            if (i2cProbe(a)) {
                char hex[8];
                snprintf(hex, sizeof(hex), "0x%02X", a);
                addrs.add(hex);
            }
        }
        xSemaphoreGive(mI2c);
    }
    sendCorsJson(200, doc);
}

// POST /api/buzzer — plays a short double beep (buzzer test).
static void handleApiBuzzer() {
    gwBuzzerBeep(2, 120, 80);
    JsonDocument res;
    res["ok"] = true;
    sendCorsJson(200, res);
}

// POST /api/notify/test — queues a test alert to Discord (or Telegram if Discord
// is not set). Returns 400 if no notifier is configured.
static void handleApiNotifyTest() {
    if (!notifyConfigured()) {
        JsonDocument err;
        err["ok"] = false;
        err["error"] = "Configure DISCORD_BOT_TOKEN/CHANNEL_ID or TELEGRAM_BOT_TOKEN/CHAT_ID in secrets.h";
        sendCorsJson(400, err);
        return;
    }
    const char* msg = "Test alert from SleepGuardian ESP32-S3 Standalone Gateway — notification path verified.";
    if (xSemaphoreTake(mState, pdMS_TO_TICKS(50)) == pdTRUE) {
        if (discordConfigured()) enqueueOutboxLocked(TARGET_DISCORD, "", "SleepGuardian Test Alert", msg);
        else if (telegramConfigured()) enqueueOutboxLocked(TARGET_TELEGRAM, "", "SleepGuardian Test Alert", msg);
        xSemaphoreGive(mState);
    }
    JsonDocument res; res["ok"] = true; res["queued"] = true;
    sendCorsJson(200, res);
}

// Fallback handler: answers CORS preflight (OPTIONS -> 204); handles
// POST /api/events/{id}/ack (marks the event acknowledged and lowers the flag
// once no sound_alert is still open); everything else returns 404.
static void handleNotFound() {
    if (g_http.method() == HTTP_OPTIONS) {
        g_http.sendHeader("Access-Control-Allow-Origin", "*");
        g_http.sendHeader("Access-Control-Allow-Methods", "GET,POST,OPTIONS");
        g_http.sendHeader("Access-Control-Allow-Headers", "Content-Type");
        g_http.send(204);
        return;
    }

    // Match POST /api/events/{id}/ack
    const String uri = g_http.uri();
    if (g_http.method() == HTTP_POST && uri.startsWith("/api/events/") && uri.endsWith("/ack")) {
        const String evtId = uri.substring(strlen("/api/events/"), uri.length() - strlen("/ack"));
        bool found = false;
        int openRemaining = 0;
        if (xSemaphoreTake(mState, pdMS_TO_TICKS(100)) == pdTRUE) {
            const uint32_t n = (g_evtCount < GW_EVENTS_CAP) ? g_evtCount : GW_EVENTS_CAP;
            for (uint32_t i = 0; i < n; ++i) {
                EventRecord& e = g_events[i];
                if (evtId.equals(e.id) && e.acked_at_ms == 0) {
                    e.acked_at_ms = nowMs();
                    found = true;
                }
                if (strcmp(e.type, "sound_alert") == 0 && e.acked_at_ms == 0) openRemaining++;
            }
            xSemaphoreGive(mState);
        }
        if (found) persistEventsToFlash();
        if (openRemaining == 0 && g_flagRaised) {
            setFlagPosition(false, "", "acknowledged");
        }
        JsonDocument res;
        res["ok"] = true;
        res["id"] = evtId;
        res["flag"] = g_flagRaised ? "raised" : "down";
        sendCorsJson(200, res);
        return;
    }

    JsonDocument err;
    err["error"] = "not found";
    sendCorsJson(404, err);
}

// ============================================================================
// Setup & Main Loop (Core 1: Embedded MQTT Broker + HTTP REST Server)
// ============================================================================
// Boot sequence: create mutexes, allocate tables (PSRAM preferred, halts on failure),
// mount LittleFS and restore events, init LED/buzzer/I2C/servo (flag down), start
// SoftAP+STA, embedded MQTT broker and HTTP server, then launch env_task and uplink_task.
void setup() {
    Serial.begin(115200);
    delay(400);
    g_bootMillis = millis();

    Serial.printf("\n=== SleepGuardian ESP32-S3 Standalone Gateway fw=%s PSRAM=%uKB ===\n",
                  GW_FW_VERSION, static_cast<unsigned>(ESP.getPsramSize() / 1024));

    mI2c   = xSemaphoreCreateMutex();
    mState = xSemaphoreCreateMutex();

    // Allocate PSRAM-backed tables
    auto allocBuf = [](size_t bytes) -> void* {
        void* p = psramFound() ? ps_malloc(bytes) : malloc(bytes);
        if (p) memset(p, 0, bytes);
        return p;
    };
    g_nodes   = static_cast<NodeState*>(allocBuf(GW_MAX_NODES * sizeof(NodeState)));
    g_envRing = static_cast<EnvSnapshot*>(allocBuf(GW_ENV_RING_CAP * sizeof(EnvSnapshot)));
    g_telRing = static_cast<TelemetryRecord*>(allocBuf(GW_TEL_RING_CAP * sizeof(TelemetryRecord)));
    g_events  = static_cast<EventRecord*>(allocBuf(GW_EVENTS_CAP * sizeof(EventRecord)));
    g_outbox  = static_cast<OutboxItem*>(allocBuf(GW_OUTBOX_CAP * sizeof(OutboxItem)));

    if (!g_nodes || !g_envRing || !g_telRing || !g_events || !g_outbox) {
        Serial.println("[FATAL] PSRAM/RAM allocation failed!");
        while (true) delay(1000);
    }

    if (LittleFS.begin(true)) {
        loadEventsFromFlash();
    } else {
        Serial.println("[GW-FS] WARNING: LittleFS mount failed");
    }

    // Hardware init: RGB LED + Buzzer + I2C room sensors + SG90 flag rest at 0 deg
    gwLedInit();
    gwBuzzerInit();
    gwLedSetRgb(0, 80, 255); // Blue = booting
    gwBuzzerBeep(1, 80, 0);  // Short boot chirp
    initGatewayI2c();
    servoInit();
    setFlagPosition(false, "", "boot_rest");

    // Start Dual Wi-Fi: SoftAP for Sensor Nodes + STA for Internet/LAN
    WiFi.mode(WIFI_AP_STA);
    WiFi.softAP(GW_AP_SSID, GW_AP_PASSWORD, GW_AP_CHANNEL, 0, GW_AP_MAX_CLIENTS);
    Serial.printf("[GW-AP] SoftAP '%s' ready @ %s\n", GW_AP_SSID, WiFi.softAPIP().toString().c_str());

    // Start Embedded MQTT Broker (:1883)
    g_broker.subscribe("sg/v1/node/+/telemetry", [](const char* topic, const char* payload) {
        String t(topic);
        int p1 = t.indexOf("sg/v1/node/");
        if (p1 != 0) return;
        int p2 = t.indexOf('/', 11);
        if (p2 < 0) return;
        String nid = t.substring(11, p2);
        handleNodeTelemetry(nid.c_str(), String(payload));
    });
    g_broker.subscribe("sg/v1/node/+/status", [](const char* topic, const char* payload) {
        String t(topic);
        int p1 = t.indexOf("sg/v1/node/");
        if (p1 != 0) return;
        int p2 = t.indexOf('/', 11);
        if (p2 < 0) return;
        String nid = t.substring(11, p2);
        handleNodeStatus(nid.c_str(), String(payload));
    });
    g_broker.begin();
    Serial.printf("[GW-MQTT] Embedded broker listening on :%d\n", GW_MQTT_PORT);

    // Start HTTP REST API + Embedded Web Dashboard (:80)
    g_http.on("/", HTTP_GET, []() {
        g_http.send_P(200, "text/html", GATEWAY_DASHBOARD_HTML);
    });
    g_http.on("/3d", HTTP_GET, []() {
        g_http.sendHeader("Content-Encoding", "gzip");
        g_http.sendHeader("Cache-Control", "public, max-age=3600");
        g_http.send_P(200, "text/html", reinterpret_cast<const char*>(GATEWAY_3D_HTML_GZ), GATEWAY_3D_HTML_GZ_LEN);
    });
    g_http.on("/api/health",      HTTP_GET,  handleApiHealth);
    g_http.on("/api/i2c",         HTTP_GET,  handleApiI2cScan);
    g_http.on("/api/dashboard",   HTTP_GET,  handleApiDashboard);
    g_http.on("/api/state",       HTTP_GET,  handleApiState);
    g_http.on("/api/live",        HTTP_GET,  handleApiState);
    g_http.on("/api/history",     HTTP_GET,  handleApiHistory);
    g_http.on("/api/events",      HTTP_GET,  handleApiEvents);
    g_http.on("/api/flag",        HTTP_POST, handleApiFlag);
    g_http.on("/api/buzzer",      HTTP_POST, handleApiBuzzer);
    g_http.on("/api/notify/test", HTTP_POST, handleApiNotifyTest);
    g_http.onNotFound(handleNotFound);
    g_http.begin();
    Serial.printf("[GW-HTTP] REST API listening on :%d\n", GW_HTTP_PORT);

    // Launch FreeRTOS worker tasks on Core 0
    xTaskCreatePinnedToCore(env_task,    "gw_env",    GW_STACK_ENV_TASK,    nullptr, GW_PRIO_ENV_TASK,    nullptr, 0);
    xTaskCreatePinnedToCore(uplink_task, "gw_uplink", GW_STACK_UPLINK_TASK, nullptr, GW_PRIO_UPLINK_TASK, nullptr, 0);
}

// Services the MQTT broker and HTTP server, and updates the status LED every 500 ms:
// red/amber blink = flag raised, green = STA online, blue pulse = SoftAP only.
void loop() {
    g_broker.loop();
    g_http.handleClient();

    static uint32_t lastLedMs = 0;
    static bool ledBlink = false;
    if (millis() - lastLedMs >= 500) {
        lastLedMs = millis();
        ledBlink = !ledBlink;
        if (g_flagRaised) {
            gwLedSetRgb(ledBlink ? 255 : 40, ledBlink ? 40 : 0, 0); // Red/Amber alert blink
        } else if (g_staConnected) {
            gwLedSetRgb(0, 180, 40);                              // Solid Green = Online
        } else {
            gwLedSetRgb(0, ledBlink ? 90 : 15, ledBlink ? 220 : 40); // Blue pulse = SoftAP only
        }
    }
    delay(2);
}
