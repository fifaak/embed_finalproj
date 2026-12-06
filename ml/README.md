# SleepGuardian G31 — On-Device Audio AI (`ml/`)

ไปป์ไลน์เทรน ประเมินผล และส่งออกโมเดลจำแนกเสียงรบกวนยามวิกาล 3 คลาส (**`ambient`**, **`snore`**, **`talking_alarm`**) สำหรับรันโดยตรงบนไมโครคอนโทรลเลอร์ **ESP32-S3 Core 1 (เกณฑ์ E7)** โดยไม่ต้องส่งเสียงดิบออกนอกบอร์ด (Privacy by Design)

---

## โครงสร้างโมเดล (`sg-mlp24-esc50-v1`)
- **อินพุต:** เฟรมเสียง 1.0 วินาที @ 16 kHz mono PCM จากไมค์ `INMP441` (I²S DMA) → หลังคำนวณเสร็จล้างหน่วยความจำทันทีด้วย `memset()`
- **การสกัดคุณลักษณะ (20 มิติ):**
  - 6 time/spectral features (RMS energy, ZCR, spectral centroid, rolloff, bandwidth, peak ratio)
  - 14 log-Goertzel frequency bands (ช่วง `120–3600 Hz`)
  - ปรับสเกลด้วย `StandardScaler`
- **โครงข่ายประสาทเทียม (2-Layer MLP):** `20 → 24 (ReLU) → 3 (Softmax)`
- **ขนาดโมเดล:** **579 `float32` parameters (~2.3 KB)** — ส่งออกเป็น C header ที่ [`../firmware/include/model_weights.h`](../firmware/include/model_weights.h)

---

## ผลการประเมินบนชุดข้อมูลเสียงจริง ESC-50
- **ชุดเทรน:** 50% เสียงจริงจาก ESC-50 (Folds 1–3) + 50% เสียงสังเคราะห์จำลองสภาพห้องนอน
- **ชุดทดสอบ (Hold-out Real Audio):** **ESC-50 Fold 5**
- **ผลลัพธ์:** **71.9% Accuracy / 0.719 Macro-F1** (ผ่านเป้าหมาย ≥70%)

---

## ไฟล์ในโฟลเดอร์นี้
| ไฟล์ | คำอธิบาย |
| :--- | :--- |
| [`train_and_benchmark.py`](train_and_benchmark.py) | สคริปต์สกัดฟีเจอร์ เทรน MLP ประเมินบน ESC-50 Fold 5 และส่งออก `model_weights.h` |
| [`benchmark_report.json`](benchmark_report.json) / [`benchmark_report.txt`](benchmark_report.txt) | รายงานค่า Accuracy, Precision, Recall และ Macro-F1 จากการทดสอบจริง |
| [`confusion_matrix_real_benchmark.png`](confusion_matrix_real_benchmark.png) | ภาพ Confusion Matrix บนชุดทดสอบเสียงจริง ESC-50 Fold 5 |

> หมายเหตุ: โฟลเดอร์ชุดข้อมูลดิบ `ml/data/` ถูกกันไว้ใน `.gitignore` เพื่อไม่ให้เพิ่มขนาด Repository
