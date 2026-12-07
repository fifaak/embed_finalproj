#pragma once

// ============================================================================
// SleepGuardian G31 — ESP32-S3 #2 Standalone Gateway Configuration
// Matches 3D-PRINT/source/labels.py (GW_ROWS wiring card).
// Runs WIFI_AP_STA + Embedded MQTT Broker (:1883) + Room Env + Local SG90 Flag
// + Policy Engine + PSRAM/LittleFS Store + ThingSpeak TLS + Discord/Telegram
// + HTTP REST API (:80) — zero Docker required.
//
// I2C Bus (GPIO8 SDA / GPIO9 SCL — Wire.begin(8, 9)):
//   0x23 : BH1750 ambient light sensor (lid window, ADDR -> GND)
//   0x38 : AHT21 temperature & humidity (sensor room sled)
//   0x40 : PCA9685 16-ch PWM driver (CH0 -> SG90 alert flag; 5V from MP1584EN buck)
//   0x53 : ENS160 air quality sensor (fallback 0x52)
// ============================================================================

#define GW_FW_VERSION               "3.0.0-esp32-gateway"

// --- Shared I2C Bus (Wire.begin(8, 9)) ---
#define GW_I2C_SDA                  8
#define GW_I2C_SCL                  9
#define GW_I2C_CLOCK_HZ             100000
#define GW_BH1750_ADDR              0x23
#define GW_AHT21_ADDR               0x38
#define GW_PCA9685_ADDR             0x40
#define GW_ENS160_ADDR_PRIMARY      0x53
#define GW_ENS160_ADDR_FALLBACK     0x52

// --- M2 Physical Actuator: SG90 Flag Servo (0° rest, 70° alert) ---
// Primary/Direct: LEDC PWM on GPIO2 (50 Hz, 14-bit) + optional PCA9685 CH4 @0x40.
#define GW_PIN_SERVO_DIRECT         2
#define GW_PCA9685_SERVO_CH         4       // PCA9685 channel 4 (0-indexed -> reg 0x16)
#define GW_SERVO_LEDC_CH            6       // Dedicated Timer 3 (avoids clash with LED ch 0-2 & buzzer ch 4)
#define GW_SERVO_ANGLE_DOWN         0
#define GW_SERVO_ANGLE_UP           70
#define GW_SERVO_RELEASE_MS         600

// --- Gateway Status RGB LED (LEDC ch 0-2, 5 kHz) & Alert Buzzer (LEDC ch 4) ---
#define GW_PIN_LED_R                4
#define GW_PIN_LED_G                5
#define GW_PIN_LED_B                6
#define GW_LED_PWM_FREQ_HZ          5000
#define GW_LED_PWM_RES_BITS         8
#define GW_LED_COMMON_ANODE         0       // Set 1 if common-anode
#define GW_PIN_BUZZER               1
#define GW_BUZZER_LEDC_CH           4
#define GW_BUZZER_FREQ_HZ           2400

// --- Network & Ports ---
#define GW_MQTT_PORT                1883
#define GW_HTTP_PORT                80
#define GW_AP_CHANNEL               6
#define GW_AP_MAX_CLIENTS           6

// --- Policy Engine Thresholds (M4) ---
#define GW_SNORE_CONF_MIN           0.70f
#define GW_SNORE_COOLDOWN_S         300
#define GW_ALARM_CONF_MIN           0.80f
#define GW_ALARM_WINDOW_S           30
#define GW_ALARM_MIN_HITS           20
#define GW_ALARM_COOLDOWN_S         600
#define GW_REQUIRE_PRESENCE         0       // Set 1 to require mmWave presence=1

// --- Room Air Alert (ENS160 eCO2) ---
#define GW_ECO2_ALERT_PPM           1200    // Stuffy-room threshold (ventilate)
#define GW_ECO2_ALERT_SAMPLES       6       // Consecutive polls above threshold (6 x 5 s = 30 s)
#define GW_ECO2_COOLDOWN_S          1800    // At most one eCO2 alert per 30 min

// --- Cloud Uplink & Cadence (M5 / E5) ---
#define GW_ENV_POLL_MS              5000
#define GW_CLOUD_PERIOD_S           20      // Strict >= 15 s ThingSpeak limit
#define GW_THINGSPEAK_HOST          "mqtt3.thingspeak.com"
#define GW_THINGSPEAK_PORT          8883
#define GW_NTP_SERVER_1             "pool.ntp.org"
#define GW_NTP_SERVER_2             "time.google.com"
#define GW_MIN_VALID_EPOCH_SEC      1700000000UL

// --- PSRAM Storage Ring Capacities ---
#define GW_MAX_NODES                6
#define GW_ENV_RING_CAP             720     // 1 hr @ 5 s
#define GW_TEL_RING_CAP             1200    // 20 min @ 1 s (shared across nodes)
#define GW_EVENTS_CAP               64      // Persisted to LittleFS /events.json
#define GW_OUTBOX_CAP               48      // Store-and-forward cloud/alert queue
#define GW_LAT_SAMPLES              64      // Rolling ACK latency buffer per node

// --- FreeRTOS Tasks ---
#define GW_PRIO_ENV_TASK            3       // Core 0: I2C sensors + cloud snapshot enqueue
#define GW_PRIO_UPLINK_TASK         2       // Core 0: STA Wi-Fi + NTP + TLS outbox drain
#define GW_STACK_ENV_TASK           4096
#define GW_STACK_UPLINK_TASK        10240   // TLS needs larger stack
