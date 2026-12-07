# Contribution — 6833072621 นายณภัทร ศรวิชัย

**หน้าที่:** เชื่อมต่อวงจรไฟฟ้า · วางแผน Blueprint และแนวทางการดำเนินงาน · พัฒนา Machine Learning · ทดสอบและประเมินผลในสถานการณ์จริง

| # | หัวข้อ | ไฟล์ |
|---|---|---|
| 1 | การเชื่อมต่อวงจรไฟฟ้า (pin map, wiring diagram) | [01_WIRING.md](01_WIRING.md) |
| 2 | Blueprint ระบบ + แผนการดำเนินงาน (Gantt) | [02_BLUEPRINT_AND_PLAN.md](02_BLUEPRINT_AND_PLAN.md) |
| 3 | Machine Learning (pipeline, ผลทดสอบ, กราฟ) | [03_MACHINE_LEARNING.md](03_MACHINE_LEARNING.md) |
| 4 | ทดสอบและประเมินผลระบบ (กราฟ benchmark) | [04_TESTING_AND_EVALUATION.md](04_TESTING_AND_EVALUATION.md) |
| — | รูปกราฟทั้งหมด (สร้างจาก `make_charts.py`) | [images/](images/) |
| — | สรุปแบบ text | [SUMMARY.txt](SUMMARY.txt) |

![blueprint](images/blueprint.png)

```mermaid
mindmap
  root((นายณภัทร<br/>6833072621))
    วงจรไฟฟ้า
      Sensor Node ESP32-S3 #1
      Gateway ESP32-S3 #2
      Pin conflict GPIO4
    Blueprint & แผนงาน
      2-box architecture
      Privacy by Design
      Phase plan
    Machine Learning
      20 features
      MLP 20-24-3
      Export C header
    ทดสอบ/ประเมินผล
      Latency
      Packet loss
      Fault tolerance
      Actuator timing
```

> ตัวเลขทุกตัวในโฟลเดอร์นี้มาจาก `ml/benchmark_report.*` และ `docs/metrics/benchmark_results.json` ใน repo
