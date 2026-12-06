# SleepGuardian G31 — Automation & Benchmark Scripts (`scripts/`)

| สคริปต์ | วิธีรัน | หน้าที่ |
| :--- | :--- | :--- |
| [`run_benchmark.py`](run_benchmark.py) | `python3 scripts/run_benchmark.py --gw <GW_IP>` | สคริปต์ทดสอบฮาร์ดแวร์จริงแบบไร้แพ็กเกจเสริม (Python 3 stdlib): จำลอง `node-sim-01` & `node-sim-02` ยิง 20 Hz พร้อม `node-01` จริง (3 โหนด), ทดสอบ E4 Dedup / Out-of-Order / Backlog Replay, ทดสอบ E5 Security Reject (`node-sim-03` & `raw_audio`), ทดสอบ SG90 `GPIO 2` & HTTP `/api/dashboard` แล้วบันทึกผลลง `docs/metrics/benchmark_results.json` |
| [`generate_charts.py`](generate_charts.py) | `python3 scripts/generate_charts.py` | สร้างกราฟ Matplotlib ความละเอียด 300 DPI ทั้ง 4 ชุดโดยตรงจาก `docs/metrics/benchmark_results.json` และ `ml/benchmark_report.json` ลงใน `docs/assets/charts/mpl_*.png` |
| [`build_report_pdf.py`](build_report_pdf.py) | `python3 scripts/build_report_pdf.py` | แปลง `docs/submission/FINAL_REPORT.md` พร้อมโลโก้ SVG, รูป 3D, กราฟผลวัดจริง และรูปทีม เป็น `docs/submission/G31_SleepGuardian_Final_Report.pdf` (8 หน้า — เนื้อหา 6 หน้า ≤ 10 หน้า) |
| [`build_slides_pdf.py`](build_slides_pdf.py) | `python3 scripts/build_slides_pdf.py` | สร้างสไลด์พรีเซนต์ 16:9 ภาษาไทย 14 หน้า ที่ `docs/submission/G31_SleepGuardian_Slides.pdf` |
