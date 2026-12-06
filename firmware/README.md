# SleepGuardian G31 — Dual ESP32-S3 Firmware (PlatformIO)

เฟิร์มแวร์ภาษา C++ (Arduino + FreeRTOS) สำหรับบอร์ด **ESP32-S3 DevKitC-1 N16R8** (16 MB Flash, 8 MB Octal PSRAM) ทั้ง 2 ตัว ทำงานแบบ **Zero-Docker** ไม่ต้องพึ่ง Raspberry Pi

---

## โครงสร้างไฟล์หลัก
```text
firmware/
├── platformio.ini             # 2 environments: [env:node] และ [env:gateway]
├── include/
│   ├── config.h               # Pin map & FreeRTOS config ของ Board 1 (Sensor Node)
│   ├── gateway_config.h       # Pin map, LEDC SG90 GPIO 2 & policy ของ Board 2 (Gateway)
│   ├── secrets.h.example      # ต้นแบบไฟล์รหัสผ่าน (ก๊อปเป็น secrets.h ซึ่งถูก gitignore)
│   ├── tls_roots.h            # Root CA certificates (DigiCert G2 + GlobalSign) สำหรับ E5
│   ├── model_weights.h        # น้ำหนักโมเดล MLP 2 ชั้น sg-mlp24-esc50-v1 (579 float32)
│   ├── audio_classifier.h     # Header ตัวสกัด 20-D DSP + Goertzel + MLP inference (E7)
│   ├── psram_ring.h           # Ring buffer 600 ช่องใน PSRAM สำหรับ E4 Store-and-Forward
│   ├── gateway_web.h          # Embedded Web Dashboard SPA (:80)
│   ├── gateway_3d.h           # Gzipped Interactive Three.js 3D Dorm Room Twin (/3d, 26.9 KB)
│   └── types.h                # Shared structs
└── src/
    ├── main.cpp               # Firmware Board 1: Sensor Node (fw 3.0.1-esp32-node)
    ├── audio_classifier.cpp   # On-MCU DSP + MLP classifier + memset() RAM wipe
    └── gateway_main.cpp       # Firmware Board 2: Standalone Gateway (fw 3.0.0-esp32-gateway)
```

---

## ตารางการเชื่อมต่อขาจริง (Verified Pin Maps)

### Board 1 — Sensor Node (`[env:node]`)
| โมดูล | อินเทอร์เฟซ / GPIO | หมายเหตุ |
| :--- | :--- | :--- |
| **INMP441** (Digital Mic) | I²S: `SCK=6`, `WS=4`, `SD=5` (`L/R→GND`) | 16 kHz mono PCM → On-MCU AI (Core 1) → `memset()` ทันที |
| **MPU-6050** (6-Axis IMU) | I²C `0x69` (`AD0→3.3V`), `SDA=2, SCL=1` | ตรวจจับแรงสั่นสะเทือนเตียง (Register-level driver, E8) |
| **MAX30102** (Optical PPG) | I²C `0x57` (`PartID=0x15`), `SDA=2, SCL=1` | ตรวจจับออปติคัล/การอยู่ใกล้เตียง (E8) |
| **DS3231 + AT24C32** | I²C `0x68` / `0x56`, `SDA=2, SCL=1` | นาฬิกาเวลาจริง ซิงก์ผ่าน Gateway ACK (E8) |
| **HLK-LD2410C** *(Optional 5V)* | UART1: `RX=18, TX=21`, `OUT=10` | เรดาร์ 24 GHz ตรวจจับการมีคนนอน |
| **KY-004** (Mute Button) | `GPIO 15` (`INPUT_PULLUP`, `FALLING` ISR) | ฮาร์ดแวร์อินเทอร์รัปต์ปิดไมค์ `<1 ms` (E2, M7) |
| **KY-016** (RGB Status LED) | `R=11, G=12, B=13` (LEDC 5 kHz) | เขียว=ปกติ, แดง=MUTED, ส้ม=กำลังส่ง/เตือน |

### Board 2 — Standalone Gateway (`[env:gateway]`)
| โมดูล | อินเทอร์เฟซ / GPIO | หมายเหตุ |
| :--- | :--- | :--- |
| **AHT21** (Temp & RH) | I²C `0x38`, `SDA=8, SCL=9` | วัดอุณหภูมิ (°C) และความชื้นสัมพัทธ์ (%) (E8) |
| **ENS160** (Air Quality) | I²C `0x53`, `SDA=8, SCL=9` | วัด eCO₂ (ppm), TVOC (ppb), AQI พร้อมชดเชย T/RH (E8) |
| **SG90 Micro Servo** (M2) | **`GPIO 2`** (LEDC Ch 6, Timer 3, 50 Hz, 14-bit) | ยกธง `0° ↔ 70°` ตัด PWM อัตโนมัติหลัง 600 ms · **เลี้ยงไฟ 5 V แยกจาก 9 V DC** |
| **Active Buzzer** | `GPIO 1` (LEDC Ch 4, 2.4 kHz) | เสียงเตือนหน้าเครื่องเมื่อเกิดเหตุ |
| **Status RGB LED** | `R=4, G=5, B=6` (LEDC 5 kHz) | ไฟสถานะหน้ากล่อง Gateway |

---

## ความลึกด้านระบบฝังตัวที่พัฒนาในเฟิร์มแวร์ (Embedded Depth — 10/10)
- **E1 (FreeRTOS):** Board 1 แยก 5 tasks บน 2 Core (`audio` บน Core 1 P5; `control` P6, `motion` P4, `packer` P3, `net` P2 บน Core 0) สื่อสารด้วย Queues & Mutexes; Board 2 แยก `gw_env` และ `gw_uplink` ควบคู่กับ `PicoMQTT::Server` และ `WebServer`
- **E2 (Interrupt-Driven I/O):** `IRAM_ATTR muteIsr` บน `GPIO 15` เรียกเฉพาะ `vTaskNotifyGiveFromISR()` ไม่มี blocking I/O ใน ISR
- **E4 (Reliable Comms):** PSRAM Ring 600 ช่อง (10 นาที) + Commit-before-ACK (`p50 3.45 ms`) + 64-bit sliding bitmap ตัดซ้ำ/กู้คืน Out-of-Order + LittleFS `/events.json` + Cloud Outbox 48 ช่อง
- **E5 (Security):** CA-verified TLS 1.2+ (`tls_roots.h` — ไม่ใช้ `setInsecure()`) + `kAllowedNodes` allowlist + ปฏิเสธแพ็กเก็ตที่มี `waveform`/`pcm`/`raw_audio`
- **E7 (On-MCU AI):** `sg-mlp24-esc50-v1` (20-D DSP + 14 log-Goertzel bands → `20→24→3`, 579 params) รันตรงบน ESP32-S3 Core 1
- **E8 (Low-Level I²C Drivers):** ไดรเวอร์ระดับรีจิสเตอร์เอง + pre-`Wire.begin()` Stuck-LOW check & 9-clock bus recovery

---

## วิธี Build & Flash
```bash
# 1. สร้างไฟล์ secrets.h (ห้าม commit!)
cp include/secrets.h.example include/secrets.h
# แก้ไข STA_WIFI_SSID / STA_WIFI_PASSWORD / ThingSpeak / Discord ใน include/secrets.h

# 2. เช็กพอร์ต USB
pio device list

# 3. แฟลช Board 1 (Sensor Node)
pio run -e node -t upload --upload-port <PORT_NODE>

# 4. แฟลช Board 2 (Standalone Gateway)
pio run -e gateway -t upload --upload-port <PORT_GW>

# 5. ดู Serial Monitor (115200 baud)
pio device monitor -p <PORT_GW> -b 115200
```
