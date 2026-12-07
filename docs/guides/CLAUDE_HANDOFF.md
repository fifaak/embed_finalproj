# Claude Handoff — SleepGuardian (Team G31 · CEDT Embedded Systems 2026)

> **Purpose:** Complete context handoff for continuing **presentation slide polish**, **3–5 minute demo video production**, and **final pre-submission checks** in Claude / Claude Code without losing any technical, design, or rubric accuracy.  
> **Repo:** `https://github.com/fifaak/embed_finalproj` (branch `main`, latest synced commit `3d7bbdc`)  
> **Deadline:** **Tuesday 8 Dec 2026, 23:59** (grace period Wed 9 Dec 06:00)  
> **Security Rule (STRICT):** Zero secrets in Git. Never commit `firmware/include/secrets.h`, `.env*`, or `docs/guides/*.PRIVATE.md` (all gitignored).

---

## 1. Project & Team Identity

- **Project Name:** **SleepGuardian** — Privacy-First, Zero-Docker Dormitory Noise & Air-Quality Monitoring System with Closed-Loop Physical Actuation
- **Course:** `2110366` CEDT Embedded Systems Final Project 2026, Chulalongkorn University
- **Team:** **Group G31 (`putterlovemom2`)**

| Student ID | Full Name (Thai) | Role |
|---|---|---|
| `6833211521` | **นายภัทรดนัย อัคราช** | Project Manager & Test Lead |
| `6833028021` | **นายจิรณินท์ พิริยะวัฒน์** | Embedded Hardware Assembly & Wiring |
| `6833072621` | **นายณภัทร ศรวิชัย** | System Architect, Circuit Blueprint & On-Device ML |
| `6833249421` | **นายศรวัสย์ ศรีสาคร** | Enclosure, Mechanical Integration & 3D Modeling |

---

## 2. Ground-Truth Hardware & Firmware Architecture

> **CRITICAL — Do NOT revert to legacy designs!**  
> The deployed system is **100% Zero-Docker Dual ESP32-S3**. Do **NOT** mention Raspberry Pi 5, Telegram Bot, or PCA9685 as the active SG90 driver.

### Board 1 — Sensor Node (`fw=3.0.1-esp32-node`, MAC `14:c1:9f:50:a4:68`)
- **MCU:** ESP32-S3 DevKitC-1 (N16R8, 8 MB PSRAM, Dual-Core FreeRTOS)
- **Audio & Edge AI:** `INMP441` I²S digital mic (`SCK=GPIO 6`, `WS=GPIO 4`, `SD=GPIO 5`, 16 kHz PCM, 160 ms RAM frame) running `sg-mlp24-esc50-v1` on-MCU, followed by immediate `memset()` RAM wipe (**0 Bytes raw audio stored or transmitted**)
- **I²C Sensor Bus (`SDA=GPIO 2`, `SCL=GPIO 1`):**
  - `MPU-6050` (`0x69`, AD0 pulled high) — 3-axis bed motion / vibration
  - `MAX30102` (`0x57`) — optical HR / SpO₂ module
  - `DS3231` (`0x68`) + `AT24C32` (`0x56`) — RTC & NV EEPROM
- **Hardware Privacy & Status:**
  - `KY-004` Hardware Mute Button (`GPIO 15`, FALLING ISR `<1 ms` → cuts I²S capture, turns LED red, publishes `MUTED`)
  - `KY-016` RGB LED (`GPIO 11/12/13`, LEDC)
  - Optional `HLK-LD2410C` mmWave radar (`UART1 RX=18, TX=21, OUT=10`)

### Board 2 — Standalone Gateway (`fw=3.0.0-esp32-gateway`, MAC `ec:d6:1b:3f:08:4c`)
- **Networking (`WIFI_AP_STA`):**
  - Local SoftAP: `SleepGuardian-GW` (`192.168.4.1`) — **100% offline-capable fallback**
  - Upstream STA Wi-Fi: connects to mobile hotspot/router for cloud telemetry
- **Embedded Services:**
  - `PicoMQTT::Server` on TCP `:1883` (MQTT QoS 1 + explicit ACK, node allowlist, `raw_audio` privacy rejection, sequence deduplication)
  - Embedded HTTP REST API & gzipped Web SPA (`/` and `/3d`) on `:80`
  - Optional external Next.js + Three.js 3D Dashboard (`dashboard/`, runs on `:3000` pointing at Gateway via `DATA_SOURCE=gateway GATEWAY_URL=http://<GW_IP>`)
- **Environment I²C Bus (`SDA=GPIO 8`, `SCL=GPIO 9`):**
  - Pre-boot **9-Clock Stuck-LOW I²C Recovery** before `Wire.begin()`
  - `AHT21` (`0x38`) — live verified `25.75°C, 68.6% RH`
  - `ENS160` (`0x53`) — live verified `517 ppm eCO₂, 81 ppb TVOC, AQI 2`
- **Closed-Loop Actuators:**
  - **SG90 Servo Flag on `GPIO 2`** — Direct LEDC PWM (`Ch 6, Timer 3, 50 Hz`), rotates `0° ↔ 70°`, **600 ms PWM cut/release** to eliminate jitter & overheating; powered from **dedicated 5V rail (9V DC → 5V regulator)** with **Common GND** to ESP32-S3
  - Active Buzzer (`GPIO 1`), RGB LED (`GPIO 4/5/6`)
- **Cloud & Alerting (CA-Verified TLS):**
  - **ThingSpeak MQTT/TLS (`:8883`, Channel `3599802`)** — structured metrics only
  - **Discord HTTPS Webhook (`:443`)** — instant alert cards (when confirmed disturbance persists `≥20/30 s` or `eCO₂ > 1,200 ppm`)

---

## 3. Verified Real Measured Numbers (Source of Truth)

All numbers below come directly from live hardware benchmarks in `docs/metrics/benchmark_results.json` and `ml/benchmark_report.json`. **Never invent or alter these numbers.**

### System & Reliability Benchmarks (`docs/metrics/benchmark_results.json`)
| Metric | Real Measured Value | Target / Note |
|---|---|---|
| GW Commit-to-ACK (`node-01`, `n=71`) | **p50 `3.45 ms` · p95 `3.72 ms`** | Target `<50 ms` |
| 3-Node Concurrent @ 20 Hz (`node-01` + 2 sim) | **`60 / 60` ACKs (`0.0%` loss)** in `5.644 s` | RTT p50 `68.23 ms`, p95 `268.52 ms`, max `580.52 ms` |
| E4 Duplicate Rejection | **`10 / 10` (`100%`)** | Zero duplicate state updates |
| E4 Out-of-Order Sequence (`seq 32 → 31`) | **PASS** | Handled without crash/corruption |
| E4 Offline Backlog Replay (`20` pkts) | **`20 / 20` (`100%`)** in `1.98 s` | p50 `37.99 ms`, p95 `284.0 ms` |
| SG90 Flag Cycle (`GPIO 2`, `n=4`) | **`958.13 ± 269.10 ms`** | Includes `600 ms` anti-jitter PWM release |
| HTTP `/api/dashboard` (`13.0 KB` JSON, `n=10`) | **`430.43 ± 285.93 ms`** | p50 `332.5 ms` |
| Gateway Resource Headroom | **RAM `14.3%` · Flash `33.5%` (1.12 MB) · PSRAM free `8,196 KB`** | Huge multi-node headroom |
| Prototype BOM Cost | **~฿1,850 – ฿2,400** | 2–3× cheaper than commercial competitors (฿2,600–฿5,500) |

### On-Device TinyML Model (`ml/benchmark_report.json`)
- **Model ID:** `sg-mlp24-esc50-v1`
- **Dataset:** **100% Real ESC-50 Audio** (569 real audio clips mapped to 3 dormitory classes: `ambient`, `snore`, `talking_alarm`)
- **Validation:** 5-Fold Cross-Validation; reported metrics are strictly from unseen **Fold 5 Holdout (`n=114`)**: `ambient=40`, `snore=35`, `talking_alarm=39`
- **Architecture:** `16 kHz PCM (160 ms)` → `20-D DSP Features (14 log-Goertzel bands + 6 time/spectral DSP)` → `Dense(24, ReLU)` (504 params) → `Softmax(3)` (75 params) = **579 float32 parameters (≈ 2.3 KB Flash)** → `memset(0)` RAM wipe
- **Performance (Fold 5):**
  - **Accuracy:** **`71.9%`** (2.16× higher than 33.3% random baseline)
  - **Macro-F1:** **`0.719`**
  - **Per-Class Confusion Matrix (`[[25, 8, 7], [4, 30, 1], [8, 4, 27]]`):**
    - `snore`: Recall **86%**, Precision 71%, F1 **78%**
    - `talking_alarm`: Precision **77%**, Recall 69%, F1 **73%**
    - `ambient`: Precision 68%, Recall 62%, F1 **65%**

---

## 4. Current Submission Status vs. 70-Point Rubric

Reference brief: `docs/reference/CEDT_Final_Project_2026_Brief.pdf`

| Rubric Section | Weight | Status | Primary Deliverable |
|---|---:|---|---|
| **I. Problem & Value** | 5 | Done | Slides 1–2, Report Sec 1 |
| **II. Architecture & Scalability** | 5 | Done | Slides 3–4, Report Sec 2 |
| **II'. Embedded Depth (E1–E8)** | 10 | Done | Slides 6–7, Report Sec 3 |
| **III. Implementation & Robustness** | 20 | Done | Slides 5, 8, 10, 12 + live boards |
| **IV. Testing & Quantitative Analysis** | 10 | Done | Slides 10–11, `benchmark_results.json`, 4 Matplotlib plots |
| **V. Presentation & Live Demo** | 10 | Ready to rehearse | `docs/submission/G31_SleepGuardian_Slides.pdf` (12 slides) + `PRESENTATION_AND_DEMO_GUIDE.md` |
| **VI. Final Report (≤10 pages)** | 6 | Done | `docs/submission/G31_SleepGuardian_Final_Report.pdf` (8 pages total: 1 cover + 6 body + refs) |
| **VI. Demo Video (3–5 min)** | 4 | **TODO (Tomorrow)** | Needs filming & editing — see Section 7 below |
| **M8 Git Contributions (Pass/Fail −2 pts)** | — | **ACTION NEEDED** | Verify all 4 members have ≥1 commit in `git shortlog -sne` |

---

## 5. Slide Design System & Build Pipeline (For Slide Edits)

The 12-slide presentation (`docs/submission/G31_SleepGuardian_Slides.pdf`) has already been redesigned in a **Swiss-Minimalist Editorial** style requested by the user. **Keep this exact visual discipline** if editing or converting to PPTX/Keynote/Canva:

- **Canvas:** Pure white `#FFFFFF` (`13.333in × 7.5in` 16:9), generous whitespace (`≥35%`), **zero heavy bordered cards**, **zero prose paragraphs**.
- **Color Palette (Strict Restraint):**
  - Primary Accent: `#2563EB` (SleepGuardian Indigo-Blue)
  - Charcoal Ink: `#18181B`
  - Muted Secondary: `#71717A`
  - Hairline Dividers: `#E4E4E7` / `#F4F4F5`
  - Semantic accents ONLY where meaningful (`#DC2626` for Failure/Problem, `#059669` for `PASS ✓`)
- **Persistent Top Progress Bar (Slides 2–12):** 6 equal-width section tracks (`โจทย์ & เป้าหมาย` | `สถาปัตยกรรม` | `ฮาร์ดแวร์ & Embedded` | `TinyML & Logic` | `ระบบจริง & Demo` | `ผลทดสอบ & สรุป`) + top-right SleepGuardian shield mark & page number.
- **Diagrams:** Borderless monochrome thin-stroke vector icons (`#2563EB`) floating on white with delicate curved Bezier connectors (`#CBD5E1`) and open hairline tech-stack strips with miniature monochrome icons at the bottom.
- **Charts:** 300-DPI Matplotlib PNGs themed identically to the white canvas (no top/right spines, single `#2563EB` highlight, muted gray competitors).

### Rebuild Commands (macOS workspace)
```bash
# 1. Regenerate 4 Matplotlib 300-DPI real-data charts (uses macOS Thonburi.ttc)
#    Note: avoid Unicode '→' and '₂' in Matplotlib strings (use '-to-' and 'CO2/eCO2')
../.venv/bin/python scripts/generate_charts.py

# 2. Regenerate 4 borderless editorial SVGs (Slide 2, 3, 6, 7)
../.venv/bin/python scripts/generate_editorial_diagrams.py

# 3. Rebuild 12-slide PDF via Headless Chrome
../.venv/bin/python scripts/build_slides_pdf.py
# Output: docs/submission/G31_SleepGuardian_Slides.pdf
# HTML intermediate: docs/submission/html/G31_SleepGuardian_Slides.html
```

---

## 6. Key Files & Asset Catalog

### Submission Documents (`docs/submission/`)
- `G31_SleepGuardian_Slides.pdf` — 12-slide Swiss-editorial deck (latest, verified visually page-by-page)
- `G31_SleepGuardian_Final_Report.pdf` — 8-page final report (within ≤10 page limit)
- `FINAL_REPORT.md` — Markdown source of the report
- `PRESENTATION_AND_DEMO_GUIDE.md` — 10-minute speaker script, timing breakdown, live demo checklist & Q&A bank

### Visual Assets (`docs/assets/` — Full catalog in `docs/assets/README.md`)
- **Brand (`docs/assets/brand/`):** `sleepguardian_logo.svg`, `sleepguardian_logo_512.png`, `sleepguardian_wordmark_light/dark.svg/.png`
- **Editorial SVGs (`docs/assets/charts/`):**
  - `diagram_problem_editorial.svg` (Slide 2)
  - `diagram_arch_editorial.svg` (Slide 3)
  - `diagram_embedded_editorial.svg` (Slide 6)
  - `diagram_ml_logic_editorial.svg` (Slide 7)
- **Matplotlib 300-DPI Charts (`docs/assets/charts/`):**
  - `mpl_latency_distribution.png`
  - `mpl_reliability_and_resources.png`
  - `mpl_cost_comparison.png`
  - `mpl_ai_performance.png`
- **3D Bedroom Renders (`docs/assets/`):**
  - `3d_dorm_overview.jpg`, `3d_dorm_dataflow.jpg`, `3d_node_xray.jpg`, `3d_gateway_xray.jpg`
- **Hardware & Team Photos (`docs/assets/`):**
  - `hw_node_breadboard.jpg`, `hw_gateway_board.jpg`, `hw_gateway_debug.jpg`, `hw_enclosure_bench.jpg`
  - `team_firmware_session.jpg`, `team_hardware_wiring.jpg`, `team_pm_planning.jpg`, `team_bench_integration.jpg`, `team_bench_integration_2.jpg`
- **Dashboard Captures (`docs/assets/`):**
  - `dash_embedded_live.jpg` (Room Overview live UI)
  - `dash_healthcheck.jpg` (Devices Healthcheck — **Note:** cropped at `2.92in` height in Slide 8 so only green `ok` rows are shown; replace with a fresh live screenshot when Board 2 AHT21/ENS160 is powered on if desired!)

### Hardware / Setup Guides (`docs/guides/`)
- `BOX_ASSEMBLY_GUIDE.md` — Enclosure & chopstick SG90 flag physical assembly
- `HANDOFF_GUIDE_KEO.md` — Full teammate assembly, Wi-Fi/PC setup, and 3–5 min video guide (secret-free)
- `HANDOFF_GUIDE_KEO.PRIVATE.md` / `SETUP_AND_BOX_KEO.PRIVATE.md` — Local gitignored copies with real ThingSpeak/Discord credentials (**do NOT commit**)

---

## 7. Next Tasks for Claude (Tomorrow's Session)

### Task A — 3–5 Minute Demo Video (4 pts — Highest Priority Remaining)
Suggested 4-minute structure (keep strictly between **3:00 and 5:00**):
1. **0:00 – 0:35 · Hook & Problem:** Dorm sleep disruption (snoring/talking/alarms + stale air eCO₂ >1,000 ppm) + why existing cloud devices invade privacy or cost ฿5,000+. Show `3d_dorm_overview.jpg` + finished black enclosure box.
2. **0:35 – 1:15 · Architecture & Hardware Walkthrough:** Quick cut across Board 1 (`INMP441`, `I²C`, `KY-004`) and Board 2 (`AHT21/ENS160`, `SG90 GPIO 2`, 9V→5V rail). Highlight **Zero-Docker Dual ESP32-S3** + **On-MCU TinyML 2.3 KB (0 B raw audio)**.
3. **1:15 – 2:45 · Live Hardware Proof (Hero Section):**
   - Live telemetry streaming on `:80` and Next.js 3D `:3000` (AHT21/ENS160 + real-time audio class).
   - Press **`KY-004` Mute Button** → show instant `<1 ms` ISR cut, red LED, `MUTED` badge on UI.
   - Trigger **SG90 Physical Flag** (`0° ↔ 70°` + Buzzer) via policy / `POST /api/flag`, showing zero jitter after `600 ms` PWM cut.
   - Show **Discord Alert notification** + **ThingSpeak TLS graph** updating live.
   - Optional quick clip: unplug Wi-Fi / show SoftAP `192.168.4.1` offline operation & backlog replay.
4. **2:45 – 3:35 · Quantitative Proof & AI Benchmark:** Flash Slide 7 (`71.9%` ESC-50 Fold 5 real audio) + Slide 11 Matplotlib charts (`3.45 ms` ACK p50, `60/60 0% loss`, `14.3% RAM`, `~฿2,400` BOM).
5. **3:35 – 4:00 · Team G31 Wrap-Up:** 4 members + roles + GitHub QR/URL.

*Claude can help write the exact Thai voiceover script (timed per second), generate SRT captions, create clean title cards / motion callouts matching the `#FFFFFF` + `#2563EB` Swiss design system, or assemble video overlay graphics.*

### Task B — Optional Slide Refinements
- If the team captures a **new photo of the finished assembled enclosure box with the SG90 chopstick flag mounted** and a **fresh live screenshot of `/devices` showing green `AHT21` + `ENS160`**, swap them into Slide 5 (`hw_gateway_board.jpg`) and Slide 8 (`dash_healthcheck.jpg`) and re-run `scripts/build_slides_pdf.py`.
- If exporting to PowerPoint/Google Slides, keep the exact 12-slide structure and reuse the SVG/PNG assets in `docs/assets/charts/`.

### Task C — Mandatory Pre-Submission Checklist
- [ ] **M8 Git Contributors (−2 pts penalty if missed):** Run `git shortlog -sne` and ensure **all 4 team members** have at least 1 commit on `main` (teammates can commit enclosure photos or wiring logs via GitHub Web UI if needed).
- [ ] **Zero Secrets Check:** Run `git status` and verify no `secrets.h`, `.env*`, or `*.PRIVATE.md` files are tracked (`git ls-files | grep -iE 'secret|private|\.env'`).
- [ ] **Verify Submission Files:**
  - Report PDF (`≤10` pages): `docs/submission/G31_SleepGuardian_Final_Report.pdf`
  - Slides PDF (12 pages): `docs/submission/G31_SleepGuardian_Slides.pdf`
  - Video link/file (`3–5` min)
  - Public/shared GitHub repo URL: `https://github.com/fifaak/embed_finalproj`
