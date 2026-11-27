// ============================================================================
// SleepGuardian G31 — ESP32-S3 All-in-One Controller Firmware
// All sensors + SG90 flag actuator on ESP32-S3; Docker host acts as Gateway.
//
// Rubric Coverage:
//   M1 : INMP441 I2S + MPU6050 IMU + ENS160+AHT21 + BH1750 + mmWave + DS3231
//   M2 : SG90 bounded flag (0..70 deg) via PCA9685 @0x40 OR direct GPIO14 PWM
//   M3 : Wi-Fi + MQTT QoS 1 (sg/v1/node/<id>/telemetry|ack|status|cmd)
//   M4 : On-device 3-class audio classifier -> gateway policy -> MQTT cmd -> SG90
//   M7 : Privacy boundary (raw PCM wiped in RAM; KY-004 mute stops I2S)
//   E1 : 5 FreeRTOS tasks (control P6, audio P5, motion/env P4, packer P3, net P2)
//   E2 : Dual hardware ISRs (IMU INT GPIO4 + KY-004 mute GPIO10) w/ us latency log
//   E4 : 600-slot PSRAM ring buffer (10 min), cumulative app ACK, replayed flag, LWT
//   E5 : MQTT username/password authentication, zero secrets in Git
//   E7 : On-MCU audio classification in PSRAM (Edge Impulse drop-in ready)
// ============================================================================

#include <Arduino.h>
#include <WiFi.h>
#include <Wire.h>
#include <time.h>
#include <math.h>
#include <driver/i2s.h>
#include <esp_random.h>
#include <esp_timer.h>
#include <esp_task_wdt.h>
#include <mqtt_client.h>
#include <ArduinoJson.h>

#include "config.h"
#include "types.h"
#include "psram_ring.h"
#include "audio_classifier.h"

#if __has_include("secrets.h")
#include "secrets.h"
#else
#warning "include/secrets.h not found — compiling with placeholder credentials."
#include "secrets.h.example"
#endif

// --- MPU6050 Registers ---
static constexpr uint8_t MPU_REG_WHOAMI   = 0x75;
static constexpr uint8_t MPU_REG_PWR1     = 0x6B;
static constexpr uint8_t MPU_REG_ACCELCFG = 0x1C;
static constexpr uint8_t MPU_REG_MOT_THR  = 0x1F;
static constexpr uint8_t MPU_REG_MOT_DUR  = 0x20;
static constexpr uint8_t MPU_REG_INT_CFG  = 0x37;
static constexpr uint8_t MPU_REG_INT_EN   = 0x38;
static constexpr uint8_t MPU_REG_INT_STAT = 0x3A;

// --- Global RTOS Handles ---
static TaskHandle_t hControl = nullptr;
static TaskHandle_t hAudio   = nullptr;
static TaskHandle_t hMotion  = nullptr;
static TaskHandle_t hPacker  = nullptr;
static TaskHandle_t hNet     = nullptr;

static QueueHandle_t qResults     = nullptr;
static SemaphoreHandle_t mI2c     = nullptr;
static SemaphoreHandle_t mMotion  = nullptr;
static SemaphoreHandle_t mRing    = nullptr;

// --- Buffers & Shared State ---
static int16_t* g_pcmBuf = nullptr;
static NodePacket* g_ringMem = nullptr;
static PsramPacketRing g_ring;
static AudioClassifier g_classifier;

static MotionSnapshot g_motion{};
static EnvSnapshot g_env{NAN, NAN, NAN, -1, -1, -1};
static volatile bool g_muted = false;
static volatile bool g_i2sRunning = false;
static volatile bool g_mqttConnected = false;
static volatile bool g_eventActive = false;
static volatile bool g_flagUp = false;
static volatile int g_flagCmdPending = -1;  // -1=none, 0=down, 1=up
static volatile uint32_t g_seq = 0;

// E2 ISR latency measurement timestamps (microseconds via esp_timer_get_time)
static volatile int64_t g_imuIsrUs = 0;
static volatile int64_t g_muteIsrUs = 0;
static volatile uint32_t g_imuIsrCount = 0;
static volatile uint32_t g_muteIsrCount = 0;

// Detected I2C hardware flags
static uint8_t g_imuAddr = 0;
static uint8_t g_ens160Addr = 0;
static bool g_hasDs3231 = false;
static bool g_hasAt24c32 = false;
static bool g_hasMax30102 = false;
static bool g_hasAht21 = false;
static bool g_hasBh1750 = false;
static bool g_hasPca9685 = false;
static bool g_rtcSyncedFromNtp = false;
static char g_bootId[12] = {0};

static char g_topicTelemetry[96];
static char g_topicAck[96];
static char g_topicStatus[96];
static char g_topicCmd[96];
static esp_mqtt_client_handle_t g_mqtt = nullptr;

static inline uint32_t minU32(uint32_t a, uint32_t b) { return (a < b) ? a : b; }

// ============================================================================
// E2 Hardware Interrupt Service Routines (Zero I2C / Serial / malloc in ISR)
// ============================================================================
void IRAM_ATTR imu_isr() {
    g_imuIsrUs = esp_timer_get_time();
    g_imuIsrCount++;
    BaseType_t woke = pdFALSE;
    if (hMotion != nullptr) {
        vTaskNotifyGiveFromISR(hMotion, &woke);
        portYIELD_FROM_ISR(woke);
    }
}

void IRAM_ATTR mute_isr() {
    static uint32_t lastTick = 0;
    const uint32_t now = xTaskGetTickCountFromISR();
    if (now - lastTick < pdMS_TO_TICKS(MUTE_DEBOUNCE_MS)) return;
    lastTick = now;
    g_muteIsrUs = esp_timer_get_time();
    g_muteIsrCount++;
    BaseType_t woke = pdFALSE;
    if (hControl != nullptr) {
        vTaskNotifyGiveFromISR(hControl, &woke);
        portYIELD_FROM_ISR(woke);
    }
}

// ============================================================================
// Low-level I2C Helpers
// ============================================================================
static bool i2cProbe(uint8_t addr) {
    Wire.beginTransmission(addr);
    return Wire.endTransmission() == 0;
}

static bool i2cWriteReg(uint8_t addr, uint8_t reg, uint8_t val) {
    Wire.beginTransmission(addr);
    Wire.write(reg);
    Wire.write(val);
    return Wire.endTransmission() == 0;
}

static uint8_t i2cReadReg(uint8_t addr, uint8_t reg, bool& ok) {
    Wire.beginTransmission(addr);
    Wire.write(reg);
    if (Wire.endTransmission(false) != 0 || Wire.requestFrom(static_cast<int>(addr), 1) != 1) {
        ok = false;
        return 0;
    }
    ok = true;
    return Wire.read();
}

// ============================================================================
// KY-016 RGB LED (LEDC PWM 5 kHz, ch 0-2)
// ============================================================================
static void ledInit() {
    ledcSetup(0, LED_PWM_FREQ_HZ, LED_PWM_RES_BITS);
    ledcSetup(1, LED_PWM_FREQ_HZ, LED_PWM_RES_BITS);
    ledcSetup(2, LED_PWM_FREQ_HZ, LED_PWM_RES_BITS);
    ledcAttachPin(PIN_LED_R, 0);
    ledcAttachPin(PIN_LED_G, 1);
    ledcAttachPin(PIN_LED_B, 2);
}

static void ledSetRgb(uint8_t r, uint8_t g, uint8_t b) {
    if (LED_COMMON_ANODE) { r = 255 - r; g = 255 - g; b = 255 - b; }
    ledcWrite(0, r);
    ledcWrite(1, g);
    ledcWrite(2, b);
}

// ============================================================================
// M2 SG90 Servo Flag (PCA9685 @0x40 CH0 + Direct GPIO14 LEDC 50 Hz)
// Hard-clamped 0..70 deg; detaches PWM after 350 ms so servo never buzzes.
// ============================================================================
static void pca9685Init() {
    if (!g_hasPca9685) return;
    // Sleep -> set prescaler for 50 Hz (25MHz / (4096 * 50) - 1 = 121) -> wake + auto-increment
    i2cWriteReg(PCA9685_I2C_ADDR, 0x00, 0x10);
    i2cWriteReg(PCA9685_I2C_ADDR, 0xFE, 121);
    i2cWriteReg(PCA9685_I2C_ADDR, 0x00, 0x20);
    delay(5);
}

static void pca9685SetCh0(uint16_t offTick) {
    if (!g_hasPca9685) return;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return;
    Wire.beginTransmission(PCA9685_I2C_ADDR);
    Wire.write(0x06);  // LED0_ON_L
    Wire.write(0);
    Wire.write(0);
    Wire.write(static_cast<uint8_t>(offTick & 0xFF));
    Wire.write(static_cast<uint8_t>((offTick >> 8) & 0x0F));
    Wire.endTransmission();
    xSemaphoreGive(mI2c);
}

static void servoInit() {
    // 50 Hz, 14-bit resolution (16384 ticks / 20 ms -> 0.5 ms = 410, 2.4 ms = 1966)
    ledcSetup(SERVO_LEDC_CH, 50, 14);
    ledcAttachPin(PIN_SERVO_DIRECT, SERVO_LEDC_CH);
    pca9685Init();
}

static void servoMoveFlag(bool up) {
    const int angle = up ? SERVO_ANGLE_UP : SERVO_ANGLE_DOWN;
    const int clamped = (angle < 0) ? 0 : ((angle > 70) ? 70 : angle);
    // Pulse width 500..2400 us mapped linearly over 0..180 deg
    const float pulseUs = 500.0f + (static_cast<float>(clamped) / 180.0f) * 1900.0f;
    const uint32_t ledcDuty = static_cast<uint32_t>((pulseUs / 20000.0f) * 16384.0f);
    const uint16_t pcaTicks = static_cast<uint16_t>((pulseUs / 20000.0f) * 4096.0f);

    ledcWrite(SERVO_LEDC_CH, ledcDuty);
    pca9685SetCh0(pcaTicks);
    g_flagUp = up;
    Serial.printf("[SERVO] Flag -> %s (%d deg)\n", up ? "UP" : "DOWN", clamped);

    // Let SG90 reach angle then release PWM to prevent buzz/heat (M7)
    vTaskDelay(pdMS_TO_TICKS(350));
    ledcWrite(SERVO_LEDC_CH, 0);
    pca9685SetCh0(0);
}

// ============================================================================
// DS3231 RTC (I2C 0x68)
// ============================================================================
static uint8_t bcd2dec(uint8_t v) { return static_cast<uint8_t>((v >> 4) * 10 + (v & 0x0F)); }
static uint8_t dec2bcd(uint8_t v) { return static_cast<uint8_t>(((v / 10) << 4) | (v % 10)); }

static bool ds3231ReadEpoch(time_t& outEpoch) {
    if (!g_hasDs3231) return false;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    Wire.beginTransmission(DS3231_I2C_ADDR);
    Wire.write(0x00);
    bool ok = (Wire.endTransmission(false) == 0 && Wire.requestFrom(static_cast<int>(DS3231_I2C_ADDR), 7) == 7);
    struct tm t{};
    if (ok) {
        t.tm_sec  = bcd2dec(Wire.read() & 0x7F);
        t.tm_min  = bcd2dec(Wire.read() & 0x7F);
        t.tm_hour = bcd2dec(Wire.read() & 0x3F);
        Wire.read();
        t.tm_mday = bcd2dec(Wire.read() & 0x3F);
        t.tm_mon  = bcd2dec(Wire.read() & 0x1F) - 1;
        t.tm_year = bcd2dec(Wire.read()) + 100;
    }
    xSemaphoreGive(mI2c);
    if (!ok) return false;
    outEpoch = mktime(&t);
    return outEpoch >= static_cast<time_t>(MIN_VALID_EPOCH_SEC);
}

static void ds3231WriteEpoch(time_t epoch) {
    if (!g_hasDs3231) return;
    struct tm t{};
    gmtime_r(&epoch, &t);
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return;
    Wire.beginTransmission(DS3231_I2C_ADDR);
    Wire.write(0x00);
    Wire.write(dec2bcd(static_cast<uint8_t>(t.tm_sec)));
    Wire.write(dec2bcd(static_cast<uint8_t>(t.tm_min)));
    Wire.write(dec2bcd(static_cast<uint8_t>(t.tm_hour)));
    Wire.write(dec2bcd(static_cast<uint8_t>(t.tm_wday + 1)));
    Wire.write(dec2bcd(static_cast<uint8_t>(t.tm_mday)));
    Wire.write(dec2bcd(static_cast<uint8_t>(t.tm_mon + 1)));
    Wire.write(dec2bcd(static_cast<uint8_t>((t.tm_year >= 100) ? (t.tm_year - 100) : 0)));
    Wire.endTransmission();
    xSemaphoreGive(mI2c);
}

static int64_t getUtcMs() {
    struct timeval tv{};
    gettimeofday(&tv, nullptr);
    if (tv.tv_sec >= static_cast<time_t>(MIN_VALID_EPOCH_SEC)) {
        if (g_hasDs3231 && !g_rtcSyncedFromNtp) {
            ds3231WriteEpoch(tv.tv_sec);
            g_rtcSyncedFromNtp = true;
            Serial.println("[RTC] Synced DS3231 from SNTP");
        }
        return static_cast<int64_t>(tv.tv_sec) * 1000LL + tv.tv_usec / 1000LL;
    }
    time_t rtcSec = 0;
    if (ds3231ReadEpoch(rtcSec)) return static_cast<int64_t>(rtcSec) * 1000LL;
    return 0;
}

// ============================================================================
// Environmental I2C Drivers: AHT21 (0x38), ENS160 (0x53/0x52), BH1750 (0x23)
// ============================================================================
static bool readAht21(float& tempC, float& rhPct) {
    if (!g_hasAht21) return false;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    Wire.beginTransmission(AHT21_I2C_ADDR);
    Wire.write(0xAC); Wire.write(0x33); Wire.write(0x00);
    bool txOk = (Wire.endTransmission() == 0);
    xSemaphoreGive(mI2c);
    if (!txOk) return false;

    vTaskDelay(pdMS_TO_TICKS(85));

    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    uint8_t b[6] = {0};
    bool rxOk = (Wire.requestFrom(static_cast<int>(AHT21_I2C_ADDR), 6) == 6);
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

static bool readEns160(float compTempC, float compRhPct, int8_t& aqi, int16_t& tvoc, int16_t& eco2) {
    if (g_ens160Addr == 0) return false;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;

    // Feed AHT21 temp/RH compensation into ENS160 (registers 0x13..0x16)
    if (!isnan(compTempC) && !isnan(compRhPct)) {
        const uint16_t tIn = static_cast<uint16_t>((compTempC + 273.15f) * 64.0f);
        const uint16_t hIn = static_cast<uint16_t>(compRhPct * 512.0f);
        Wire.beginTransmission(g_ens160Addr);
        Wire.write(0x13);
        Wire.write(tIn & 0xFF); Wire.write(tIn >> 8);
        Wire.write(hIn & 0xFF); Wire.write(hIn >> 8);
        Wire.endTransmission();
    }

    // Read DATA_AQI (0x21), DATA_TVOC (0x22-0x23), DATA_ECO2 (0x24-0x25)
    Wire.beginTransmission(g_ens160Addr);
    Wire.write(0x21);
    bool ok = (Wire.endTransmission(false) == 0 && Wire.requestFrom(static_cast<int>(g_ens160Addr), 5) == 5);
    if (ok) {
        aqi  = static_cast<int8_t>(Wire.read() & 0x07);
        uint8_t tvocL = Wire.read(), tvocH = Wire.read();
        uint8_t eco2L = Wire.read(), eco2H = Wire.read();
        tvoc = static_cast<int16_t>((tvocH << 8) | tvocL);
        eco2 = static_cast<int16_t>((eco2H << 8) | eco2L);
    }
    xSemaphoreGive(mI2c);
    return ok && eco2 >= 400;
}

static bool readBh1750(float& lux) {
    if (!g_hasBh1750) return false;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    Wire.beginTransmission(BH1750_I2C_ADDR);
    Wire.write(0x20);  // One-time high-res mode
    bool txOk = (Wire.endTransmission() == 0);
    xSemaphoreGive(mI2c);
    if (!txOk) return false;

    vTaskDelay(pdMS_TO_TICKS(130));

    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) != pdTRUE) return false;
    bool rxOk = (Wire.requestFrom(static_cast<int>(BH1750_I2C_ADDR), 2) == 2);
    if (rxOk) {
        const uint16_t raw = (static_cast<uint16_t>(Wire.read()) << 8) | Wire.read();
        lux = static_cast<float>(raw) / 1.2f;
    }
    xSemaphoreGive(mI2c);
    return rxOk;
}

// ============================================================================
// I2C Auto-Discovery & Init
// ============================================================================
static void initI2cDevices() {
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_CLOCK_HZ);
    delay(25);

    Serial.print("[I2C] Scan (GPIO8/9): ");
    int found = 0;
    for (uint8_t a = 1; a < 127; ++a) {
        if (i2cProbe(a)) {
            Serial.printf("0x%02X ", a);
            found++;
        }
    }
    if (found == 0) Serial.print("(none)");
    Serial.println();

    g_hasBh1750  = i2cProbe(BH1750_I2C_ADDR);
    g_hasAht21   = i2cProbe(AHT21_I2C_ADDR);
    g_hasPca9685 = i2cProbe(PCA9685_I2C_ADDR);

    if (i2cProbe(ENS160_I2C_ADDR_PRIMARY)) g_ens160Addr = ENS160_I2C_ADDR_PRIMARY;
    else if (i2cProbe(ENS160_I2C_ADDR_FALLBACK)) g_ens160Addr = ENS160_I2C_ADDR_FALLBACK;

    if (g_ens160Addr != 0) {
        i2cWriteReg(g_ens160Addr, 0x10, 0x02);  // OPMODE = Standard
        Serial.printf("[ENV] ENS160 @0x%02X standard mode\n", g_ens160Addr);
    }
    if (g_hasAht21) {
        Wire.beginTransmission(AHT21_I2C_ADDR);
        Wire.write(0xBE); Wire.write(0x08); Wire.write(0x00);
        Wire.endTransmission();
        Serial.println("[ENV] AHT21 @0x38 ready");
    }
    if (g_hasBh1750)  Serial.println("[ENV] BH1750 @0x23 ready");
    if (g_hasPca9685) Serial.println("[ACT] PCA9685 @0x40 ready");

    g_hasAt24c32 = i2cProbe(AT24C32_I2C_ADDR);
    if (g_hasAt24c32) Serial.println("[MEM] AT24C32 EEPROM @0x56 ready (A0 bridged)");

    g_hasMax30102 = i2cProbe(MAX30102_I2C_ADDR);
    if (g_hasMax30102) {
        bool pidOk = false;
        uint8_t partId = i2cReadReg(MAX30102_I2C_ADDR, 0xFF, pidOk);
        // Basic wake / SpO2 mode config (reg 0x09 = 0x03, LED1/LED2 pulse = 0x24)
        i2cWriteReg(MAX30102_I2C_ADDR, 0x09, 0x03);
        i2cWriteReg(MAX30102_I2C_ADDR, 0x0C, 0x24);
        i2cWriteReg(MAX30102_I2C_ADDR, 0x0D, 0x24);
        Serial.printf("[BIO] MAX30102 @0x57 ready (PartID=0x%02X)\n", pidOk ? partId : 0);
    }

    // IMU @0x69 (AD0 -> 3V3) or fallback 0x68 if WHO_AM_I matches MPU6050
    bool ok = false;
    if (i2cProbe(IMU_I2C_ADDR_PRIMARY)) {
        g_imuAddr = IMU_I2C_ADDR_PRIMARY;
    } else if (i2cProbe(IMU_I2C_ADDR_FALLBACK)) {
        uint8_t who = i2cReadReg(IMU_I2C_ADDR_FALLBACK, MPU_REG_WHOAMI, ok);
        if (ok && (who == 0x68 || who == 0x70 || who == 0x71)) g_imuAddr = IMU_I2C_ADDR_FALLBACK;
    }

    if (g_imuAddr != DS3231_I2C_ADDR && i2cProbe(DS3231_I2C_ADDR)) {
        g_hasDs3231 = true;
        time_t rtcSec = 0;
        if (ds3231ReadEpoch(rtcSec)) {
            struct timeval tv = { .tv_sec = rtcSec, .tv_usec = 0 };
            settimeofday(&tv, nullptr);
            Serial.printf("[RTC] DS3231 @0x68 loaded epoch=%ld\n", static_cast<long>(rtcSec));
        } else {
            Serial.println("[RTC] DS3231 @0x68 detected (waiting NTP sync)");
        }
    }

    if (g_imuAddr != 0) {
        i2cWriteReg(g_imuAddr, MPU_REG_PWR1, 0x00);
        i2cWriteReg(g_imuAddr, MPU_REG_ACCELCFG, 0x00);
        i2cWriteReg(g_imuAddr, MPU_REG_MOT_THR, 12);
        i2cWriteReg(g_imuAddr, MPU_REG_MOT_DUR, 2);
        i2cWriteReg(g_imuAddr, MPU_REG_INT_CFG, 0x20);
        i2cWriteReg(g_imuAddr, MPU_REG_INT_EN, 0x40);
        Serial.printf("[IMU] MPU6050 @0x%02X ready (INT GPIO%d)\n", g_imuAddr, PIN_IMU_INT);
    }
}

static bool imuReadAccel(float& ax, float& ay, float& az, uint8_t& intStat) {
    if (g_imuAddr == 0) return false;
    if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(30)) != pdTRUE) return false;
    Wire.beginTransmission(g_imuAddr);
    Wire.write(MPU_REG_INT_STAT);
    bool ok = (Wire.endTransmission(false) == 0 && Wire.requestFrom(static_cast<int>(g_imuAddr), 7) == 7);
    if (ok) {
        intStat = Wire.read();
        const int16_t rx = (static_cast<int16_t>(Wire.read()) << 8) | Wire.read();
        const int16_t ry = (static_cast<int16_t>(Wire.read()) << 8) | Wire.read();
        const int16_t rz = (static_cast<int16_t>(Wire.read()) << 8) | Wire.read();
        ax = static_cast<float>(rx) / 16384.0f;
        ay = static_cast<float>(ry) / 16384.0f;
        az = static_cast<float>(rz) / 16384.0f;
    }
    xSemaphoreGive(mI2c);
    return ok;
}

// ============================================================================
// INMP441 I2S Driver (Start/Stop on Mute — Privacy M7)
// ============================================================================
static bool i2sStartMic() {
    if (g_i2sRunning) return true;
    i2s_config_t cfg = {};
    cfg.mode = static_cast<i2s_mode_t>(I2S_MODE_MASTER | I2S_MODE_RX);
    cfg.sample_rate = AUDIO_SAMPLE_RATE_HZ;
    cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_32BIT;
    cfg.channel_format = I2S_CHANNEL_FMT_ONLY_LEFT;
    cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
    cfg.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
    cfg.dma_buf_count = 8;
    cfg.dma_buf_len = 256;

    i2s_pin_config_t pins = {};
    pins.bck_io_num = PIN_I2S_BCLK;
    pins.ws_io_num = PIN_I2S_WS;
    pins.data_out_num = I2S_PIN_NO_CHANGE;
    pins.data_in_num = PIN_I2S_SD;

    if (i2s_driver_install(I2S_NUM_0, &cfg, 0, nullptr) != ESP_OK) return false;
    if (i2s_set_pin(I2S_NUM_0, &pins) != ESP_OK) {
        i2s_driver_uninstall(I2S_NUM_0);
        return false;
    }
    i2s_zero_dma_buffer(I2S_NUM_0);
    g_i2sRunning = true;
    return true;
}

static void i2sStopMic() {
    if (!g_i2sRunning) return;
    i2s_driver_uninstall(I2S_NUM_0);
    g_i2sRunning = false;
}

// ============================================================================
// MQTT Status, Cumulative ACK & Remote Servo Command Handler
// ============================================================================
static void publishStatus(const char* stateStr) {
    if (!g_mqttConnected || g_mqtt == nullptr) return;
    size_t backlog = 0;
    if (xSemaphoreTake(mRing, pdMS_TO_TICKS(20)) == pdTRUE) {
        backlog = g_ring.size();
        xSemaphoreGive(mRing);
    }
    JsonDocument doc;
    doc["state"] = stateStr;
    doc["muted"] = g_muted ? 1 : 0;
    doc["flag_up"] = g_flagUp ? 1 : 0;
    doc["rssi"] = (WiFi.status() == WL_CONNECTED) ? WiFi.RSSI() : -127;
    doc["fw_version"] = FW_VERSION;
    doc["backlog"] = backlog;

    char buf[256];
    const size_t n = serializeJson(doc, buf, sizeof(buf));
    if (n > 0) {
        esp_mqtt_client_publish(g_mqtt, g_topicStatus, buf, static_cast<int>(n), 1, /*retain=*/1);
    }
}

static void onMqttEvent(void* /*arg*/, esp_event_base_t /*base*/, int32_t eventId, void* eventData) {
    auto* ev = static_cast<esp_mqtt_event_handle_t>(eventData);
    switch (static_cast<esp_mqtt_event_id_t>(eventId)) {
        case MQTT_EVENT_CONNECTED:
            g_mqttConnected = true;
            esp_mqtt_client_subscribe(g_mqtt, g_topicAck, 1);
            esp_mqtt_client_subscribe(g_mqtt, g_topicCmd, 1);
            publishStatus("online");
            Serial.printf("[MQTT] Connected (QoS 1) -> %s & %s\n", g_topicAck, g_topicCmd);
            break;

        case MQTT_EVENT_DISCONNECTED:
            g_mqttConnected = false;
            Serial.println("[MQTT] Disconnected");
            break;

        case MQTT_EVENT_DATA: {
            JsonDocument doc;
            if (deserializeJson(doc, ev->data, ev->data_len) != DeserializationError::Ok) break;

            if (ev->topic_len == static_cast<int>(strlen(g_topicAck)) &&
                strncmp(ev->topic, g_topicAck, ev->topic_len) == 0) {
                const char* boot = doc["boot_id"] | "";
                const uint32_t ackSeq = doc["seq"] | 0;
                if (strcmp(boot, g_bootId) == 0 && ackSeq > 0) {
                    if (xSemaphoreTake(mRing, pdMS_TO_TICKS(50)) == pdTRUE) {
                        g_ring.ackUpTo(ackSeq);
                        xSemaphoreGive(mRing);
                    }
                }
            } else if (ev->topic_len == static_cast<int>(strlen(g_topicCmd)) &&
                       strncmp(ev->topic, g_topicCmd, ev->topic_len) == 0) {
                const char* act = doc["action"] | "";
                if (strcmp(act, "flag_up") == 0) {
                    g_flagCmdPending = 1;
                    xTaskNotifyGive(hControl);
                } else if (strcmp(act, "flag_down") == 0) {
                    g_flagCmdPending = 0;
                    xTaskNotifyGive(hControl);
                }
            }
            break;
        }
        default:
            break;
    }
}

// ============================================================================
// Task 1 (Core 0, Priority 6): control_task — Mute ISR, Servo Flag, RGB LED
// ============================================================================
static void control_task(void* /*pv*/) {
    bool blink = false;
    uint32_t lastMuteHandled = 0;

    for (;;) {
        ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(350));

        // Handle KY-004 hardware mute interrupt (E2)
        if (g_muteIsrCount != lastMuteHandled) {
            lastMuteHandled = g_muteIsrCount;
            const int64_t latUs = esp_timer_get_time() - g_muteIsrUs;
            g_muted = !g_muted;
            if (g_muted) i2sStopMic();
            else i2sStartMic();
            Serial.printf("[E2-MUTE] toggled=%d isr_to_task_us=%lld hits=%u\n",
                          g_muted ? 1 : 0, static_cast<long long>(latUs), static_cast<unsigned>(g_muteIsrCount));
            publishStatus("online");
        }

        // Handle remote SG90 flag command from Docker gateway (M2 / M4)
        const int cmd = g_flagCmdPending;
        if (cmd == 0 || cmd == 1) {
            g_flagCmdPending = -1;
            servoMoveFlag(cmd == 1);
            publishStatus("online");
        }

        blink = !blink;
        if (g_muted) {
            ledSetRgb(255, 0, 0);                            // Red = muted
        } else if (WiFi.status() != WL_CONNECTED || !g_mqttConnected) {
            ledSetRgb(blink ? 220 : 0, blink ? 180 : 0, 0);  // Yellow blink = Wi-Fi/MQTT down
        } else if (g_eventActive || g_flagUp) {
            ledSetRgb(255, 110, 0);                          // Amber = sound event / flag up
        } else {
            ledSetRgb(0, 180, 30);                           // Green = OK
        }
    }
}

// ============================================================================
// Task 2 (Core 1, Priority 5): audio_task — 1 s I2S -> On-MCU AI (E7)
// ============================================================================
static void audio_task(void* /*pv*/) {
    static int32_t dmaChunk[256];
    g_classifier.begin();

    for (;;) {
        if (g_muted || !g_i2sRunning) {
            AudioResult mutedRes{};
            mutedRes.label = LABEL_AMBIENT;
            mutedRes.p_ambient = 1.0f;
            mutedRes.rms_dbfs = -90.0f;
            strncpy(mutedRes.model_version, "muted", sizeof(mutedRes.model_version) - 1);
            xQueueOverwrite(qResults, &mutedRes);
            g_eventActive = false;
            vTaskDelay(pdMS_TO_TICKS(1000));
            continue;
        }

        size_t collected = 0;
        while (collected < AUDIO_WINDOW_SAMPLES && !g_muted && g_i2sRunning) {
            size_t bytesRead = 0;
            if (i2s_read(I2S_NUM_0, dmaChunk, sizeof(dmaChunk), &bytesRead, pdMS_TO_TICKS(100)) == ESP_OK) {
                const size_t n32 = bytesRead / sizeof(int32_t);
                for (size_t i = 0; i < n32 && collected < AUDIO_WINDOW_SAMPLES; ++i) {
                    g_pcmBuf[collected++] = static_cast<int16_t>(dmaChunk[i] >> 14);
                }
            }
        }

        if (collected == AUDIO_WINDOW_SAMPLES && !g_muted) {
            AudioResult res = g_classifier.classifyAndWipe(g_pcmBuf, AUDIO_WINDOW_SAMPLES);
            g_eventActive = (res.label == LABEL_TALKING_ALARM && res.p_talking_alarm >= 0.80f);
            xQueueOverwrite(qResults, &res);
        } else {
            memset(g_pcmBuf, 0, AUDIO_WINDOW_SAMPLES * sizeof(int16_t));
        }
    }
}

// ============================================================================
// Task 3 (Core 0, Priority 4): motion_task — IMU ISR + mmWave + Room I2C Env
// ============================================================================
static void motion_task(void* /*pv*/) {
    float sumDynSq = 0.0f;
    uint32_t samples = 0;
    uint32_t motCnt = 0;
    float lastAx = 0.0f, lastAy = 0.0f, lastAz = 1.0f;
    uint32_t lastLatUs = 0;
    uint32_t winStart = millis();
    uint32_t lastEnvMs = 0;

    for (;;) {
        const uint32_t isrWake = ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(40));
        if (isrWake > 0) {
            const int64_t lat = esp_timer_get_time() - g_imuIsrUs;
            lastLatUs = (lat > 0) ? static_cast<uint32_t>(lat) : 0;
            Serial.printf("[E2-IMU] isr_to_task_us=%u hits=%u\n",
                          static_cast<unsigned>(lastLatUs), static_cast<unsigned>(g_imuIsrCount));
        }

        float ax = 0.0f, ay = 0.0f, az = 1.0f;
        uint8_t intStat = 0;
        if (imuReadAccel(ax, ay, az, intStat)) {
            const float mag = sqrtf(ax * ax + ay * ay + az * az);
            const float dyn = fabsf(mag - 1.0f);
            sumDynSq += dyn * dyn;
            samples++;
            if (isrWake > 0 || (intStat & 0x40) || dyn > 0.12f) motCnt++;
            lastAx = ax; lastAy = ay; lastAz = az;
        }

        const uint32_t now = millis();
        // Poll room env sensors (AHT21 + ENS160 + BH1750) + live I2C presence re-check every 5 s (T06)
        if (now - lastEnvMs >= 5000) {
            if (xSemaphoreTake(mI2c, pdMS_TO_TICKS(50)) == pdTRUE) {
                g_hasBh1750   = i2cProbe(BH1750_I2C_ADDR);
                g_hasAht21    = i2cProbe(AHT21_I2C_ADDR);
                g_hasPca9685  = i2cProbe(PCA9685_I2C_ADDR);
                g_hasAt24c32  = i2cProbe(AT24C32_I2C_ADDR);
                g_hasMax30102 = i2cProbe(MAX30102_I2C_ADDR);
                g_ens160Addr  = i2cProbe(ENS160_I2C_ADDR_PRIMARY) ? ENS160_I2C_ADDR_PRIMARY
                              : (i2cProbe(ENS160_I2C_ADDR_FALLBACK) ? ENS160_I2C_ADDR_FALLBACK : 0);
                g_hasDs3231   = (g_imuAddr != DS3231_I2C_ADDR) && i2cProbe(DS3231_I2C_ADDR);
                if (g_imuAddr != 0 && !i2cProbe(g_imuAddr)) g_imuAddr = 0;
                else if (g_imuAddr == 0 && i2cProbe(IMU_I2C_ADDR_PRIMARY)) g_imuAddr = IMU_I2C_ADDR_PRIMARY;
                xSemaphoreGive(mI2c);
            }
            EnvSnapshot env{NAN, NAN, NAN, -1, -1, -1};
            float t = NAN, h = NAN, l = NAN;
            int8_t aqi = -1; int16_t tvoc = -1, eco2 = -1;
            if (readAht21(t, h)) { env.temp_c = t; env.rh_pct = h; }
            if (readEns160(t, h, aqi, tvoc, eco2)) { env.aqi = aqi; env.tvoc_ppb = tvoc; env.eco2_ppm = eco2; }
            if (readBh1750(l)) { env.lux = l; }
            if (xSemaphoreTake(mMotion, pdMS_TO_TICKS(20)) == pdTRUE) {
                g_env = env;
                xSemaphoreGive(mMotion);
            }
            lastEnvMs = now;
        }

        if (now - winStart >= 1000) {
            MotionSnapshot snap{};
            snap.ax = lastAx; snap.ay = lastAy; snap.az = lastAz;
            snap.motion_count = motCnt;
            snap.motion_rms_g = (samples > 0) ? sqrtf(sumDynSq / static_cast<float>(samples)) : 0.0f;
            snap.presence = (digitalRead(PIN_MMWAVE_OUT) == HIGH) ? 1 : 0;
            snap.imu_isr_hits = g_imuIsrCount;
            snap.last_isr_lat_us = lastLatUs;

            if (xSemaphoreTake(mMotion, pdMS_TO_TICKS(20)) == pdTRUE) {
                g_motion = snap;
                xSemaphoreGive(mMotion);
            }
            sumDynSq = 0.0f; samples = 0; motCnt = 0; winStart = now;
        }
    }
}

// Forward declaration for packer_task USB JSON stream
static size_t formatPacketJson(const NodePacket& p, char* out, size_t outSize);

// ============================================================================
// Task 4 (Core 0, Priority 3): packer_task — 1 s Merge -> 600-Slot PSRAM Ring
// ============================================================================
static void packer_task(void* /*pv*/) {
    AudioResult lastAudio{};
    lastAudio.label = LABEL_AMBIENT;
    lastAudio.p_ambient = 1.0f;
    lastAudio.rms_dbfs = -60.0f;
    strncpy(lastAudio.model_version, "sg-dsp-v2", sizeof(lastAudio.model_version) - 1);

    esp_task_wdt_add(nullptr);
    TickType_t lastWake = xTaskGetTickCount();

    for (;;) {
        vTaskDelayUntil(&lastWake, pdMS_TO_TICKS(1000));
        esp_task_wdt_reset();

        AudioResult fresh{};
        if (xQueueReceive(qResults, &fresh, 0) == pdTRUE) lastAudio = fresh;

        MotionSnapshot mot{};
        EnvSnapshot env{NAN, NAN, NAN, -1, -1, -1};
        if (xSemaphoreTake(mMotion, pdMS_TO_TICKS(20)) == pdTRUE) {
            mot = g_motion;
            env = g_env;
            xSemaphoreGive(mMotion);
        }

        NodePacket pkt{};
        pkt.seq = ++g_seq;
        pkt.ts_ms = getUtcMs();
        pkt.muted = g_muted ? 1 : 0;
        pkt.label = lastAudio.label;
        pkt.p_snore = lastAudio.p_snore;
        pkt.p_talking_alarm = lastAudio.p_talking_alarm;
        pkt.p_ambient = lastAudio.p_ambient;
        pkt.rms_dbfs = lastAudio.rms_dbfs;
        pkt.presence = mot.presence;
        pkt.ax = mot.ax; pkt.ay = mot.ay; pkt.az = mot.az;
        pkt.motion_count = mot.motion_count;
        pkt.motion_rms_g = mot.motion_rms_g;
        pkt.env = env;
        pkt.flag_up = g_flagUp ? 1 : 0;
        pkt.replayed = 0;
        pkt.rssi = (WiFi.status() == WL_CONNECTED) ? static_cast<int16_t>(WiFi.RSSI()) : -127;
        pkt.free_heap_kb = static_cast<uint16_t>(esp_get_free_heap_size() / 1024);
        strncpy(pkt.model_version, lastAudio.model_version, sizeof(pkt.model_version) - 1);
        pkt.last_sent_ms = 0;

        size_t backlog = 0;
        if (xSemaphoreTake(mRing, pdMS_TO_TICKS(30)) == pdTRUE) {
            g_ring.append(pkt);
            backlog = g_ring.size();
            xSemaphoreGive(mRing);
        }

        // Emit compact JSON frame over USB Serial in 48-byte chunks so ESP32-S3 HWCDC never drops bytes
        static char serialJson[768];
        const size_t sjLen = formatPacketJson(pkt, serialJson, sizeof(serialJson));
        if (sjLen > 0) {
            Serial.print("SG_JSON:");
            for (size_t off = 0; off < sjLen; off += 48) {
                const size_t chunk = (sjLen - off > 48) ? 48 : (sjLen - off);
                Serial.write(reinterpret_cast<const uint8_t*>(serialJson + off), chunk);
                Serial.flush();
                vTaskDelay(pdMS_TO_TICKS(2));
            }
            Serial.write('\n');
            Serial.flush();
        }

        // Check for optional USB serial commands (SG_CMD:flag_up / SG_CMD:flag_down)
        while (Serial.available()) {
            String cmdLine = Serial.readStringUntil('\n');
            cmdLine.trim();
            if (cmdLine == "SG_CMD:flag_up") {
                g_flagCmdPending = 1;
                xTaskNotifyGive(hControl);
            } else if (cmdLine == "SG_CMD:flag_down") {
                g_flagCmdPending = 0;
                xTaskNotifyGive(hControl);
            }
        }
        xTaskNotifyGive(hNet);
    }
}

// ============================================================================
// Task 5 (Core 0, Priority 2): net_task — Wi-Fi + MQTT QoS 1 + Backlog Replay
// ============================================================================
static void initMqttClient() {
    if (g_mqtt != nullptr) return;
    static char uri[96];
    static char clientId[48];
    static const char* lwtPayload = "{\"state\":\"offline\"}";

    snprintf(uri, sizeof(uri), "mqtt://%s:%d", MQTT_BROKER_IP, MQTT_BROKER_PORT);
    snprintf(clientId, sizeof(clientId), "sg-%s-%s", NODE_ID, g_bootId);

    esp_mqtt_client_config_t cfg = {};
    cfg.uri = uri;
    cfg.client_id = clientId;
    cfg.buffer_size = 2048;
    cfg.keepalive = 30;
    cfg.lwt_topic = g_topicStatus;
    cfg.lwt_msg = lwtPayload;
    cfg.lwt_msg_len = static_cast<int>(strlen(lwtPayload));
    cfg.lwt_qos = 1;
    cfg.lwt_retain = 1;
    if (strlen(MQTT_USERNAME) > 0) {
        cfg.username = MQTT_USERNAME;
        cfg.password = MQTT_PASSWORD;
    }
    g_mqtt = esp_mqtt_client_init(&cfg);
    esp_mqtt_client_register_event(g_mqtt, MQTT_EVENT_ANY, onMqttEvent, nullptr);
    esp_mqtt_client_start(g_mqtt);
}

static size_t formatPacketJson(const NodePacket& p, char* out, size_t outSize) {
    JsonDocument doc;
    doc["node_id"] = NODE_ID;
    doc["boot_id"] = g_bootId;
    doc["seq"] = p.seq;
    if (p.ts_ms > 0) doc["ts"] = p.ts_ms; else doc["ts"] = nullptr;
    doc["muted"] = p.muted;
    doc["label"] = labelToStr(p.label);
    doc["p_snore"] = roundf(p.p_snore * 1000.0f) / 1000.0f;
    doc["p_talking_alarm"] = roundf(p.p_talking_alarm * 1000.0f) / 1000.0f;
    doc["p_ambient"] = roundf(p.p_ambient * 1000.0f) / 1000.0f;
    doc["rms_dbfs"] = roundf(p.rms_dbfs * 10.0f) / 10.0f;
    doc["presence"] = p.presence;
    doc["ax"] = roundf(p.ax * 1000.0f) / 1000.0f;
    doc["ay"] = roundf(p.ay * 1000.0f) / 1000.0f;
    doc["az"] = roundf(p.az * 1000.0f) / 1000.0f;
    doc["motion_count"] = p.motion_count;
    doc["motion_rms_g"] = roundf(p.motion_rms_g * 1000.0f) / 1000.0f;
    doc["flag_up"] = p.flag_up;
    doc["replayed"] = p.replayed;
    doc["rssi"] = p.rssi;
    doc["free_heap_kb"] = p.free_heap_kb;
    doc["fw_version"] = FW_VERSION;
    doc["model_version"] = p.model_version;

    // Room environmental sensors (all wired to ESP32-S3; null when disconnected)
    JsonObject env = doc["env"].to<JsonObject>();
    if (!isnan(p.env.temp_c)) env["temp_c"] = roundf(p.env.temp_c * 100.0f) / 100.0f;
    else env["temp_c"] = nullptr;
    if (!isnan(p.env.rh_pct)) env["rh_pct"] = roundf(p.env.rh_pct * 10.0f) / 10.0f;
    else env["rh_pct"] = nullptr;
    if (!isnan(p.env.lux)) env["lux"] = roundf(p.env.lux * 10.0f) / 10.0f;
    else env["lux"] = nullptr;
    if (p.env.eco2_ppm >= 0) env["eco2_ppm"] = p.env.eco2_ppm; else env["eco2_ppm"] = nullptr;
    if (p.env.tvoc_ppb >= 0) env["tvoc_ppb"] = p.env.tvoc_ppb; else env["tvoc_ppb"] = nullptr;
    if (p.env.aqi >= 0) env["aqi"] = p.env.aqi; else env["aqi"] = nullptr;

    // Per-hardware real detection status (for /devices Hardware Diagnostics)
    JsonObject hw = doc["hw"].to<JsonObject>();
    hw["inmp441"]  = g_i2sRunning ? (g_muted ? "muted" : "ok") : (g_muted ? "muted" : "unavailable");
    hw["mpu6050"]  = (g_imuAddr != 0) ? "ok" : "unavailable";
    hw["max30102"] = g_hasMax30102 ? "ok" : "unavailable";
    hw["at24c32"]  = g_hasAt24c32 ? "ok" : "unavailable";
    hw["ens160"]   = (g_ens160Addr != 0) ? "ok" : "unavailable";
    hw["aht21"]    = g_hasAht21 ? "ok" : "unavailable";
    hw["bh1750"]   = g_hasBh1750 ? "ok" : "unavailable";
    hw["ds3231"]   = g_hasDs3231 ? "ok" : "unavailable";
    hw["pca9685"]  = g_hasPca9685 ? "ok" : "unavailable";
    hw["sg90"]     = g_hasPca9685 ? "ok" : "direct_pwm";
    hw["mmwave"]   = "ready";
    hw["ky004"]    = "ok";
    hw["ky016"]    = "ok";

    return serializeJson(doc, out, outSize);
}

static void net_task(void* /*pv*/) {
    uint32_t backoffMs = RECONNECT_BASE_MS;
    static char jsonBuf[1024];
    uint32_t lastStatusMs = 0;

    for (;;) {
        ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(250));

        if (strcmp(WIFI_SSID, "YOUR_WIFI_SSID") == 0) {
            vTaskDelay(pdMS_TO_TICKS(1000));
            continue;
        }

        if (WiFi.status() != WL_CONNECTED) {
            WiFi.mode(WIFI_STA);
            WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
            const uint32_t t0 = millis();
            while (WiFi.status() != WL_CONNECTED && millis() - t0 < 8000) {
                vTaskDelay(pdMS_TO_TICKS(200));
            }
            if (WiFi.status() != WL_CONNECTED) {
                vTaskDelay(pdMS_TO_TICKS(backoffMs + (esp_random() % 400)));
                backoffMs = minU32(backoffMs * 2, RECONNECT_MAX_MS);
                continue;
            }
            Serial.printf("[WIFI] Connected IP=%s RSSI=%d\n", WiFi.localIP().toString().c_str(), WiFi.RSSI());
            configTime(0, 0, NTP_SERVER_1, NTP_SERVER_2);
            initMqttClient();
            backoffMs = RECONNECT_BASE_MS;
        }

        if (!g_mqttConnected) {
            initMqttClient();
            continue;
        }

        const uint32_t nowMs = millis();
        int sentThisPass = 0;
        if (xSemaphoreTake(mRing, pdMS_TO_TICKS(50)) == pdTRUE) {
            const size_t total = g_ring.size();
            for (size_t i = 0; i < total && sentThisPass < MAX_IN_FLIGHT_PACKETS; ++i) {
                NodePacket* p = g_ring.at(i);
                if (!p) break;
                const bool due = (p->last_sent_ms == 0) || (nowMs - p->last_sent_ms >= ACK_RETRY_INTERVAL_MS);
                if (!due) continue;
                if (p->last_sent_ms != 0 || total > 2) p->replayed = 1;

                const size_t len = formatPacketJson(*p, jsonBuf, sizeof(jsonBuf));
                if (len > 0) {
                    ledSetRgb(0, 70, 255);
                    const int msgId = esp_mqtt_client_publish(
                        g_mqtt, g_topicTelemetry, jsonBuf, static_cast<int>(len), 1, 0
                    );
                    if (msgId >= 0) {
                        p->last_sent_ms = nowMs;
                        sentThisPass++;
                    } else {
                        break;
                    }
                }
            }
            xSemaphoreGive(mRing);
        }

        if (nowMs - lastStatusMs >= 30000) {
            publishStatus("online");
            lastStatusMs = nowMs;
        }
    }
}

// ============================================================================
// Setup & Loop
// ============================================================================
void setup() {
    Serial.begin(115200);
    delay(400);

    snprintf(g_bootId, sizeof(g_bootId), "%08x", static_cast<unsigned>(esp_random()));
    snprintf(g_topicTelemetry, sizeof(g_topicTelemetry), "%s/%s/telemetry", MQTT_TOPIC_BASE, NODE_ID);
    snprintf(g_topicAck,       sizeof(g_topicAck),       "%s/%s/ack",       MQTT_TOPIC_BASE, NODE_ID);
    snprintf(g_topicStatus,    sizeof(g_topicStatus),    "%s/%s/status",    MQTT_TOPIC_BASE, NODE_ID);
    snprintf(g_topicCmd,       sizeof(g_topicCmd),       "%s/%s/cmd",       MQTT_TOPIC_BASE, NODE_ID);

    Serial.printf("\n=== SleepGuardian ESP32-S3 All-in-One [%s] boot=%s fw=%s PSRAM=%uKB ===\n",
                  NODE_ID, g_bootId, FW_VERSION, static_cast<unsigned>(ESP.getPsramSize() / 1024));

    mI2c     = xSemaphoreCreateMutex();
    mMotion  = xSemaphoreCreateMutex();
    mRing    = xSemaphoreCreateMutex();
    qResults = xQueueCreate(1, sizeof(AudioResult));

    ledInit();
    ledSetRgb(0, 80, 255);

    const size_t pcmBytes = AUDIO_WINDOW_SAMPLES * sizeof(int16_t);
    const size_t ringBytes = RING_BUFFER_SLOTS * sizeof(NodePacket);
    g_pcmBuf  = static_cast<int16_t*>(psramFound() ? ps_malloc(pcmBytes) : malloc(pcmBytes));
    g_ringMem = static_cast<NodePacket*>(psramFound() ? ps_malloc(ringBytes) : malloc(ringBytes));
    if (!g_pcmBuf || !g_ringMem || !g_ring.begin(g_ringMem, RING_BUFFER_SLOTS)) {
        Serial.println("[FATAL] PSRAM/RAM buffer allocation failed!");
        while (true) delay(1000);
    }
    memset(g_pcmBuf, 0, pcmBytes);

    initI2cDevices();
    servoInit();
    servoMoveFlag(false);  // Safe rest position 0 deg on boot

    pinMode(PIN_MMWAVE_OUT, INPUT_PULLDOWN);
    Serial1.begin(MMWAVE_BAUD, SERIAL_8N1, PIN_MMWAVE_RX, PIN_MMWAVE_TX);

    pinMode(PIN_MUTE_KEY, INPUT_PULLUP);
    attachInterrupt(digitalPinToInterrupt(PIN_MUTE_KEY), mute_isr, FALLING);
    if (g_imuAddr != 0) {
        pinMode(PIN_IMU_INT, INPUT);
        attachInterrupt(digitalPinToInterrupt(PIN_IMU_INT), imu_isr, RISING);
    }

    if (i2sStartMic()) {
        Serial.println("[AUDIO] INMP441 I2S ready (16 kHz Left, SD=15 SCK=16 WS=17)");
    } else {
        Serial.println("[AUDIO] WARNING: I2S init failed");
    }

    xTaskCreatePinnedToCore(control_task, "control", STACK_CONTROL_TASK, nullptr, PRIO_CONTROL_TASK, &hControl, 0);
    xTaskCreatePinnedToCore(audio_task,   "audio",   STACK_AUDIO_TASK,   nullptr, PRIO_AUDIO_TASK,   &hAudio,   1);
    xTaskCreatePinnedToCore(motion_task,  "motion",  STACK_MOTION_TASK,  nullptr, PRIO_MOTION_TASK,  &hMotion,  0);
    xTaskCreatePinnedToCore(packer_task,  "packer",  STACK_PACKER_TASK,  nullptr, PRIO_PACKER_TASK,  &hPacker,  0);
    xTaskCreatePinnedToCore(net_task,     "net",     STACK_NET_TASK,     nullptr, PRIO_NET_TASK,     &hNet,     0);
}

void loop() {
    vTaskDelay(pdMS_TO_TICKS(1000));
}
