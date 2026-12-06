# SleepGuardian G31 — Submission & Media Assets Catalog

รวมไฟล์กราฟิก โลโก้ กราฟสถิติวัดจริง ภาพจำลอง 3 มิติ รูปฮาร์ดแวร์ และรูปทีมทั้งหมดสำหรับทำ **สไลด์พรีเซนต์**, **รายงาน PDF**, และ **คลิป Demo 3–5 นาที** (พร้อมใช้ได้ทันทีทั้งใน Claude, Canva, Figma, Keynote, PowerPoint และ CapCut)

---

## Brand Colors (โทนสีหลักของโปรเจกต์)
| บทบาท | Hex | การใช้งาน |
| :--- | :--- | :--- |
| **Deep Navy** | `#0f172a` | พื้นหลังปก / สไลด์โหมดมืด / ข้อความหลัก |
| **Primary Blue** | `#1d4ed8` / `#2563eb` | Board 1 (Sensor Node) / ไฮไลต์หลัก |
| **Indigo Accent** | `#4f46e5` | Discord / แบรนด์ SleepGuardian |
| **Emerald Green** | `#059669` | Board 2 (Gateway) / สถานะผ่าน / 0% Loss |
| **Signal Orange** | `#ea580c` | แอคชูเอเตอร์ SG90 / การแจ้งเตือน / AI |

---

## 1. โลโก้และ Wordmark (`docs/assets/brand/`)
| ไฟล์ | รูปแบบ | คำอธิบาย |
| :--- | :--- | :--- |
| `brand/sleepguardian_logo.svg` | Vector SVG | โลโก้โล่ + พระจันทร์เสี้ยว + คลื่นเสียง (ขยายไม่แตก) |
| `brand/sleepguardian_logo_512.png` | PNG พื้นใส (512×512) | โลโก้พื้นโปร่งแสงสำหรับวางบนสไลด์/วิดีโอ/ปกคลิป |
| `brand/sleepguardian_wordmark_light.svg` / `.png` | SVG & PNG พื้นใส | โลโก้ + ชื่อ `SleepGuardian` สำหรับพื้นหลังสว่าง |
| `brand/sleepguardian_wordmark_dark.svg` / `.png` | SVG & PNG พื้นใส | โลโก้ + ชื่อ `SleepGuardian` สำหรับพื้นหลังมืด / Lower-third คลิป |

---

## 2. กราฟผลวัดจริงและแผนภาพสถาปัตยกรรม (`docs/assets/charts/`)
| ไฟล์ | รูปแบบ | คำอธิบาย |
| :--- | :--- | :--- |
| `charts/diagram_architecture_th.svg` / `.png` | SVG & 2x PNG | แผนภาพสถาปัตยกรรม Dual ESP32-S3 ไร้ Docker ภาษาไทย (Node → Gateway → SG90/Dashboard/Cloud TLS) |
| `charts/diagram_ai_model_arch.svg` / `.png` | SVG & 2x PNG | แผนภาพสถาปัตยกรรมโมเดล Audio AI บน MCU (`INMP441 → 20-D DSP/Goertzel → MLP 20→24→3 → Policy`) |
| `charts/diagram_embedded_depth.svg` / `.png` | SVG & 2x PNG | แผนภาพ Flow 6 ระบบ Embedded Depth (`E1 FreeRTOS`, `E2 ISR`, `E4 ACK/Ring`, `E5 TLS`, `E7 AI`, `E8 I²C 9-Clock`) |
| `charts/diagram_business_logic.svg` / `.png` | SVG & 2x PNG | แผนภาพ Closed-Loop Business Logic State Machine (`ambient / snore / talking_alarm` → SG90/Discord) |
| `charts/chart_latency_and_resources.svg` / `.png` | SVG & 2x PNG | กราฟ Whisker ความหน่วงจริง (Min/p50/p95/Max) + แท่งอัตราความสำเร็จ E4/AI + โดนัทหน่วยความจำ ESP32-S3 |
| `charts/chart_cost_comparison.svg` / `.png` | SVG & 2x PNG | กราฟแท่งเปรียบเทียบต้นทุน (~฿2,400) และฟีเจอร์เทียบคู่แข่งเชิงพาณิชย์ 4 รุ่น |
| `charts/confusion_matrix_real_benchmark.png` | PNG | Confusion Matrix บนชุดเสียงจริง ESC-50 Fold 5 (n=114, Acc 71.9%, Macro-F1 0.719) |
| `charts/mpl_latency_distribution.png` | Matplotlib 300 DPI | กราฟ Matplotlib แสดงช่วงความหน่วงจริง (Min/p50/Mean/p95/Max) จาก `benchmark_results.json` |
| `charts/mpl_reliability_and_resources.png` | Matplotlib 300 DPI | กราฟ Matplotlib อัตราความสำเร็จ E4/AI + Donut การใช้ RAM/Flash/PSRAM บน ESP32-S3 |
| `charts/mpl_cost_comparison.png` | Matplotlib 300 DPI | กราฟแท่ง Matplotlib เปรียบเทียบต้นทุนและฟีเจอร์เทียบคู่แข่ง 4 รุ่น |
| `charts/mpl_ai_performance.png` | Matplotlib 300 DPI | กราฟ Matplotlib 2 พาเนล: Confusion Matrix + Grouped Bar Precision/Recall/F1 รายคลาส |

---

## 3. แบบจำลอง 3 มิติห้องนอนจริง (`3d_*.jpg`)
| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| `3d_dorm_overview.jpg` | ภาพรวมห้องนอนหอพัก 3 มิติ (Box 1 หัวเตียง · Box 2 โต๊ะทำงาน · โน้ตบุ๊ก Dashboard · มือถือ) |
| `3d_dorm_dataflow.jpg` | เส้นทางข้อมูล 3 มิติในห้องนอน (MQTT SoftAP + ACK, ThingSpeak TLS, Discord HTTPS, ธง 70°) |
| `3d_node_xray.jpg` | มุมมอง X-ray ภายในกล่อง Box 1 (ESP32-S3, INMP441, KY-004 Mute, KY-016 RGB, MPU-6050, DS3231, LD2410C) |
| `3d_gateway_xray.jpg` | มุมมอง X-ray ภายในกล่อง Box 2 (ESP32-S3, ENS160+AHT21, ธง SG90 ยก 70° GPIO 2, DC 5V Rail, BH1750) |

---

## 4. โมดูลฮาร์ดแวร์และบอร์ดจริง (`mod_*.png/jpg`, `hw_*.jpg`)
| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| `mod_esp32s3.png` | ภาพโมดูล ESP32-S3-DevKitC-1 พื้นใส/คมชัด |
| `mod_sg90.jpg` | ภาพโมดูลเซอร์โว SG90 Micro Servo (M2) |
| `mod_mpu6050.jpg` | ภาพโมดูลเซ็นเซอร์ MPU-6050 6-Axis IMU |
| `hw_node_breadboard.jpg` | ภาพต่อวงจรจริง Board 1 (Sensor Node) |
| `hw_gateway_board.jpg` | ภาพต่อวงจรจริง Board 2 (Gateway + Expansion + SG90 + ถ่าน 9V) |
| `hw_gateway_debug.jpg` | ภาพมุมกว้างบอร์ดขยาย ESP32-S3 #2 และถ่าน 9V ระหว่างทดสอบ |
| `hw_enclosure_bench.jpg` | ภาพกล่อง 3D สีดำ โต๊ะประกอบจริง และมัลติมิเตอร์วัดไฟ |

---

## 5. หน้าจอแดชบอร์ดจริง (`dash_*.jpg`)
| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| `dash_embedded_live.jpg` | แดชบอร์ดฝังตัวสดบน ESP32-S3 Gateway (`:80`) แสดง Data Pipeline, AI, กราฟ dBFS และปุ่มยกธง |
| `dash_healthcheck.jpg` | หน้า Hardware Healthcheck แสดงสถานะโมดูล Box 1 + Box 2, ขา I²C/GPIO และสถานะ Cloud TLS |

---

## 6. ภาพการทำงานร่วมกันของทีม G31 (`team_*.jpg`)
| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| `team_pm_planning.jpg` | วางแผนโครงการ จัดลำดับงาน และตรวจแผนทดสอบ |
| `team_hardware_wiring.jpg` | ต่อวงจรเซ็นเซอร์และประกอบบอร์ด Sensor Node |
| `team_firmware_session.jpg` | พัฒนาเฟิร์มแวร์ ดีบักโค้ด และเตรียมชุด SG90 |
| `team_bench_integration.jpg` | ทดสอบบูรณาการบอร์ดคู่ วัดไฟด้วยมัลติมิเตอร์ และกล่อง 3D (มุมที่ 1) |
| `team_bench_integration_2.jpg` | ทดสอบบูรณาการบอร์ดคู่ร่วมกันทั้งทีม (มุมที่ 2) |
