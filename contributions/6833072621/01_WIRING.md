# 1. การเชื่อมต่อวงจรไฟฟ้า

## Pin map image

![pin map](images/wiring_pinmap.png)

## Wiring diagram

```mermaid
flowchart LR
  subgraph B1["Box 1 — Sensor Node (ESP32-S3 #1)"]
    N((ESP32-S3))
    MIC[INMP441 mic] -- "I2S BCLK 6 / WS 4 / SD 5" --> N
    RAD[LD2410C mmWave] -- "UART RX18 / TX21, OUT 10" --> N
    IMU[MPU-6050] -- "I2C SDA 2 / SCL 1" --> N
    KEY[KY-004 mute key] -- "GPIO15 ISR" --> N
    N -- "LEDC 11/12/13" --> LED1[KY-016 RGB LED]
  end
  subgraph B2["Box 2 — Gateway (ESP32-S3 #2 N16R8)"]
    G((ESP32-S3))
    ENS[ENS160 + AHT21] -- "I2C SDA 8 / SCL 9" --> G
    G -- "LEDC 50 Hz GPIO2" --> SERVO[SG90 alert flag]
    G -- "GPIO 4/5/6" --> LED2[RGB LED]
    G -- "GPIO1" --> BUZ[Buzzer]
  end
  N == "Wi-Fi SoftAP MQTT" ==> G
```

## Pin map — Sensor Node (`firmware/include/config.h`)

| อุปกรณ์ | Interface | Pin |
|---|---|---|
| INMP441 microphone | I2S, 16 kHz mono | BCLK 6, WS 4, SD 5 |
| MPU-6050 / I2C bus | I2C 100 kHz | SDA 2, SCL 1 |
| LD2410C mmWave radar | UART + digital | RX 18, TX 21, OUT 10 |
| KY-004 mute key | INPUT_PULLUP, falling ISR, 50 ms debounce | 15 |
| KY-016 RGB LED | LEDC 5 kHz | R 11, G 12, B 13 |

## Pin map — Gateway (`firmware/include/gateway_config.h`)

| อุปกรณ์ | Interface | Pin |
|---|---|---|
| ENS160 + AHT21 | I2C | SDA 8, SCL 9 |
| SG90 servo | LEDC PWM 50 Hz / 14-bit (สำรอง: PCA9685 CH4 @0x40) | 2 |
| RGB LED | GPIO | 4, 5, 6 |
| Buzzer | GPIO | 1 |

## ปัญหาที่เจอและวิธีแก้

| ปัญหา | วิธีแก้ |
|---|---|
| GPIO4 ถูกใช้เป็น I2S WS ชนกับ IMU INT | ปิด IMU INT (`PIN_IMU_INT = -1`) และระบุ pin ว่างสำรอง (GPIO7) |
| Servo ต้องทำงานได้แม้ไม่มีเน็ต | ต่อ servo ตรงกับ Gateway ให้ทำงาน offline ได้ |

## ขั้นตอนประกอบและทดสอบ

```mermaid
flowchart TD
  A[วาง pin map] --> B[ทดสอบทีละโมดูล<br/>mic / I2C scan / servo / LED / buzzer]
  B --> C[รวมวงจร Sensor Node]
  B --> D[รวมวงจร Gateway]
  C --> E[ทดสอบ MQTT ระหว่าง 2 บอร์ด]
  D --> E
  E --> F[ประกอบลงกล่อง 3D-print]
```

อ้างอิง: `docs/guides/SleepGuardian_Implementation_Guide.md`, `docs/guides/BOX_ASSEMBLY_GUIDE.md`, `3D-PRINT/`
