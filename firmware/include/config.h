#pragma once

// ============================================================================
// SleepGuardian G31 — ESP32-S3 #1 Bedside Sensor Node Configuration
// Matches actual wired Sensor Node hardware:
//
// I2C Bus (GPIO2 SDA / GPIO1 SCL — Wire.begin(2, 1), 100 kHz):
//   0x56 : AT24C32 EEPROM on ZS-042 RTC module (A0 bridged)
//   0x57 : MAX30102 pulse/oximeter (fixed 0x57)
//   0x68 : DS3231 RTC (fixed 0x68)
//   0x69 : MPU-6050 IMU (AD0 -> 3.3V)
//
// I2S Bus (INMP441 Digital Mic — L/R -> GND = Left Channel):
//   SCK (BCLK) = GPIO6, WS (LRCLK) = GPIO4, SD = GPIO5
//
// UART1 — HLK-LD2410C 24 GHz mmWave Radar (256000 8N1, VCC -> 5V):
//   ESP RX (<- Radar TX) = GPIO18, ESP TX (-> Radar RX) = GPIO21, OUT = GPIO10
//
// Controls & Status:
//   KY-004 Mute Key = GPIO15 (INPUT_PULLUP, FALLING ISR, 50 ms debounce)
//   KY-016 RGB LED  = GPIO11 (R), GPIO12 (G), GPIO13 (B) (LEDC 5 kHz)
// ============================================================================

#define FW_VERSION                  "3.0.1-esp32-node"

// --- INMP441 I2S Digital Microphone (L/R -> GND = Left Channel) ---
#define PIN_I2S_BCLK                6       // SCK
#define PIN_I2S_WS                  4       // WS
#define PIN_I2S_SD                  5       // SD
#define AUDIO_SAMPLE_RATE_HZ        16000
#define AUDIO_WINDOW_SAMPLES        16000   // 1.0 s window @ 16 kHz

// --- Shared I2C Bus (Wire.begin(2, 1)) ---
#define PIN_I2C_SDA                 2
#define PIN_I2C_SCL                 1
#define I2C_CLOCK_HZ                100000
#define AT24C32_I2C_ADDR            0x56
#define MAX30102_I2C_ADDR           0x57
#define DS3231_I2C_ADDR             0x68
#define IMU_I2C_ADDR_PRIMARY        0x69    // MPU-6050 (AD0 -> 3.3V)
#define IMU_I2C_ADDR_FALLBACK       0x68

// --- E2 Hardware Interrupts ---
// NOTE: GPIO4 is used by INMP441 WS, so IMU INT is disabled (-1) by default.
// Wire MPU-6050 INT to a free pin (e.g. GPIO7) and set PIN_IMU_INT 7 to enable.
#define PIN_IMU_INT                 -1
#define PIN_MUTE_KEY                15      // KY-004 active LOW, falling edge -> control_task
#define MUTE_DEBOUNCE_MS            50

// --- HLK-LD2410C 24 GHz mmWave Presence Radar (Serial1, 256000 8N1) ---
#define PIN_MMWAVE_OUT              10      // Digital HIGH = presence detected
#define PIN_MMWAVE_RX               18      // ESP RX <- LD2410C TX
#define PIN_MMWAVE_TX               21      // ESP TX -> LD2410C RX
#define MMWAVE_BAUD                 256000

// --- KY-016 RGB Status LED (LEDC PWM 5 kHz, ch 0-2) ---
#define PIN_LED_R                   11
#define PIN_LED_G                   12
#define PIN_LED_B                   13
#define LED_PWM_FREQ_HZ             5000
#define LED_PWM_RES_BITS            8
#define LED_COMMON_ANODE            0       // Set 1 if common-anode (common -> 3.3V)

// --- FreeRTOS Tasks (E1: 5 tasks) ---
#define PRIO_CONTROL_TASK           6       // Core 0: mute ISR, RGB LED, status
#define PRIO_AUDIO_TASK             5       // Core 1: I2S 1 s + on-device AI (E7)
#define PRIO_MOTION_TASK            4       // Core 0: IMU polling/ISR + mmWave + I2C health
#define PRIO_PACKER_TASK            3       // Core 0: 1 s merge + 600-slot PSRAM ring
#define PRIO_NET_TASK               2       // Core 0: Wi-Fi SoftAP + MQTT QoS 1 + ACK

#define STACK_CONTROL_TASK          4096
#define STACK_AUDIO_TASK            8192
#define STACK_MOTION_TASK           4096
#define STACK_PACKER_TASK           4096
#define STACK_NET_TASK              8192

// --- Reliable Delivery (E4: 600-slot PSRAM ring buffer = 10 min @ 1 pkt/s) ---
#define RING_BUFFER_SLOTS           600
#define MAX_IN_FLIGHT_PACKETS       20
#define ACK_RETRY_INTERVAL_MS       2000
#define RECONNECT_BASE_MS           1000
#define RECONNECT_MAX_MS            30000

// --- MQTT Contract ---
#define MQTT_TOPIC_BASE             "sg/v1/node"
#define NTP_SERVER_1                "pool.ntp.org"
#define NTP_SERVER_2                "time.google.com"
#define MIN_VALID_EPOCH_SEC         1700000000UL
