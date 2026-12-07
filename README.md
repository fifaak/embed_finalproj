# SleepGuardian — Privacy-First Edge-AI Dormitory Sleep Monitor

**Course:** 2110356 / CEDT Embedded Systems Final Project 2026 — Smart Devices  
**Institution:** Department of Computer Engineering, Faculty of Engineering, Chulalongkorn University  
**Team:** G31 (`PutterLove67`)  
**Demo video (3:59):** https://youtu.be/GLb5ocw7mF0

SleepGuardian is a **Zero-Docker Dual ESP32-S3** smart sleep-environment monitor designed for university dormitories. A bedside **Sensor Node (ESP32-S3 #1)** captures room audio via `INMP441` I²S, runs an on-MCU 3-class MLP audio classifier (`sg-mlp24-esc50-v1`, 579 params, 71.9% Macro-F1 on ESC-50 Fold 5), immediately wipes raw PCM from RAM (`memset`), and publishes telemetry over Wi-Fi SoftAP MQTT with Commit-before-ACK (`E4`) to a standalone **Gateway (ESP32-S3 #2)**. The Gateway samples room air quality (`ENS160 + AHT21`), drives a physical **SG90 alert flag** on `GPIO 2` offline, serves an embedded Web + 3D Digital Twin (`/3d`), and forwards encrypted telemetry & alerts via CA-verified TLS to **ThingSpeak (`:8883`)** and **Discord (`:443`)**.

---

## Key Verified Performance Metrics

| Metric | Measured Result (`docs/metrics/benchmark_results.json`) |
| :--- | :--- |
| **Gateway Commit-to-ACK Latency (`node-01`, n=71)** | **3.45 ms** p50 · **3.72 ms** p95 |
| **3-Node Concurrent Delivery @ 20 Hz (n=60)** | **100.0% (0.0% loss)** in 5.644 s · RTT p50 **68.23 ms** |
| **E4 Fault Tolerance (Dedup / Out-of-Order / Backlog)** | **10/10** duplicates dropped · **20/20** backlog replayed in 1.98 s |
| **On-Device Audio AI (`sg-mlp24-esc50-v1`, E7)** | **71.9% Acc / 0.719 Macro-F1** (579 float32 params, ~2.3 KB) |
| **SG90 Physical Actuator (`GPIO 2` LEDC 50 Hz, M2)** | **958.1 ± 269.1 ms** cycle (incl. 600 ms safe PWM release) |
| **Gateway Memory Headroom (ESP32-S3 N16R8)** | RAM **14.3%** · Flash **33.5%** · **8,196 KB** PSRAM free |

---

## Repository Structure

```text
embed_finalproj/
├── firmware/                  # Dual ESP32-S3 PlatformIO firmware ([env:node] & [env:gateway])
├── dashboard/                 # Next.js 16 + Three.js 3D Dorm Room Dashboard (:3000)
├── ml/                        # Audio AI training & C-header export pipeline (sg-mlp24-esc50-v1)
├── 3D-PRINT/                  # 3D-printed enclosure CAD/STL files (Box 1 Node & Box 2 Gateway)
├── 3d-model/                  # Interactive Three.js 3D Dorm Bedroom Twin (/3d)
├── scripts/                   # Hardware benchmark & PDF report/slide build scripts
│   ├── run_benchmark.py       # Zero-dependency live 3-node & E4/E5/M2 benchmark harness
│   ├── build_report_pdf.py    # Builds docs/submission/G31_SleepGuardian_Final_Report.pdf
│   └── build_slides_pdf.py    # Builds docs/submission/G31_SleepGuardian_Slides.pdf
├── docs/
│   ├── submission/            # Final deliverables ready for MyCourseVille submission
│   │   ├── G31_SleepGuardian_Final_Report.pdf
│   │   ├── G31_SleepGuardian_Slides.pdf
│   │   ├── FINAL_REPORT.md
│   │   ├── PRESENTATION_AND_DEMO_GUIDE.md
│   │   └── html/              # Generated HTML sources for PDF rendering
│   ├── guides/                # Hardware wiring, box assembly & setup guides
│   │   ├── BOX_ASSEMBLY_GUIDE.md
│   │   ├── HANDOFF_GUIDE_KEO.md
│   │   ├── SleepGuardian_Enclosure_Requirements.md
│   │   └── SleepGuardian_Implementation_Guide.md
│   ├── metrics/               # Quantitative benchmark logs & summary report
│   ├── assets/                # 3D renders, hardware photos, dashboard captures & team photos
│   ├── checkpoint/            # 20 Nov checkpoint video & archive
│   └── reference/             # Official course brief & team proposal PDFs
└── gateway/                   # Legacy Python/SQLite/Docker gateway reference (optional)
```

---

## Quick Start

### 1. Firmware (Dual ESP32-S3 — PlatformIO)
```bash
cp firmware/include/secrets.h.example firmware/include/secrets.h
# Edit firmware/include/secrets.h (STA Wi-Fi 2.4 GHz, ThingSpeak TLS, Discord Bot — gitignored!)

cd firmware
pio run -e node -t upload       # Flash ESP32-S3 #1 (Bedside Sensor Node)
pio run -e gateway -t upload    # Flash ESP32-S3 #2 (Standalone Gateway)
```

### 2. Dashboards & 3D Digital Twin
- **Embedded ESP32 Web UI (zero setup):** `http://<GATEWAY_IP>/` and `http://<GATEWAY_IP>/3d` (or offline SoftAP `SleepGuardian-GW` → `http://192.168.4.1/`)
- **Next.js 16 + Three.js 3D Dashboard:**
  ```bash
  cd dashboard && npm install
  DATA_SOURCE=gateway GATEWAY_URL=http://<GATEWAY_IP> npm run dev   # http://localhost:3000
  ```

### 3. Live Hardware Benchmark (3-Node Scalability + E4/E5/M2)
```bash
python3 scripts/run_benchmark.py --gw <GATEWAY_IP>
```

> **Security Hygiene (E5):** All credentials (`firmware/include/secrets.h`, `.env*`, `*.PRIVATE.md`) are excluded via `.gitignore` and never committed to Git.

---

## Team Members (Group G31 — `PutterLove67`)

| Student ID | Name | Role |
| :--- | :--- | :--- |
| **6833211521** | นายภัทรดนัย อัคราช | Project Manager & Test Lead |
| **6833028021** | นายจิรณินท์ พิริยะวัฒน์ | Embedded Hardware Assembly & Wiring |
| **6833072621** | นายณภัทร ศรวิชัย | System Architect, Circuit Blueprint & On-Device ML |
| **6833249421** | นายศรวัสย์ ศรีสาคร | Enclosure, Mechanical Integration & 3D Modeling |
