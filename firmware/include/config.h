#pragma once

// ============================================================================
// SleepGuardian G31 — ESP32-S3 All-in-One Controller Configuration
// Every sensor AND the SG90 flag actuator are attached to the ESP32-S3.
// Docker server acts as Gateway (Mosquitto + Python + SQLite + Next.js).
//
// I2C Bus (GPIO2 SDA / GPIO1 SCL — Wire.begin(2, 1)) — zero address clashes:
//   0x23 : BH1750 light sensor (ADDR -> GND)
//   0x38 : AHT21 temperature & humidity (optional)
//   0x40 : PCA9685 16-ch PWM driver (optional; direct GPIO14 PWM also supported)
//   0x53 : ENS160 air quality (optional; fallback 0x52)
//   0x56 : AT24C32 EEPROM on ZS-042 RTC module (solder-bridge A0 -> 0x56)
//   0x57 : MAX30102 (HW-058) pulse/oximeter (fixed 0x57)
//   0x68 : DS3231 RTC (fixed 0x68)
//   0x69 : MPU-6050 IMU (tie AD0 -> 3.3V)
//
// I2S Bus (INMP441 Digital Mic — L/R -> GND = Left Channel):
//   SD  = GPIO15, SCK (BCLK) = GPIO16, WS = GPIO17
// ============================================================================

#define FW_VERSION                  "2.2.0-esp32-all"

// --- INMP441 I2S Digital Microphone (L/R tied to GND = Left Channel) ---
#define PIN_I2S_SD                  15
#define PIN_I2S_BCLK                16
#define PIN_I2S_WS                  17
#define AUDIO_SAMPLE_RATE_HZ        16000
#define AUDIO_WINDOW_SAMPLES        16000   // 1.0 s window @ 16 kHz

// --- Shared I2C Bus (Wire.begin(2, 1)) ---
#define PIN_I2C_SDA                 2
#define PIN_I2C_SCL                 1
#define I2C_CLOCK_HZ                100000
#define BH1750_I2C_ADDR             0x23
#define AHT21_I2C_ADDR              0x38
#define PCA9685_I2C_ADDR            0x40
#define ENS160_I2C_ADDR_PRIMARY     0x53
#define ENS160_I2C_ADDR_FALLBACK    0x52
#define AT24C32_I2C_ADDR            0x56    // ZS-042 RTC EEPROM (A0 bridged)
#define MAX30102_I2C_ADDR           0x57    // HW-058 MAX30102 (fixed)
#define DS3231_I2C_ADDR             0x68    // DS3231 RTC (fixed)
#define IMU_I2C_ADDR_PRIMARY        0x69    // MPU-6050 (AD0 -> 3.3V)
#define IMU_I2C_ADDR_FALLBACK       0x68

// --- E2 Hardware Interrupts ---
#define PIN_IMU_INT                 4       // Optional rising edge -> motion_task (polling also active)
#define PIN_MUTE_KEY                10      // KY-004 active LOW, falling edge -> control_task
#define MUTE_DEBOUNCE_MS            50

// --- Optional mmWave 24 GHz Presence Sensor (moved off GPIO15/17 to avoid I2S clash) ---
#define PIN_MMWAVE_OUT              38      // Digital HIGH = presence detected
#define PIN_MMWAVE_TX               39      // ESP TX -> mmWave RX (UART1)
#define PIN_MMWAVE_RX               40      // ESP RX -> mmWave TX (UART1)
#define MMWAVE_BAUD                 256000

// --- KY-016 RGB Status LED (LEDC PWM 5 kHz, ch 0-2) ---
#define PIN_LED_R                   11
#define PIN_LED_G                   12
#define PIN_LED_B                   13
#define LED_PWM_FREQ_HZ             5000
#define LED_PWM_RES_BITS            8
#define LED_COMMON_ANODE            0       // Set 1 if common-anode

// --- M2 Physical Actuator: SG90 Flag Servo (0° rest, 70° alert) ---
// Uses PCA9685 ch 0 if detected at 0x40, AND also drives direct LEDC PWM on GPIO14.
// Power SG90 from separate regulated 5V supply with common GND!
#define PIN_SERVO_DIRECT            14
#define SERVO_LEDC_CH               3
#define SERVO_ANGLE_DOWN            0
#define SERVO_ANGLE_UP              70

// --- FreeRTOS Tasks (E1: 5 tasks) ---
#define PRIO_CONTROL_TASK           6       // Core 0: mute ISR, LED, servo flag, status
#define PRIO_AUDIO_TASK             5       // Core 1: I2S 1 s + on-device AI (E7)
#define PRIO_MOTION_TASK            4       // Core 0: IMU polling/ISR + I2C sensors
#define PRIO_PACKER_TASK            3       // Core 0: 1 s merge + 600-slot PSRAM ring
#define PRIO_NET_TASK               2       // Core 0: Wi-Fi + MQTT QoS 1 + ACK + cmd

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
