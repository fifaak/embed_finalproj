#pragma once

#include <stdint.h>
#include <stdbool.h>
#include <math.h>

enum SoundLabelId : uint8_t {
    LABEL_AMBIENT = 0,
    LABEL_SNORE = 1,
    LABEL_TALKING_ALARM = 2
};

inline const char* labelToStr(SoundLabelId id) {
    switch (id) {
        case LABEL_SNORE:         return "snore";
        case LABEL_TALKING_ALARM: return "talking_alarm";
        default:                  return "ambient";
    }
}

struct AudioResult {
    SoundLabelId label;
    float p_snore;
    float p_talking_alarm;
    float p_ambient;
    float rms_dbfs;
    uint32_t inference_ms;
    char model_version[24];
};

struct EnvSnapshot {
    float temp_c;      // NAN when sensor not connected
    float rh_pct;      // NAN when sensor not connected
    float lux;         // NAN when sensor not connected
    int16_t eco2_ppm;  // -1 when sensor not connected
    int16_t tvoc_ppb;  // -1 when sensor not connected
    int8_t aqi;        // -1 when sensor not connected (1..5)
};

struct MotionSnapshot {
    float ax;
    float ay;
    float az;
    uint32_t motion_count;
    float motion_rms_g;
    uint8_t presence;          // mmWave OUT (0 or 1)
    uint32_t imu_isr_hits;
    uint32_t last_isr_lat_us;  // E2 measured ISR -> task wake latency (microseconds)
};

struct NodePacket {
    uint32_t seq;
    int64_t ts_ms;             // UTC epoch ms (from DS3231 or SNTP)
    uint8_t muted;
    SoundLabelId label;
    float p_snore;
    float p_talking_alarm;
    float p_ambient;
    float rms_dbfs;
    uint8_t presence;
    float ax;
    float ay;
    float az;
    uint32_t motion_count;
    float motion_rms_g;
    EnvSnapshot env;           // Room sensors attached to ESP32-S3
    uint8_t flag_up;           // Current SG90 flag state (0=down, 1=up)
    uint8_t replayed;          // 1 if sent after backlog / retry
    int16_t rssi;
    uint16_t free_heap_kb;
    char model_version[24];
    uint32_t last_sent_ms;
    bool in_use;
};
