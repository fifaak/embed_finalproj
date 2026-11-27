# โค้ด CAD ของกล่อง SleepGuardian

ไฟล์ STL, STEP, 3MF, DXF, ป้าย PDF และหน้าเว็บพรีวิวทั้งหมดสร้างจากโค้ด Python ชุดนี้ (build123d 0.13 บน OpenCASCADE) ถ้าวัดบอร์ดจริงแล้วไม่ตรง ให้แก้ตัวเลขด้านบนของไฟล์แล้วรันใหม่ทั้งชุด ไม่ต้องแก้แบบด้วยมือทีละไฟล์

## ติดตั้ง

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install build123d==0.13.0 trimesh pyrender matplotlib pillow numpy
```

ต้องมีฟอนต์ DejaVu Sans (ใช้ทำตัวหนังสือนูนบนกล่อง) ถ้าไม่ได้อยู่ที่ `/usr/share/fonts/truetype/dejavu/` ให้แก้ `FONT_BOLD` ใน `common.py`

## สร้างไฟล์ใหม่ทั้งชุด

```bash
OUT=../                      # โฟลเดอร์ปลายทาง (โฟลเดอร์ที่มี STL/ STEP/ 3MF/)
WEB=../web                   # โฟลเดอร์หน้าเว็บพรีวิว
python3 export.py   $OUT          # STL, STEP รายชิ้น, 3MF 6 แผ่น, DXF ฝาอะคริลิก, print_report.json
python3 assets.py   $OUT $WEB     # STEP ประกอบพร้อมบอร์ดจำลอง, โมเดลเว็บ, ภาพ renders/
python3 labels.py   $OUT/labels/SleepGuardian_labels_and_wiring.pdf
python3 docs.py     $OUT $WEB     # README_TH.md + index.html (จาก page_template.html)
```

`export.py` ใช้เวลาราว 1 นาที `assets.py` ราว 1 นาที

## ไฟล์

| ไฟล์ | ทำอะไร |
|---|---|
| `common.py` | ฟังก์ชันรูปทรงที่ใช้ร่วมกัน และขนาดรูสกรู (`M3_PILOT`, `M3_CLEAR`, `M3_INSERT`, `M25_PILOT` …) |
| `node.py` | กล่อง Sensor Node: ฐาน ฝา ปุ่ม Mute แท่งกด ESP32 ตลับไมค์ ตลับเรดาร์ แผ่น IMU และบอร์ดจำลอง |
| `band.py` | สายรัดต้นแขน: ตัวบน แผ่นแนบผิวโค้ง (ที่นั่ง MAX30102) แท่งกด ESP32 บอร์ดจำลอง แขนและสายรัดสำหรับพรีวิว |
| `gateway.py` | กล่อง Gateway: ฐาน ฝา ฝาครอบโซนไฟ ถาดเซนเซอร์ ขาจับเซอร์โว แผ่นแจ็ค แขนธง เสารอง และบอร์ดจำลอง |
| `export.py` | หมุนท่าวางพิมพ์ ส่งออกไฟล์ จัดแผ่น 3MF และเช็คว่าพอดีฐาน 220 × 220 |
| `assets.py` | STEP ประกอบ, โมเดลเว็บ (GLB และ .glb.txt), ภาพตัวอย่าง |
| `labels.py` | ป้ายชื่อขา ESP32 แบบคว่ำ และการ์ดเดินสาย |
| `docs.py`, `page_template.html` | คู่มือส่งร้านพิมพ์ และหน้าเว็บพรีวิว 3D |
| `render.py`, `section.py` | ภาพ render และภาพตัดขวางที่ใช้ตรวจแบบ |
| `checks/check_gw.py`, `checks/check_band.py`, `checks/review_*.py` | เช็คการชนกันของทุกชิ้นกับบอร์ดจำลอง และภาพตัดขวาง |

## ตัวเลขที่น่าจะต้องแก้หลังวัดของจริง

พิกัดทุกไฟล์: จุดกำเนิดอยู่กลางใต้ฐานด้านนอก X ซ้ายไปขวาเมื่อมองจากหน้า, Y หน้า (−) ไปหลัง (+), Z ขึ้น ด้านหน้าหันเข้าเตียง

| ไฟล์ | ตัวแปร | ความหมาย |
|---|---|---|
| `node.py` | `L, D, H` | ขนาดนอกฐาน Node (ตอนนี้ 128 × 88 × 61 + ฝา 3) |
| `node.py` | `E_LEN, E_W, E_USB_DY, Y_E` | ขนาด ESP32-S3 DevKitC, ระยะ USB-C จากกึ่งกลาง, ตำแหน่งบอร์ด |
| `node.py` | `USB_OV_W, USB_OV_H` | ขนาดหัวสาย USB-C (ช่องเปิดผนังซ้ายคำนวณจากตัวนี้) |
| `node.py` | `MIC`, `RAD` | ตำแหน่งรูไมค์ และขนาดหน้าต่างเรดาร์ (LD2410C 22 × 16) |
| `node.py` | `IMU_C, IMU_W, IMU_D` | ตำแหน่งและขนาด IMU (GY-521) |
| `node.py` | `KY4, KY4_PCB_TOP, KY16, RTC` | รางใต้ฝาของ KY-004, KY-016, DS3231 |
| `node.py` | `HUB` | กรอบ breadboard 170 |
| `gateway.py` | `L, D, H` | ขนาดนอกฐาน Gateway (ตอนนี้ 200 × 140 × 50 + ฝา 3) |
| `gateway.py` | `Y_E` | ตำแหน่ง ESP32 ในกล่อง Gateway (แท่นยึด ช่อง USB-C และแท่งกดเป็นชุดเดียวกับ Node ย้ายมาด้วย `to_gw`) |
| `gateway.py` | `HUB` | กรอบ breadboard 170 (I2C hub) หน้าแถวขา J1 ของ ESP32 |
| `gateway.py` | `PCA, MPC, JACK, BH` | ตำแหน่ง PCA9685, MP1584EN, แจ็ค DC, BH1750 |
| `gateway.py` | `SG`, `SERVO`, `ARM_LEN` | ขนาด SG90, ตำแหน่งขาจับ, ความยาวแขนธง |
| `band.py` | `R_ARM` | รัศมีโค้งใต้สายรัดแขน (55 mm ใส่ได้แขน R40–R60) |
| `band.py` | `MAXM`, `BAT`, `TP`, `IMU` | ขนาดและตำแหน่ง MAX30102, แบต, TP4056, GY-521 บนแผ่นแนบผิว |
| `node.py`, `gateway.py` | `FIT` | ระยะหลวมของขอบฝาและชิ้นที่ไถลเข้าราง (0.4 mm) |
