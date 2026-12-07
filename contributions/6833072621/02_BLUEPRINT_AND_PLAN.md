# 2. Blueprint ระบบ และแผนการดำเนินงาน

## System blueprint

```mermaid
flowchart LR
  S["Sensors<br/>INMP441 · mmWave · IMU"] --> N["Sensor Node<br/>On-MCU AI<br/>memset ล้างเสียงดิบ"]
  N -- "MQTT Commit-before-ACK (E4)" --> G["Gateway<br/>ENS160/AHT21<br/>SG90 flag"]
  G --> W["Web + 3D Digital Twin /3d"]
  G -- "TLS :8883" --> TS[ThingSpeak]
  G -- "TLS :443" --> DC[Discord alert]
```

![blueprint](images/blueprint.png)

## หลักการออกแบบ

| หลักการ | เหตุผล |
|---|---|
| แยก 2 กล่อง (Node / Gateway) | แยกงาน sensing ออกจากงานเครือข่ายและ cloud |
| Privacy by Design | เสียงดิบไม่ออกนอกบอร์ด ส่งเฉพาะผลจำแนก |
| Offline-first alert | servo แจ้งเตือนได้แม้ไม่มีอินเทอร์เน็ต |
| Commit-before-ACK | ข้อมูลไม่หายเมื่อเน็ตหลุด (dedup + backlog replay) |

## แผนการดำเนินงาน (Gantt)

![gantt](images/plan_gantt.png)

```mermaid
gantt
  title SleepGuardian — Work Plan
  dateFormat YYYY-MM-DD
  axisFormat %d %b
  section วางแผน
  Blueprint & architecture      :a1, 2026-11-03, 5d
  เลือกอุปกรณ์ + pin map         :a2, after a1, 3d
  section Hardware
  ต่อวงจร Sensor Node            :b1, 2026-11-10, 5d
  ต่อวงจร Gateway                :b2, 2026-11-12, 5d
  section ML
  Feature design + dataset      :c1, 2026-11-10, 5d
  Train MLP + export C header   :c2, after c1, 5d
  section Milestone
  Checkpoint                    :milestone, m1, 2026-11-20, 0d
  section Integration
  MQTT + Gateway cloud          :d1, 2026-11-21, 7d
  section ทดสอบ
  Benchmark + ประเมินผล          :e1, 2026-11-28, 7d
  Report / Slides / Video       :e2, 2026-12-03, 4d
  Final submission              :milestone, m2, 2026-12-07, 0d
```

> Checkpoint 20 Nov และส่งงาน 7 Dec เป็นวันจริง ช่วงอื่นเป็นแผนงานโดยประมาณ

## เป้าหมายที่ตั้งไว้สำหรับวัดผล

| เป้า | เกณฑ์ | ผล |
|---|---|---|
| ML accuracy | ≥ 70% | 71.9% ✅ |
| Packet loss (3 node @ 20 Hz) | 0% | 0.0% ✅ |
| Duplicate dropped | 100% | 10/10 ✅ |
| Backlog replay | 100% | 20/20 ✅ |
