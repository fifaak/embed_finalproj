# SleepGuardian G31 — Documentation Index

ศูนย์รวมเอกสารทั้งหมดของโครงงาน **SleepGuardian (กลุ่ม G31 — `putterlovemom2`)** รายวิชา 2110366 / CEDT Embedded Systems Final Project 2026 จุฬาลงกรณ์มหาวิทยาลัย

---

## 1. ไฟล์พร้อมส่ง (`docs/submission/`)
| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| [`submission/G31_SleepGuardian_Final_Report.pdf`](submission/G31_SleepGuardian_Final_Report.pdf) | **รายงานฉบับสมบูรณ์ (PDF 8 หน้า — เนื้อหา 6 หน้า ≤ 10 หน้า)** ภาษาไทยหลัก พร้อมรูป 3D, กราฟผลวัดจริง, แดชบอร์ด และรูปทีม |
| [`submission/G31_SleepGuardian_Slides.pdf`](submission/G31_SleepGuardian_Slides.pdf) | **สไลด์พรีเซนต์ 10 นาที (PDF 16:9, 12 สไลด์เรียงตามเกณฑ์ 70 คะแนน)** ภาษาไทยหลัก ครบทั้ง 3D ห้องนอน, JSON Contract, Confusion Matrix, Test Plan, กราฟ Benchmark และรูปทีม |
| [`submission/FINAL_REPORT.md`](submission/FINAL_REPORT.md) | ต้นฉบับ Markdown ของรายงานฉบับสมบูรณ์ (ใช้เรนเดอร์ PDF ด้วย `scripts/build_report_pdf.py`) |
| [`submission/PRESENTATION_AND_DEMO_GUIDE.md`](submission/PRESENTATION_AND_DEMO_GUIDE.md) | สคริปต์แบ่งเวลาพูด 10 นาที (12 สไลด์, 4 คน) + คู่มือ Live Demo 5 ขั้นตอน + สคริปต์คลิป 3–5 นาที + เตรียมตอบ Q&A รายคน |
| [`submission/html/`](submission/html/) | ไฟล์ HTML ต้นทางที่สคริปต์สร้างขึ้นก่อนแปลงเป็น PDF |

---

## 2. คู่มือประกอบกล่องและส่งต่องาน (`docs/guides/`)
| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| [`guides/BOX_ASSEMBLY_GUIDE.md`](guides/BOX_ASSEMBLY_GUIDE.md) | คู่มือประกอบบอร์ดลงกล่อง 3D ทั้ง 2 ใบ + วิธีทำ/ติดธงตะเกียบ SG90 + เช็กลิสต์ความปลอดภัย (M7) |
| [`guides/HANDOFF_GUIDE_KEO.md`](guides/HANDOFF_GUIDE_KEO.md) | คู่มือครบชุดสำหรับประกอบกล่อง, Setup 2 บอร์ดบนคอม/Wi-Fi ใหม่ และบรีฟถ่ายคลิป Demo 3–5 นาที *(ฉบับปลอดคีย์บน Git)* |
| [`guides/SleepGuardian_Enclosure_Requirements.md`](guides/SleepGuardian_Enclosure_Requirements.md) | ข้อกำหนดการออกแบบกล่องพิมพ์ 3 มิติของ Sensor Node และ Gateway |
| [`guides/SleepGuardian_Implementation_Guide.md`](guides/SleepGuardian_Implementation_Guide.md) | แผนการสร้างระบบฉบับตั้งต้น (อ้างอิงเทียบการปรับปรุงสู่ระบบจริงตามข้อ 4.4) |

---

## 3. ข้อมูลผลทดสอบจริง (`docs/metrics/`)
| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| [`metrics/BENCHMARK_REPORT.md`](metrics/BENCHMARK_REPORT.md) | สรุปผลทดสอบเชิงปริมาณจริงบน Dual ESP32-S3 (3 โหนดพร้อมกัน, E4 Dedup/Replay, SG90, HTTP) |
| [`metrics/benchmark_results.json`](metrics/benchmark_results.json) | ข้อมูลดิบ JSON ที่วัดจาก `scripts/run_benchmark.py` (6 ธ.ค. 2569) |

---

## 4. คลังรูปภาพ โลโก้ และกราฟ (`docs/assets/`)
ดูสารบัญไฟล์ภาพ โลโก้ SVG/PNG กราฟสถิติ 3D ห้องนอน และโค้ดสีแบรนด์ทั้งหมดได้ที่ [`assets/README.md`](assets/README.md)

---

## 5. เอกสารอ้างอิงและ Checkpoint (`docs/checkpoint/`, `docs/reference/`)
- [`checkpoint/`](checkpoint/) — วิดีโอ Checkpoint (20 พ.ย.), สคริปต์ภาษาไทย, ซับไตเติล, BGM และโค้ดช่วง Checkpoint
- [`reference/`](reference/) — เกณฑ์รายวิชา (`CEDT_Final_Project_2026_Brief.pdf`) และ Proposal กลุ่ม G31 (`SleepGuardian_Proposal_G31.pdf`)
