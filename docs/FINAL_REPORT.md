# SleepGuardian: Privacy-First Edge-AI Dormitory Sleep Environment Monitor

**Course:** 2110366 / CEDT Embedded Systems Final Project 2026 — Smart Devices  
**Institution:** Department of Computer Engineering, Faculty of Engineering, Chulalongkorn University  
**Team:** G31 (`putterlovemom2`)
- **6833211521** — นายภัทรดนัย อัคราช (Pattaradanai Akkharat)
- **6833028021** — นายจิรณินท์ พิริยะวัฒน์
- **6833072621** — นายณภัทร ศรวิชัย
- **6833249421** — นายศรวัสย์ ศรีสาคร (Sorawat Srisakorn)  
**Repository:** https://github.com/fifaak/embed_finalproj  
**Date:** December 2026  

---

## 1. Introduction and Problem Statement

University students living in dormitories and rented rooms frequently experience fragmented rest caused by environmental disturbances—elevated CO₂ from poorly ventilated air-conditioned rooms, warm or humid air, ambient light, corridor talking, roommate snoring, and unattended alarms. Although individual consumer gadgets exist, environmental telemetry and acoustic disturbance logs are scattered across incompatible ecosystems, and residents typically only realize their room environment degraded after waking up fatigued.

**Problem Statement:** Dormitory residents lack an affordable, unified, privacy-preserving embedded monitoring system that continuously measures bedroom climate, classifies acoustic disturbances locally without ever recording or uploading speech, alerts residents immediately even during campus Wi-Fi outages, and correlates room conditions with disturbance events on a single timeline.

**Target Users & Scope:** Our target users are dormitory students (starting with a single consenting student room, scaling cleanly to multiple rooms/nodes). Because bedrooms are private spaces, we enforce two strict boundaries:
1. **Non-medical scope:** SleepGuardian performs room-environment monitoring and 3-class acoustic disturbance classification (`snore`, `talking_alarm`, `ambient`); it does **not** perform clinical sleep staging or medical diagnosis.
2. **Privacy by design:** Raw 16 kHz PCM audio never leaves the Sensor Node's SRAM—after on-MCU feature extraction and inference, the buffer is immediately zeroed (`memset`), and a physical hardware mute button (`KY-004` on `GPIO 15`) stops the I²S DMA peripheral completely.

---

## 2. Related Work and Comparison with Similar Solutions

To position SleepGuardian against commercial and academic alternatives, we evaluated four representative sleep and room-monitoring products:

| System | Sensing Modalities | On-Device Audio AI | Local Physical Actuator | Works Offline (No Internet) | Raw Audio Privacy | Approx. Cost (THB) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Withings Sleep Analyzer** [1] | Pneumatic mat (HR, breathing, snore) | Cloud / companion app | None | Partial (syncs via cloud) | Proprietary | ~฿5,500 |
| **Qingping Air Monitor Lite** [2] | CO₂, PM2.5, Temp, RH | None | None (screen only) | Local display only | N/A | ~฿2,600 |
| **Eve Room (HomeKit)** [3] | VOC, Temp, RH | None | None | Local Thread/BLE | N/A | ~฿3,800 |
| **Amazon Halo Rise** [4] | mmWave radar, Temp, RH, Light | Cloud-dependent | Wake light | No (cloud required) | Cloud service | ~฿5,000 |
| **SleepGuardian G31 (Ours)** | **Audio AI, IMU, PPG, RTC, mmWave, eCO₂/TVOC/AQI, Temp, RH (+Light)** | **Yes (ESP32-S3 MLP, 579 params)** | **Yes (SG90 Flag + Buzzer + RGB)** | **Full (SoftAP + PSRAM/LittleFS + LAN UI)** | **Strict (RAM wiped, hardware mute)** | **~฿2,400** |

Commercial air-quality monitors lack acoustic disturbance awareness and physical closed-loop actuation, while commercial sleep trackers omit bedroom CO₂/TVOC sensing, require cloud subscriptions, or rely on wearables that students find uncomfortable overnight. SleepGuardian bridges this gap using a **Dual ESP32-S3 Zero-Docker architecture** that eliminates the cost and setup complexity of a single-board Linux computer while retaining full local persistence, an embedded MQTT broker, an embedded web/3D dashboard, and CA-verified TLS cloud uplinks.

---

## 3. System Architecture and Engineering Design

### 3.1 Dual ESP32-S3 Architecture and Data Flow

```text
┌─────────────────────────────────────────────┐       Wi-Fi SoftAP ("SleepGuardian-GW")
│  BOARD 1: SENSOR NODE (ESP32-S3 N16R8)      │       192.168.4.1 · MQTT TCP :1883
│  • INMP441 I2S Mic -> 3-Class MLP AI (E7)   │ ────────────────────────────────────────────┐
│  • MPU-6050 IMU (0x69) + MAX30102 (0x57)    │   sg/v1/node/<id>/telemetry (1 Hz JSON)     │
│  • DS3231 RTC (0x68) + AT24C32 (0x56)       │ <───────────────────────────────────────────┤
│  • HLK-LD2410C mmWave (UART)                │   sg/v1/node/<id>/ack (Commit-before-ACK)   │
│  • KY-004 Hardware Mute ISR (GPIO15) (E2)   │                                             ▼
│  • KY-016 Status RGB LED (GPIO11-13)        │   ┌─────────────────────────────────────────────────┐
│  • 5 FreeRTOS Tasks + 600-slot PSRAM Ring   │   │  BOARD 2: STANDALONE GATEWAY (ESP32-S3 N16R8)   │
└─────────────────────────────────────────────┘   │  • WIFI_AP_STA (SoftAP + Internet Hotspot STA)  │
                                                  │  • Embedded PicoMQTT Broker (:1883)             │
         ┌────────────────────────────────────────┤  • Room I2C Bus (SDA=8, SCL=9):                 │
         │  Local Real-Time Closed Loop (M2/M4)   │      ENS160 (0x53: eCO2/TVOC/AQI)               │
         ▼                                        │      AHT21  (0x38: Temp/RH) + BH1750 (0x23 opt) │
┌─────────────────────────┐                       │  • PSRAM Rings + LittleFS /events.json (E4)     │
│ • SG90 Flag (GPIO2 PWM) │                       │  • Policy Engine: 20/30s alarm -> Flag + Alert  │
│ • Buzzer (GPIO1 2.4kHz) │                       │  • Embedded Web + 3D Dashboard (HTTP :80)       │
│ • RGB LED (GPIO4/5/6)   │                       └──────────────┬──────────────────┬───────────────┘
└─────────────────────────┘                                      │                  │
                                  MQTT over TLS 1.2 (:8883)      │                  │ HTTPS TLS 1.2 (:443)
                                  DigiCert Global Root G2 (E5)   ▼                  ▼ GlobalSign Root CA (E5)
                                                  ┌─────────────────────┐  ┌────────────────────────┐
                                                  │ ThingSpeak Cloud    │  │ Discord Bot API (M6)   │
                                                  │ (Raw Time Series)   │  │ Real-Time Room Alerts  │
                                                  └─────────────────────┘  └────────────────────────┘
```

**Proposal-to-Final Hardware Refinements (per Brief Section 4.4):**
1. **Gateway Compute (Raspberry Pi 5 → ESP32-S3 N16R8):** Replacing the Pi 5 + Docker stack with a second ESP32-S3 running `WIFI_AP_STA`, `PicoMQTT::Server`, `LittleFS`, and `WebServer` cut BOM cost by ~฿3,000, reduced boot time to <3 s, and removed all OS/Docker failure modes while preserving every protocol and cloud feature. An optional Next.js 16 + Three.js LAN dashboard (`:3000`) consumes the Gateway's `/api/dashboard` endpoint alongside the Gateway's built-in SPA (`:80`).
2. **Gateway Climate Sensors (BME280 + SCD41 → ENS160 + AHT21):** Replaced the costly SCD41 + BME280 pair with the compact `ENS160 + AHT21` dual-sensor module (`0x53` + `0x38`, providing Temp, RH, eCO₂, TVOC, and AQI with live temperature/humidity compensation), with optional `BH1750` (`0x23`) lux support ready in firmware.
3. **Actuator Drive (PCA9685 → Direct LEDC PWM on GPIO 2):** During integration testing, our PCA9685 breakout module held `SDA (GPIO 8)` permanently `LOW`, blocking the shared I²C bus. We moved SG90 actuation directly to **ESP32-S3 LEDC Channel 6 (dedicated Timer 3, 50 Hz, 14-bit resolution) on `GPIO 2`**, powered from the 5 V rail of the expansion board (fed by a 9 V DC battery supply). This completely isolated servo current from USB power and restored clean I²C operation on `GPIO 8/9`.
4. **Notification Channel (Telegram → Discord Bot API):** Migrated remote alert delivery to Discord REST API over CA-verified HTTPS (`GlobalSign Root CA`) for direct team channel visibility; ThingSpeak remains our primary cloud time-series platform over CA-verified MQTT TLS (`:8883`).

### 3.2 Hardware BOM and Verified Pin Map

| Board | Component | Interface / Pins | Role & Rubric Item |
| :--- | :--- | :--- | :--- |
| **Board 1** (Node) | ESP32-S3 DevKitC-1 N16R8 | 16 MB Flash, 8 MB Octal PSRAM | Sensor Node MCU (E1, E2, E4, E7, E8) |
| **Board 1** (Node) | **INMP441** Digital MEMS Mic | I²S: `SCK=GPIO6`, `WS=GPIO4`, `SD=GPIO5` | **Sensor 1:** 16 kHz audio for on-MCU AI (M1, M4, E7) |
| **Board 1** (Node) | **MPU-6050** 6-Axis IMU | I²C `0x69` (`AD0→3.3V`), `SDA=2, SCL=1` | **Sensor 2:** Bed motion intensity & burst count (M1, E8) |
| **Board 1** (Node) | **MAX30102** Optical PPG | I²C `0x57` (`PartID=0x15`), `SDA=2, SCL=1` | **Sensor 3:** Optical PPG bedside presence/HR (M1, E8) |
| **Board 1** (Node) | **DS3231** RTC + AT24C32 | I²C `0x68` / `0x56`, `SDA=2, SCL=1` | Hardware timekeeping synced via Gateway ACK (E8) |
| **Board 1** (Node) | **HLK-LD2410C** 24 GHz mmWave | UART `RX=18, TX=21`, `OUT=GPIO10` | **Sensor 4 (Optional 5V):** Non-contact bed presence |
| **Board 1** (Node) | **KY-004** Tactile Mute + **KY-016** RGB | `GPIO15` (`FALLING` ISR) · `GPIO11/12/13` | Hardware privacy mute interrupt (E2, M7) + status LED |
| **Board 2** (GW) | ESP32-S3 DevKitC-1 N16R8 | `WIFI_AP_STA`, LittleFS + 8 MB PSRAM | Standalone Gateway + Broker + Web/3D UI |
| **Board 2** (GW) | **AHT21** Temp & Humidity | I²C `0x38`, `SDA=GPIO8`, `SCL=GPIO9` | **Sensor 5:** Room temperature (°C) & RH (%) (M1, E8) |
| **Board 2** (GW) | **ENS160** Air Quality | I²C `0x53`, `SDA=GPIO8`, `SCL=GPIO9` | **Sensor 6:** eCO₂ (ppm), TVOC (ppb), AQI (M1, E8) |
| **Board 2** (GW) | **SG90** Micro Servo + Flag | `GPIO 2` (LEDC Ch 6, Timer 3, 50 Hz) + 5 V rail | **Physical Actuator (M2):** Alert flag `0° ↔ 70°` + 600 ms safe PWM release (M7) |
| **Board 2** (GW) | Active Buzzer + Status RGB LED | `GPIO 1` (LEDC Ch 4, 2.4 kHz) · `GPIO 4/5/6` | Local audible + visual alarm feedback |

### 3.3 Embedded Engineering Depth (II′ — 10/10 Points)

- **E1 — FreeRTOS Multitasking:** Board 1 runs **5 pinned FreeRTOS tasks** synchronized via queues (`qAudio`, `qMotion`), mutexes (`mI2c`, `mRing`), and event flags: `control` (Core 0, P6 — mute ISR + LED), `audio` (Core 1, P5 — dedicated core for 16 kHz I²S DMA + AI inference so networking never causes audio drops), `motion` (Core 0, P4 — IMU/I²C), `packer` (Core 0, P3 — 1 Hz packet assembly into 600-slot PSRAM ring), and `net` (Core 0, P2 — Wi-Fi SoftAP + MQTT + ACK). Board 2 runs `gw_env` (Core 0, P3 — 5 s I²C polling & ThingSpeak enqueuing) and `gw_uplink` (Core 0, P2 — STA Wi-Fi, NTP, and CA-verified TLS outbox draining) alongside Core 1's MQTT broker & HTTP server.
- **E2 — Interrupt-Driven I/O:** The `KY-004` mute switch on `GPIO 15` uses an `IRAM_ATTR` `FALLING`-edge hardware ISR (`muteIsr`) with 200 ms debounce that executes **zero blocking I/O**, calling only `vTaskNotifyGiveFromISR()` to wake `control_task` immediately (latency <1 ms) to stop I²S capture and switch the LED solid red.
- **E4 — Reliable Communication & Store-and-Forward:** Every 1 Hz telemetry packet carries `(node_id, boot_id, seq)`. Board 1 buffers up to **600 packets (10 minutes)** in PSRAM and only advances its read cursor upon receiving `sg/v1/node/<id>/ack` with `status="committed"`. Board 2 enforces **commit-before-ACK** into its PSRAM/LittleFS store using a 64-bit sliding deduplication bitmap (`seen_mask`) that drops duplicates idempotently while accepting out-of-order packets. Board 2 also maintains a 48-slot cloud outbox and LittleFS `/events.json` persistence across reboots.
- **E5 — Security:** Cloud uplinks enforce **TLS 1.2+ with pinned Root CA certificates** (`tls_roots.h`: DigiCert Global Root G2 for ThingSpeak `:8883`, GlobalSign Root CA for Discord `:443`). Board 2 validates every incoming node against a strict allowlist (`kAllowedNodes`) and rejects any payload containing `waveform`, `pcm`, or `raw_audio` keys. All credentials reside in gitignored `secrets.h` / `.env` files (`secrets.h.example` provided).
- **E7 — On-Device AI on MCU:** Model `sg-mlp24-esc50-v1` runs directly on Board 1's ESP32-S3 Core 1. Every 1-second frame (16,000 samples @ 16 kHz) is converted into a 20-dimensional DSP feature vector (6 time/spectral descriptors + 14 log-Goertzel filterbank energies spanning 120–3600 Hz), normalized via `StandardScaler`, and classified by a 2-layer MLP (`20 → 24 ReLU → 3 Softmax`, **579 float32 parameters ≈ 2.3 KB weights**). Trained on 50% real ESC-50 (Folds 1–3) + 50% synthetic room audio, it achieves **71.9% accuracy / 0.719 macro-F1** on the held-out real ESC-50 Fold 5 benchmark, driving Board 2's closed-loop policy engine (`≥20/30 s talking_alarm` @ conf `≥0.80` raises the SG90 flag, triggers buzzer + Discord alert, with 600 s cooldown).
- **E8 — Low-Level Register-Level I²C Drivers (Backup Depth):** Custom bare-Wire register drivers were written for `MPU-6050` (`PWR_MGMT_1/2` wake + direct 6-byte `0x3B` burst), `MAX30102` (`PartID 0xFF` verification), `DS3231` BCD time sync, `AHT21` (`0xBE` init + `0xAC` 20-bit trigger/unpack), `ENS160` (`0x10` mode + `0x13` T/RH compensation + `0x21` AQI/TVOC/eCO₂), and `BH1750` (`0x20` one-time high-res), plus a raw-GPIO I²C bus idle check and 9-clock bus recovery routine.

### 3.4 Telemetry & ACK JSON Contract

- **Node → Gateway (`sg/v1/node/<id>/telemetry`, 1 Hz):**
  `{"schema":"sg.telemetry.v1","node_id":"node-01","boot_id":"06e4f1c4","seq":1831,"ts_ms":1796559901565,"replayed":false,"muted":false,"presence":false,"label":"ambient","p_snore":0.04,"p_talking_alarm":0.02,"p_ambient":0.94,"rms_dbfs":-44.2,"motion_count":0,"motion_rms_g":0.008,"rssi":-21,"free_heap_kb":8303,"hw":{...}}`
- **Gateway → Node (`sg/v1/node/<id>/ack`):**
  `{"boot_id":"06e4f1c4","seq":1831,"status":"committed","dup":false,"gw_ts_ms":1796559901568}`

### 3.5 Safety Compliance (M7)

All electronics operate strictly at **3.3 V logic** and **5 V DC** for the SG90 actuator (zero mains 220 V AC wiring; no liquids; no unprotected Li-ion cells). The SG90 alert flag is software-clamped to `[0°, 70°]`, automatically de-energizes PWM after **600 ms** (`GW_SERVO_RELEASE_MS`) to eliminate stall torque/heating, and can be manually lowered at any time via the dashboard or `POST /api/flag`.

---

## 4. Testing, Quantitative Metrics, and Analysis

### 4.1 Test Plan and Procedures (Normal, Edge, and Failure Conditions)

| ID | Category | Test Procedure | Expected Outcome | Result |
| :---: | :--- | :--- | :--- | :---: |
| **T1** | Normal | Stream live audio/IMU on `node-01` + live AHT21/ENS160 on Board 2; inspect embedded `:80` and Next.js `:3000` dashboards | Live readings update every 1–5 s; ThingSpeak TLS & Discord HTTPS succeed | **PASS** |
| **T2** | Normal (M2/M4) | Trigger `POST /api/flag` (`up`/`down`) and sustained alarm policy (`20/30 s`) | SG90 rotates `0° ↔ 70°`, releases PWM after 600 ms, RGB LED + 2.4 kHz buzzer fire | **PASS** |
| **T3** | Edge (Scalability) | Run `scripts/run_benchmark.py`: connect `node-sim-01` & `node-sim-02` at 20 Hz each while physical `node-01` streams live (3 concurrent nodes) | Gateway tracks all 3 nodes independently with 0% loss and clean per-node stats | **PASS** |
| **T4** | Edge (Security/M7) | Publish from unauthorized `node-sim-03` and inject `"raw_audio":"forbidden_pcm"` key | Gateway rejects unknown node and rejects raw-audio payload without committing | **PASS** |
| **T5** | Failure (E4 Dedup/OOO) | Re-inject 10 duplicate `(boot_id, seq)` frames; send `seq=32` before `seq=31`; burst-replay 20 buffered frames (`replayed=true`) | 10/10 flagged `dup=true` & dropped; `seq=31` recovered via 64-bit mask; 20/20 committed | **PASS** |
| **T6** | Failure (I²C Bus Fault) | Faulty PCA9685 pulls `SDA (GPIO 8)` permanently `LOW` on boot | Bus idle check detects `SDA=LOW!`, runs 9-clock recovery, skips scan so Wi-Fi/MQTT/SG90 still boot | **PASS** |
| **T7** | Failure (Hardware Mute) | Press `KY-004` (`GPIO 15`) during live audio streaming | ISR fires immediately; I²S stops, LED turns solid red, dashboard shows `muted=true` | **PASS** |

### 4.2 Quantitative Performance Metrics (Real Hardware Measurements)

All metrics below were collected directly from our live Dual ESP32-S3 deployment on **6 Dec 2026** via [`scripts/run_benchmark.py`](../scripts/run_benchmark.py) (full raw JSON in [`docs/metrics/benchmark_results.json`](metrics/benchmark_results.json)):

| Metric | Measurement Method | Trials ($n$) | Mean ± SD | Min / p50 / p95 / Max | Target |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Gateway Internal Commit-to-ACK Latency** (`node-01` physical) | `esp_timer_get_time()` delta from MQTT RX to PSRAM commit + ACK publish | 71 | — | p50 **`3.45 ms`** · p95 **`3.72 ms`** | <50 ms |
| **End-to-End Multi-Node RTT** (`node-sim-01/02` + live `node-01`, 20 Hz stress) | Client `perf_counter()` from MQTT publish to `status=committed` ACK | 60 | **`112.69 ± 114.31 ms`** | `20.35` / **`68.23`** / `268.52` / `580.52 ms` | <500 ms p95 |
| **Multi-Node Packet Delivery Rate** (3 concurrent nodes) | Committed ACKs / 60 stress frames across 2 simulated + 1 physical node | 60 | **100.0% (`0.0%` loss)** | 60 / 60 committed in `5.644 s` | ≥99% |
| **E4 Backlog Burst Replay** (20 buffered frames) | Time to drain & commit 20 `replayed=true` frames after reconnect | 20 | **20/20 in `1,979.7 ms`** | p50 **`37.99 ms`** / packet | 0 duplicates |
| **SG90 Physical Actuator Cycle Time** (`GPIO 2` PWM) | End-to-end `POST /api/flag` (`up`/`down` × 4) including 600 ms safe PWM release + buzzer | 4 | **`958.13 ± 269.10 ms`** | `684.91` / `1,220.2` / `1,234.15` / `1,234.15 ms` | <2 s |
| **Embedded HTTP `/api/dashboard` Latency** (`13,017 B` JSON) | Repeated HTTP GETs over iPhone Hotspot LAN (`172.20.10.3:80`) | 10 | **`430.43 ± 285.93 ms`** | `189.91` / **`332.50`** / `1,217.09` / `1,217.09 ms` | <1 s p50 |
| **On-Device Audio AI Model (`sg-mlp24-esc50-v1`)** | Held-out ESC-50 Fold 5 evaluation + ESP32-S3 firmware footprint | Fold 5 | **71.9% Acc / 0.719 F1** | 579 params (~2.3 KB), Gateway RAM 14.3% / Flash 33.5% | ≥70% |
| **Live Cloud & Room Telemetry Verification** | Direct readback from `/api/dashboard` on Board 2 | Live | **AHT21:** `25.75 °C, 68.6% RH` | **ENS160:** `517 ppm eCO₂, 81 ppb TVOC, AQI 2` · ThingSpeak TLS + Discord HTTPS verified | Live TLS |

### 4.3 Analysis and Comparison

1. **Against Project Objectives:** Every core engineering objective was met or exceeded. Gateway-side commit-before-ACK completed in **3.45 ms (p50)**—well under our 50 ms budget—and sustained **3 concurrent nodes** (1 physical + 2 simulated at 20× nominal rate) with **0.0% packet loss** and **8,196 KB free PSRAM/heap headroom**. E4 duplicate injection (10/10 dropped), out-of-order recovery, backlog burst replay (20/20 in 1.98 s), and M7 raw-audio rejection all passed 100%.
2. **Against Commercial Solutions:** Unlike Withings Sleep (~฿5,500) or Amazon Halo Rise (~฿5,000), SleepGuardian delivers combined air-quality (`eCO₂`, `TVOC`, `Temp`, `RH`) and privacy-preserving on-MCU audio classification for **~฿2,400**, continues logging and physically raising the SG90 alert flag when the Internet is disconnected, and exposes open JSON/MQTT interfaces rather than a closed vendor cloud.
3. **Observed Variance:** End-to-end Wi-Fi RTT (`68.23 ms` p50 vs `268.52 ms` p95) and HTTP `/api/dashboard` latency (`332.5 ms` p50 vs `1,217 ms` max) exhibit occasional spikes when `uplink_task` performs a blocking TLS handshake to ThingSpeak (`:8883`) on the shared single-radio Wi-Fi interface; local sensing and SoftAP packet buffering absorb this completely without dropping data.

---

## 5. Discussion, Engineering Challenges, and Conclusion

Building a Dual ESP32-S3 system surfaced several instructive low-level hardware bugs that strengthened our final design:
- **ESP32-S3 Arduino `Wire` Repeated-Start Bug:** `Wire.endTransmission(false)` triggered `i2cWriteReadNonStop Error 263` on Board 1's MAX30102/DS3231; switching to `endTransmission(true)` resolved all bus errors cleanly.
- **Pin & Timer Conflicts:** `MPU-6050 INT` initially collided with `INMP441 WS` on `GPIO 4` (resolved by moving to clean I²C polling while keeping `KY-004` on `GPIO 15` as our dedicated hardware ISR), and Board 2's SG90 LEDC channel initially shared Timer 1 with the 5 kHz RGB LED (resolved by assigning SG90 to dedicated **LEDC Channel 6 / Timer 3** on `GPIO 2`).
- **Stuck-LOW I²C Bus Protection:** When a faulty PCA9685 pulled `SDA (GPIO 8)` permanently low, the boot-time I²C scan hung Wi-Fi startup. Adding a pre-`Wire.begin()` GPIO idle check + 9-clock recovery + direct `GPIO 2` PWM servo drive made the Gateway resilient to I²C bus faults.
- **Single-Socket HTTP Coalescing:** Concurrent browser `fetch()` bursts previously overwhelmed the ESP32 `WebServer`. Consolidating all dashboard state into a single `/api/dashboard` endpoint (~13 KB) with 1 s server-side coalescing in Next.js eliminated dropped updates.

**Conclusion:** SleepGuardian demonstrates that a dual-microcontroller ESP32-S3 architecture can deliver end-to-end reliable IoT sensing, on-device TinyML audio classification, physical closed-loop actuation, CA-verified TLS cloud integration, and interactive 2D/3D dashboards—without requiring a Raspberry Pi, Docker, or raw-audio cloud uploads.

---

## 6. Team Roles, Git Repository, and AI Tool Declaration

### 6.1 Member Roles and Contributions

| Student ID | Name | Role | Core Responsibilities & Contributions |
| :--- | :--- | :--- | :--- |
| **6833211521** | **นายภัทรดนัย อัคราช** | Project Manager & Test Lead | รวบรวมความต้องการของ stakeholder, จัดลำดับความสำคัญ (priority), บริหาร timeline และทรัพยากรภายใต้ข้อจำกัดให้โปรเจกต์สำเร็จครบทุกเกณฑ์ (M1–M8, E1–E8), วางแผนการทดสอบและเก็บผล quantitative metrics (`scripts/run_benchmark.py`) รวมถึงจัดทำรายงานสรุป |
| **6833028021** | **นายจิรณินท์ พิริยะวัฒน์** | Embedded Hardware Assembly & Wiring | ต่อวงจรและประกอบบอร์ดฮาร์ดแวร์จริงทั้งฝั่ง Sensor Node (ESP32-S3 #1) และ Gateway (ESP32-S3 #2), เชื่อมต่อเซ็นเซอร์ I²C/I²S/UART และแอคชูเอเตอร์ SG90/Buzzer/RGB LED รวมถึงตรวจเช็กหน้างานให้ระบบทำงานได้จริง |
| **6833072621** | **นายณภัทร ศรวิชัย** | System Architect, Circuit Blueprint & On-Device ML | รับผิดชอบการเชื่อมต่อวงจรไฟฟ้า วางแผน Blueprint และออกแบบสถาปัตยกรรม/แนวทางการดำเนินงานของระบบ (Node–Gateway–Cloud) รวมถึงพัฒนาโมเดล Machine Learning (`sg-mlp24-esc50-v1`) สำหรับวิเคราะห์และประมวลผลข้อมูลเสียงบน MCU เพื่อนำไปทดสอบและประเมินผลในสถานการณ์จริง |
| **6833249421** | **นายศรวัสย์ ศรีสาคร** | Enclosure, Mechanical Integration & 3D Visualization | ออกแบบกล่องและการติดตั้งอุปกรณ์ (Enclosure & Mechanical Integration) รวมถึงสร้างโมเดล 3D ของทั้ง Sensor Node และ Gateway (`3D-PRINT/`, `3d-model/sleepguardian-3d.html`) ตามข้อกำหนดบอร์ด เพื่อให้ประกอบและเปิดแก้สายง่าย เสียบพอร์ตครบ ระบายความร้อนได้ดี และเซ็นเซอร์อ่านค่าผ่านผนังกล่องได้ถูกต้อง พร้อมสำหรับทดสอบและ demo |

- **Public Git Repository:** https://github.com/fifaak/embed_finalproj (zero credentials committed; verified via `.gitignore` excluding `secrets.h` and `.env`).

### 6.2 AI Tool Declaration (Brief Section 4.6)

In accordance with Section 4.6 of the course brief, we declare our use of **Google Antigravity (AI coding assistant)** during development for: (1) accelerating firmware scaffolding and debugging (`gateway_main.cpp`, `gateway_web.h`, `dashboard/src/lib/data/gateway.ts`), (2) generating the pure-Python live benchmark harness (`scripts/run_benchmark.py`), and (3) assisting with documentation formatting and architecture diagrams. All hardware wiring, pin allocation, protocol design, live debugging, measurements, and final integration were executed, tested, and verified on physical ESP32-S3 hardware by our team, and every member can explain their respective modules during Q&A.

---

## References

1. Withings, *Sleep Analyzer Technical Specifications*, https://www.withings.com/sleep-analyzer
2. Qingping Technology, *Qingping Air Monitor Lite Product Specifications*, https://www.qingping.co
3. Eve Systems, *Eve Room — Indoor Air Quality Monitor*, https://www.evehome.com/en/eve-room
4. Amazon, *Halo Rise Bedside Sleep Tracker Overview*, 2022.
5. K. J. Piczak, "ESC: Dataset for Environmental Sound Classification," *Proc. 23rd ACM International Conference on Multimedia*, pp. 1015–1018, 2015.
6. Espressif Systems, *ESP32-S3 Technical Reference Manual*, v1.5, 2024.
7. MathWorks, *ThingSpeak MQTT API Documentation (TLS Port 8883)*, https://www.mathworks.com/help/thingspeak/mqtt-api.html
