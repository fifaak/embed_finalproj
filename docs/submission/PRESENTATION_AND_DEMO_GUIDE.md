# SleepGuardian (Team G31) — 10-Minute Presentation, Live Demo, Video Script & Q&A Guide

**Event:** CEDT Embedded Systems Final Presentation (Tue 8 Dec 2026 — 10 min presentation + Live Demo + Individual Q&A)  
**Team G31 (`putterlovemom2`):**
- **6833211521** — นายภัทรดนัย อัคราช *(Project Manager & Test Lead)*
- **6833028021** — นายจิรณินท์ พิริยะวัฒน์ *(Embedded Hardware Assembly & Wiring)*
- **6833072621** — นายณภัทร ศรวิชัย *(System Architect, Circuit Blueprint & On-Device ML)*
- **6833249421** — นายศรวัสย์ ศรีสาคร *(Enclosure, Mechanical Integration & 3D Modeling)*

---

## 1. 10-Minute Presentation Timeline (12 Rubric-Aligned Slides, 4 Speakers)

> ตรงตามลำดับหน้าของไฟล์ [G31_SleepGuardian_Slides.pdf](G31_SleepGuardian_Slides.pdf) (12 สไลด์ — เรียงตรงตามใบให้คะแนน 70 คะแนน `I → II → II' → III → Live Demo → IV → สรุป`)

| Time | Slide | Topic | Speaker | Key Points to Emphasize |
| :---: | :---: | :--- | :--- | :--- |
| **0:00–1:10** | **1–2** | Cover, Problem, Evidence & Privacy Scope (I) | **ภัทรดนัย** (PM) | Dorm sleep pain points (CO₂ >1,200 ppm, noise/alarms), market gap vs Withings/Halo/Qingping (~฿2,400 vs ฿5,000+), non-medical scope & **privacy-by-design** (`memset()` RAM wipe + `KY-004` Mute). |
| **1:10–1:45** | **3** | **3D Dorm Bedroom Placement (Digital Twin)** | **ศรวัสย์** (Mech/3D) | Show 4 views of the interactive Three.js 3D bedroom (`/3d` & `:3000`): **Box 1** bedside nightstand, **Box 2** study desk, end-to-end 3D dataflow, and X-ray enclosure internals. |
| **1:45–2:35** | **4** | Dual ESP32-S3 Architecture, JSON Contract, Scalability & Proposal 4.4 (II) | **ณภัทร** (Architect/ML) | Zero-Docker Dual ESP32-S3 diagram, 2-line **JSON Contract** (`telemetry` + `ack`), 4 **Proposal → Final changes** (Pi 5 → ESP32-S3 #2, BME+SCD → ENS160+AHT21, PCA9685 → `GPIO 2`, Telegram → Discord), and 3-node scalability. |
| **2:35–3:25** | **5** | Hardware Integration, 3D Enclosures & Safety (III, M1, M2, M7) | **จิรณินท์ + ศรวัสย์** | 6+ sensors across 2 boards (M1), **SG90 on `GPIO 2`** + 5 V rail from 9 V DC (M2), custom 3D enclosures (ENS160 airflow, SG90 slot), and M7 safety (low-voltage DC, 600 ms PWM cutoff). |
| **3:25–5:05** | **6–7** | Embedded Depth (10/10) & On-MCU Audio AI + Confusion Matrix (II', E7, M4) | **ณภัทร** (Architect/ML) | **E1** (5+2 FreeRTOS tasks), **E2** (`KY-004` ISR), **E4** (600-slot PSRAM + commit-before-ACK + 64-bit dedup), **E5** (CA-verified TLS + allowlist), **E7** (`sg-mlp24-esc50-v1`, 579 params, **71.9% ESC-50 Fold 5** + real Confusion Matrix showing `snore 30/35` & only 1 false alarm), **E8** (custom I²C + 9-clock recovery). |
| **5:05–5:35** | **8** | Live Dashboards & Notifications (III UX, M5, M6) | **ศรวัสย์** (Mech/3D) | Real Embedded SPA (`:80` & `/3d`), Hardware Healthcheck (`/devices`), ThingSpeak TLS & Discord HTTPS, plus SoftAP `192.168.4.1` offline access. |
| **5:35–7:55** | **9** | **LIVE DEMO (2 min 20 s)** (V) | **จิรณินท์ + ศรวัสย์ + ภัทรดนัย** | 5-step Live Demo Runbook below (live sensors → hardware mute ISR → SG90 flag + Buzzer → Discord & ThingSpeak TLS → 3-node benchmark). |
| **7:55–9:30** | **10–11** | Test Plan (Normal/Edge/Failure), Auto-Recovery & Quantitative Charts (IV, III.2–3) | **ภัทรดนัย** (Test Lead) | 7-row Test Matrix (`T1–T7` covering Normal, Edge & Failure), auto-recovery, and all 3 real-data charts (`3.45 ms` p50 ACK, `0%` loss across 3 nodes, `10/10` dedup, `958±269 ms` SG90, cost vs commercial products). |
| **9:30–10:00** | **12** | Engineering Fixes, M1–M8 Checklist, Teamwork Gallery & Q&A | **ภัทรดนัย** (PM) | 3 key hardware fixes (Wire Error 263, Stuck-LOW I²C → GPIO 2 Timer 3, HTTP coalescing), M1–M8 & Depth 10/10 checklist, team photos, GitHub repo, Q&A. |

---

## 2. Live Demo Runbook (2 Minutes — Zero-Panic Checklist)

### Pre-Demo Setup (5 Minutes Before Slot)
1. **iPhone Personal Hotspot (`Fifa’s iphone`)**: Turn ON with **Maximize Compatibility = ON** (2.4 GHz) and keep the Personal Hotspot settings screen open for 15 s until Board 2 joins (`172.20.10.3`).
2. **Power both boards**:
   - Board 1 (Sensor Node): USB-C power (joins SoftAP `SleepGuardian-GW` automatically).
   - Board 2 (Gateway): USB-C + **9 V DC battery** into the Expansion Board jack (powers the 5 V rail for SG90 on `GPIO 2`).
3. **Open 3 Browser Tabs ready to switch**:
   - Tab 1: **Embedded Gateway Dashboard** (`http://172.20.10.3/`) — Overview & Healthcheck tab.
   - Tab 2: **Next.js Thai 3D Room Dashboard** (`http://localhost:3000/` and `/devices`).
   - Tab 3: **Discord Alert Channel** + **ThingSpeak Channel** (showing live TLS points).

### 5-Step Live Demo Sequence (During 6:45–8:45)
1. **Live End-to-End Sensing (`0:20`)** — *จิรณินท์ points to boards, ภัทรดนัย shows dashboard*:
   - Point out live `AHT21` (`°C / %RH`) and `ENS160` (`eCO₂ / TVOC / AQI`) on Board 2 plus live `node-01` 1 Hz AI label (`ambient`/`snore`/`talking_alarm`) and `~3.4 ms` ACK latency.
2. **Hardware Mute Interrupt — E2 + M7 (`0:20`)** — *จิรณินท์ presses `KY-004` on Board 1*:
   - Show Board 1 LED immediately snap to **solid Red** (`<1 ms` ISR, I²S stopped) and Dashboard badge change to `MUTED`. Press again to unmute.
3. **Closed-Loop Physical Actuator — M2 + M4 (`0:30`)** — *ภัทรดนัย clicks **Raise Flag** (or runs curl)*:
   ```bash
   curl -X POST http://172.20.10.3/api/flag -H "Content-Type: application/json" -d '{"action":"up"}'
   ```
   - Watch **SG90 rotate `0° → 70°`** (with 600 ms safe PWM release), **Buzzer beep 2×**, and **RGB LED blink Red/Amber**. Lower back to `0°` (`{"action":"down"}`).
4. **Cloud & Discord Alert — M5 + M6 + E5 (`0:20`)** — *ภัทรดนัย triggers test alert*:
   ```bash
   curl -X POST http://172.20.10.3/api/notify/test -H "Content-Type: application/json" -d '{"message":"Live Demo Alert - Team G31"}'
   ```
   - Show message popping up live in Discord (`HTTPS TLS :443`) + live ThingSpeak chart (`MQTT TLS :8883`).
5. **3-Node Scalability & E4 Benchmark (`0:30`)** — *ณภัทร / ภัทรดนัย runs 1 command*:
   ```bash
   python3 scripts/run_benchmark.py
   ```
   - Show `node-01` (physical) + `node-sim-01` + `node-sim-02` all appearing live on `/devices`, **60/60 ACKed (0% loss)**, **10/10 duplicates dropped**, and **20/20 backlog replayed**.

> **Backup Plan (if venue Wi-Fi interference hits):** Connect laptop directly to Board 2's own SoftAP **`SleepGuardian-GW`** (password from `secrets.h`) and open **`http://192.168.4.1/`** — all local sensing, 3D UI (`/3d`), SG90 flag, and E4 buffering continue working **100% offline without Internet**!

---

## 3. 3–5 Minute Demo Video Storyboard (Target: 4:00 min — VI.Video 4/4 pts)

| Timestamp | Scene | Visuals | Voiceover / Script |
| :---: | :--- | :--- | :--- |
| **0:00–0:30** | **Intro & Team** | Title card + all 4 members on camera (Chulalongkorn Univ. CEDT badge, Team G31) | "สวัสดีครับ พวกเราทีม G31 จาก CEDT จุฬาลงกรณ์มหาวิทยาลัย นำเสนอ **SleepGuardian** ระบบติดตามสภาพแวดล้อมการนอนด้วย Edge AI แบบเน้นความเป็นส่วนตัวครับ" (แนะนำชื่อสมาชิกทั้ง 4 คน) |
| **0:30–1:15** | **Problem & Architecture** | Show animated/SVG architecture diagram + close-up of Board 1 & Board 2 | อธิบายปัญหาหอพัก (CO₂ สูง, ร้อน, เสียงรบกวน/นาฬิกาปลุก) และสถาปัตยกรรม **Dual ESP32-S3 ไร้ Docker** ที่ไม่บันทึกเสียงดิบและทำงานได้แม้เน็ตล่ม |
| **1:15–2:05** | **Hardware, AI & Enclosure** | Close-up pan of sensors (`INMP441`, `MPU-6050`, `MAX30102`, `AHT21`, `ENS160`, `SG90`), 3D printed enclosure & `/3d` browser model | ชี้เซ็นเซอร์ทั้ง 6 ตัวบน 2 บอร์ด, กล่อง 3D ที่ออกแบบช่องระบายอากาศและช่องธง SG90, และอธิบายโมเดล AI `sg-mlp24-esc50-v1` (579 params) ที่รันตรงบน ESP32-S3 |
| **2:05–3:20** | **Live System Demo** | Split-screen: physical boards + Embedded Dashboard (`172.20.10.3`) + Next.js 3D UI (`:3000`) + Discord | โชว์ค่าจริง `25.8 °C / 517 ppm eCO₂` → กดปุ่ม Mute (`GPIO 15` ISR, LED แดงทันที) → สั่งยกธง SG90 `0°→70°` + Buzzer → โชว์แจ้งเตือนเด้งเข้า Discord + กราฟ ThingSpeak |
| **3:20–3:50** | **Benchmarks & E4 Proof** | Terminal running `run_benchmark.py` + KPI summary overlay | โชว์ผลทดสอบจริง: 3 nodes พร้อมกัน `0%` packet loss, commit-to-ACK `3.45 ms` p50, duplicate drop `10/10`, backlog replay `20/20` ใน `1.98 s` |
| **3:50–4:05** | **Outro** | GitHub QR / URL (`github.com/fifaak/embed_finalproj`) + Thank you | สรุปจุดเด่นและขอบคุณครับ |

---

## 4. Individual Q&A Preparation (V.Individual Q&A — 3/3 pts)

> **Remember:** Examiners pick members at random and ask technical questions about **their own part**. Every member should review their 4 Q&As below!

### 1) นายภัทรดนัย อัคราช (`6833211521`) — Project Manager & Test Lead
- **Q: ทำไมเปลี่ยนจาก Raspberry Pi 5 ใน Proposal มาเป็น ESP32-S3 ตัวที่ 2?**
  - **A:** ลดต้นทุน BOM ลงกว่า ฿3,000, บูตเร็ว <3 วินาที, ไม่พึ่ง Docker/OS ที่อาจพังหน้างาน และยังทำ SoftAP + Embedded MQTT (`PicoMQTT`) + PSRAM/LittleFS + ThingSpeak TLS + Web/3D Dashboard ได้ครบ 100% บนชิปเดียวครับ
- **Q: วัด Latency และ Packet Loss ยังไง? มีความแปรปรวน (variation) แค่ไหน?**
  - **A:** ใช้ `esp_timer_get_time()` บน Board 2 วัด internal commit-to-ACK ได้ p50 **`3.45 ms`** / p95 **`3.72 ms`** และรัน `scripts/run_benchmark.py` ยิง 60 packets จาก 2 simulated nodes (20 Hz) พร้อม physical `node-01` ได้ delivery **100% (0% loss)**, client RTT mean `112.69 ± 114.31 ms` (p50 `68.23 ms`, p95 `268.52 ms` — spike เกิดตอน `uplink_task` ทำ TLS handshake บนวิทยุ Wi-Fi เดียวกันครับ)
- **Q: ทดสอบ Failure Conditions อะไรบ้าง?**
  - **A:** ครบ 4 แบบ: (1) ยิง duplicate 10 แพ็กเก็ต → ดรอป 10/10 (`dup=true`), (2) ส่ง out-of-order `seq=32→31` → กู้คืนได้ด้วย 64-bit bitmap, (3) ตัดเน็ตและ burst replay 20 แพ็กเก็ต → commit 20/20 ใน `1.98 s`, (4) ส่ง `raw_audio` key & unknown node → Gateway ปฏิเสธทิ้งทันที
- **Q: รับประกันความเป็นส่วนตัว (Privacy) และความปลอดภัย (M7) ยังไง?**
  - **A:** ทุกอย่างใช้ไฟ 3.3 V / 5 V DC (ไม่มีไฟบ้าน 220 V), SG90 จำกัดมุม `0°–70°` และตัด PWM หลัง `600 ms` กันมอเตอร์ร้อน; เสียงดิบถูกล้างด้วย `memset` ทันทีหลัง inference และมีปุ่ม Hardware Mute ตัด I²S ครับ

### 2) นายจิรณินท์ พิริยะวัฒน์ (`6833028021`) — Embedded Hardware Assembly & Wiring
- **Q: บนทั้ง 2 บอร์ดมีเซ็นเซอร์กี่ตัว ต่อผ่านบัสและขาไหนบ้าง?**
  - **A:** รวม 6+ ตัวครับ — **Board 1 (Node):** `INMP441` (I²S `SCK=6, WS=4, SD=5`), `MPU-6050` (`0x69`), `MAX30102` (`0x57`), `DS3231` (`0x68`) บน I²C `SDA=2, SCL=1` + ปุ่ม Mute `KY-004` (`GPIO 15`) + RGB LED (`11/12/13`); **Board 2 (Gateway):** `AHT21` (`0x38`) + `ENS160` (`0x53`) บน I²C `SDA=8, SCL=9` + **SG90 Servo (`GPIO 2`)** + Buzzer (`GPIO 1`) + RGB LED (`4/5/6`)
- **Q: ทำไมไม่ใช้ PCA9685 แล้วเปลี่ยนมาต่อ SG90 ตรงที่ `GPIO 2`?**
  - **A:** ตอนเทสต์จริง บอร์ด PCA9685 ดึงขา `SDA (GPIO 8)` ลง `LOW (0V)` ค้าง ทำให้ I²C สแกนไม่ผ่านและไม่เห็น ENS160/AHT21 พอถอดออกแล้วขับ SG90 ตรงผ่าน `GPIO 2` (LEDC Timer 3, 50 Hz) โดยจ่ายไฟ 5 V แยกจากแจ็คถ่าน 9 V บน Expansion Board ทั้ง I²C และ Servo ทำงานนิ่ง 100% และบอร์ดไม่ไฟตกครับ
- **Q: ทำไมต้องต่อไฟ 5 V แยกให้ Servo ไม่ดึงจากขา 5V ของ USB?**
  - **A:** บน ESP32-S3 DevKitC-1 ตอนเสียบช่อง USB OTG ขา `5V` บนบอร์ดไม่มีไฟออก และถึงมีไฟ กระแสกระชากของ SG90 ตอนออกตัว (~300–500 mA) อาจทำให้ ESP32 brownout รีเซ็ตได้ การใช้ 5 V rail จาก DC jack 9 V แยกเลี้ยง Servo พร้อมต่อ `GND` ร่วมจึงปลอดภัยและนิ่งกว่าครับ
- **Q: เกิดปัญหาขาชนกันตอนประกอบไหม แก้ยังไง?**
  - **A:** มี 2 จุดครับ: (1) `MPU-6050 INT` เดิมชนกับ `INMP441 WS` ที่ `GPIO 4` จึงย้ายไปใช้ `KY-004` ที่ `GPIO 15` เป็น hardware ISR แทน, (2) PWM ของ Servo เดิมใช้ LEDC Timer เดียวกับไฟ RGB LED (5 kHz vs 50 Hz) จึงแยก Servo ไปอยู่ **LEDC Channel 6 (Timer 3)** โดยเฉพาะครับ

### 3) นายณภัทร ศรวิชัย (`6833072621`) — System Architect, Circuit Blueprint & On-Device ML
- **Q: อธิบายสถาปัตยกรรม FreeRTOS (E1) และ ISR (E2) บน Board 1 หน่อย?**
  - **A:** Board 1 รัน **5 FreeRTOS tasks** แยก 2 Core: `audio` (Core 1, P5) ทำ I²S DMA + AI inference โดยเฉพาะไม่ให้ Wi-Fi แทรก; Core 0 รัน `control` (P6 — รับแจ้งเตือนจาก `IRAM_ATTR muteIsr` บน `GPIO 15` ผ่าน `vTaskNotifyGiveFromISR()` โดยไม่ทำ I²C/Serial ใน ISR), `motion` (P4 — IMU/I²C), `packer` (P3 — ประกอบ JSON ลง 600-slot PSRAM ring), `net` (P2 — MQTT + รอ ACK) ครับ
- **Q: โมเดล AI (`sg-mlp24-esc50-v1`, E7) ทำงานยังไงบน ESP32-S3?**
  - **A:** รับเสียง 1 วินาที (16,000 samples @ 16 kHz) สกัด 20 features (6 time/spectral features + 14 log-Goertzel filterbank 120–3600 Hz) → StandardScaler → MLP 2 ชั้น (`20→24 ReLU→3 Softmax`) ใช้พารามิเตอร์เพียง **579 float32 (~2.3 KB)** เทรนด้วย 50% Real ESC-50 (Folds 1–3) + 50% synthetic ได้ **71.9% accuracy / 0.719 macro-F1** บน ESC-50 Fold 5 และล้าง buffer PCM ด้วย `memset` ทันทีหลัง inference ครับ
- **Q: E4 Commit-before-ACK กับ 64-bit Deduplication ทำงานยังไง?**
  - **A:** Node ใส่ `(node_id, boot_id, seq)` ในทุกแพ็กเก็ตและเก็บใน PSRAM ring 600 ช่อง จะเลื่อน read pointer ก็ต่อเมื่อได้ ACK `status="committed"` จาก Gateway เท่านั้น ฝั่ง Gateway บันทึกลง PSRAM/LittleFS ก่อนแล้วค่อยส่ง ACK กลับ โดยใช้ `seen_mask` (uint64_t) เช็กซ้ำและรองรับแพ็กเก็ตมาสลับลำดับ (out-of-order) ย้อนหลังได้ 64 ลำดับครับ
- **Q: E5 Security ป้องกันอะไรบ้าง?**
  - **A:** การเชื่อมต่อ Cloud ทั้ง ThingSpeak (`:8883`) และ Discord (`:443`) ใช้ `WiFiClientSecure` พร้อม **Root CA certificate pinning** (`DigiCert Global Root G2`, `GlobalSign Root CA`) ไม่ใช้ `setInsecure()`, มี node allowlist ปฏิเสธ node แปลกปลอม, และไฟล์รหัสผ่าน (`secrets.h`, `.env`) อยู่ใน `.gitignore` ไม่ถูก push ขึ้น Git ครับ

### 4) นายศรวัสย์ ศรีสาคร (`6833249421`) — Enclosure, Mechanical Integration & 3D Modeling
- **Q: การออกแบบกล่อง Sensor Node กับ Gateway คำนึงถึงข้อจำกัดของเซ็นเซอร์อะไรบ้าง?**
  - **A:** (1) **ENS160 + AHT21** ต้องมีช่องลมระบายอากาศและแยกห่างจากความร้อนของ ESP32/Regulator เพื่อให้ค่าอุณหภูมิและ eCO₂ ไม่เพี้ยน, (2) **INMP441** มีช่องรับเสียงตรงด้านบนกล่อง, (3) **SG90 Flag** มีช่องเปิดบนฝาให้ก้านธงยกได้อิสระ `0°–70°` โดยไม่ติดขอบ, (4) มีช่อง USB-C, DC Jack 9V และฝาเปิดแบบบำรุงรักษาง่ายสำหรับแก้สายหน้างานครับ
- **Q: โมเดล 3D ที่ทำ (`sleepguardian-3d.html` / `/3d`) เชื่อมกับระบบจริงยังไง?**
  - **A:** โมเดล 3D ถูกบีบอัดเป็น gzip (`26.9 KB` ใน `gateway_3d.h`) เสิร์ฟตรงจากแฟลชของ ESP32-S3 Gateway ที่ `/3d` และซิงก์ค่า `/api/state` แบบเรียลไทม์ทุก 2.5 วินาที พร้อมโหมด Exploded View, อนิเมชันการไหลของข้อมูล, และตำแหน่งธง SG90 ที่ขยับตามสถานะจริงของบอร์ด รวมถึงมีหน้า 3D ห้องนอนใน Next.js Dashboard (`:3000`) ที่อัปเดตสี CO₂/อุณหภูมิตามค่าจริงครับ
- **Q: ทำไมแยกกล่องเป็น 2 กล่อง (Bedside Node + Desk Gateway)?**
  - **A:** เพื่อให้ **Sensor Node** วางข้างเตียงได้เงียบและปลอดภัย (ไร้เสียง Buzzer/Servo รบกวนตอนนอน, กดปุ่ม Mute ได้ใกล้มือ) ส่วน **Gateway** วางบนโต๊ะทำงาน/หน้าประตูเพื่อให้เห็นธง SG90 แจ้งเตือนชัด วัดอากาศกลางห้องได้แม่นยำ และต่อไฟ 5 V / Hotspot ได้สะดวกครับ
- **Q: ถ้าต้องขยายเป็นหลายห้อง (Scalability) กล่องและระบบรองรับยังไง?**
  - **A:** ออกแบบกล่อง Sensor Node ให้เป็นโมดูลมาตรฐานที่พิมพ์เพิ่มได้เลยและแฟลชเปลี่ยนแค่ `NODE_ID` (`node-01`, `node-02`, ...); ฝั่ง Gateway และ Dashboard รองรับหลาย Node พร้อมกันอยู่แล้ว (ทดสอบจริงแล้ว 3 Nodes พร้อมกันด้วย 0% loss) ครับ
