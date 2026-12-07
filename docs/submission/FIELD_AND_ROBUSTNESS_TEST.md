# G31 SleepGuardian · ขั้นตอนทดสอบ Robustness และ Field Test บนบอร์ดจริง

ใช้ `scripts/field_monitor.py` (Python 3 ล้วน ไม่ต้องลงอะไรเพิ่ม) อ่าน `GET /api/dashboard` ของ gateway ทุก 5 วิ แล้วเก็บหลักฐานเป็นไฟล์ใน `docs/metrics/field_<วันเวลา>/`:
`samples.csv` (ทุก poll), `incidents.csv` (ไฟดับ/เน็ตหลุด/บอร์ดรีบูต พร้อมเวลากู้คืน), `events.csv` (alert ที่เกิด), `summary.md` + `summary.json`

เตรียม: ต่อ laptop เข้า SoftAP ของ gateway (`http://192.168.4.1`) หรือ Wi-Fi เดียวกับ STA IP ของ gateway แล้วใช้ `--url http://<sta_ip>`
ตอน gateway ดับ laptop จะหลุดจาก SoftAP ด้วย ให้ตั้ง Wi-Fi ของ gateway เป็น auto-join (macOS ต่อกลับเองเมื่อ AP กลับมา) ช่วงนั้นสคริปต์จะนับเป็น outage ซึ่งถูกต้อง

## A. Robustness (rubric ข้อ 43: "กู้คืนเองหลังไฟดับหรือ Wi-Fi หลุด") ใช้เวลา ~10 นาที

```bash
python3 scripts/field_monitor.py --period 2 --label robustness
```

ทำทีละข้อ รอให้สคริปต์พิมพ์ `INCIDENT ...` ก่อนทำข้อต่อไป และห้ามกดปุ่ม reset บนบอร์ด

| # | ทำอะไร | สิ่งที่ต้องเห็น (ผ่าน) |
|---|---|---|
| R1 | ถอดปลั๊ก **node** 30 วิ แล้วเสียบกลับ | `node_reboot` (boot_id ใหม่) และ `node_offline` กลับมา online เอง |
| R2 | ถอดปลั๊ก **gateway** 30 วิ แล้วเสียบกลับ (node เปิดค้างไว้) | `gateway_unreachable ... gateway rebooted`; node กลับ online เอง, `backlog` ขึ้นแล้วลดเป็น 0 (PSRAM replay), `seq_gaps` ไม่เพิ่ม |
| R3 | ปิด router/hotspot ที่ gateway ใช้ออกเน็ต 60 วิ แล้วเปิดกลับ | `cloud_disconnected` แล้วต่อ ThingSpeak ได้เอง; ระหว่างนั้น node→gateway และธงยังทำงาน (local loop) |
| R4 | (ถ้ามีเวลา) ระหว่าง R3 เปิดเสียงปลุกใกล้ node ≥20 วิ | ธงยกแม้ไม่มีเน็ต และ Discord ส่งตามหลังเมื่อเน็ตกลับ (outbox) |

กด Ctrl-C แล้วเก็บโฟลเดอร์ผล + คลิปสั้นจากมือถือไว้เป็นหลักฐาน ถ้า R1–R3 ผ่านทั้งหมดโดยไม่ต้องกด reset ตอบข้อ 43 = 3

## B. Field test ในห้องหอจริง (rubric ข้อ 42) ข้ามคืน

วาง node ข้างเตียง gateway บนโต๊ะในห้องหอจริง นอนตามปกติ (ผู้ใช้จริง สถานที่จริง)

```bash
python3 scripts/field_monitor.py --period 10 --duration 9h --label dorm-night-1
```

ให้ laptop เสียบสายชาร์จและปิด sleep (macOS: `caffeinate -i python3 scripts/field_monitor.py ...`) ตอนเช้าส่ง `summary.md` และ `incidents.csv` มา จะสรุปเป็นตารางในรายงานหัวข้อ 4 (uptime %, packet, seq gaps, ช่วง eCO₂/อุณหภูมิ/ความชื้นทั้งคืน, alert ที่เกิด)

ถ้าเปิดต่อเนื่องได้ ≥24 ชม. ก็ใช้หลักฐานเดียวกันนี้ยืนยันระดับ 2 ได้ด้วย
