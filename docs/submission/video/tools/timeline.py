"""Single source of truth for the SleepGuardian G31 demo video (target 4:00).

Follows the 12-slide deck docs/submission/G31_SleepGuardian_Slides.pdf section by section.
Narrated by FIFA (ภัทรดนัย, PM & Test Lead) in first person.

Every number spoken or shown here comes from docs/metrics/benchmark_results.json,
ml/benchmark_report.json or the final hardware spec. Do not add new numbers.

CUES   = voiceover lines (start s, end s, Thai VO, English subtitle)
SHOTS  = what is on screen (start s, end s, shot id, background, overlay, note)
         background "slide:N" = page N of the deck (exported to graphics/slides/)
"""

TOTAL = 240.0  # 4:00

# Same six tracks as the deck's top progress bar.
SECTIONS = [
    # (id, start, end, Thai label, English label)
    (1, 0.0, 35.0, "โจทย์ & เป้าหมาย", "Problem"),
    (2, 35.0, 60.0, "สถาปัตยกรรม", "Architecture"),
    (3, 60.0, 90.0, "ฮาร์ดแวร์ & Embedded", "Hardware"),
    (4, 90.0, 110.0, "TinyML & Logic", "TinyML"),
    (5, 110.0, 190.0, "ระบบจริง & Demo", "Live demo"),
    (6, 190.0, 240.0, "ผลทดสอบ & สรุป", "Results"),
]

CUES = [
    # ---- 1 · โจทย์ & เป้าหมาย (slides 1-2)
    (0.5, 7.5, "สวัสดีครับ ผมภัทรดนัย จากทีม G31 ภาควิชาวิศวกรรมคอมพิวเตอร์ คณะวิศวกรรมศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย",
     "Hi, I'm Pattaradanai from Team G31, Department of Computer Engineering, Faculty of Engineering, Chulalongkorn University."),
    (7.5, 12.0, "ขอนำเสนอ SleepGuardian ระบบตรวจวัดเสียงรบกวนและคุณภาพอากาศห้องนอน",
     "This is SleepGuardian, a bedroom noise and air-quality monitor."),
    (12.0, 18.0, "ในหอพักนิสิต เสียงกรน เสียงคุย และนาฬิกาปลุก รบกวนการนอนของรูมเมตทุกคืน",
     "In student dorms, snoring, talking and alarms disturb roommates' sleep every night."),
    (18.0, 23.5, "ห้องที่ปิดแอร์สนิทยังมี eCO₂ สะสมเกิน 1,000 ppm ตื่นมาก็ยังเพลีย",
     "A sealed air-conditioned room also builds eCO2 above 1,000 ppm."),
    (23.5, 29.5, "อุปกรณ์ในตลาดวัดได้ทีละเรื่อง แพงกว่าเรา 2 ถึง 3 เท่า และหลายรุ่นต้องพึ่งคลาวด์",
     "Commercial devices cover one thing each, cost 2-3x more, and many depend on the cloud."),
    (29.5, 35.0, "SleepGuardian รวมทุกอย่างไว้ในชุดเดียว และไม่บันทึกเสียงดิบเลย 0 ไบต์",
     "SleepGuardian does it all in one kit and stores zero bytes of raw audio."),

    # ---- 2 · สถาปัตยกรรม (slides 3-4)
    (35.5, 42.0, "ระบบใช้ ESP32-S3 สองบอร์ด ไม่ใช้ Docker และไม่ต้องมีคอมพิวเตอร์เพิ่ม",
     "Two ESP32-S3 boards. No Docker, no extra computer."),
    (42.0, 48.5, "บอร์ดแรกเป็น Sensor Node รัน AI ฟังเสียงบนชิป แล้วส่งผลผ่าน MQTT QoS 1 พอร์ต 1883",
     "Board 1, the sensor node, runs the sound AI on-chip and publishes over MQTT QoS 1 on port 1883."),
    (48.5, 54.5, "บอร์ดที่สองเป็น Gateway รวมข้อมูล สั่งธง SG90 เปิดแดชบอร์ด และส่งขึ้นคลาวด์ผ่าน TLS",
     "Board 2, the gateway, fuses data, drives the SG90 flag, serves the dashboard and uploads over TLS."),
    (54.5, 60.0, "โหนดวางหัวเตียง เกตเวย์วางบนโต๊ะ และเพิ่มโหนดได้โดยไม่ต้องแก้โค้ด Gateway",
     "The node sits by the bed, the gateway on the desk; more nodes join without gateway code changes."),

    # ---- 3 · ฮาร์ดแวร์ & Embedded (slides 5-6 + footage)
    (60.5, 66.0, "บอร์ดแรกมีไมค์ INMP441 แบบ I²S, MPU-6050, MAX30102, RTC DS3231 และปุ่ม Mute KY-004",
     "Board 1: INMP441 I2S mic, MPU-6050, MAX30102, DS3231 RTC and a KY-004 mute button."),
    (66.0, 72.0, "บอร์ดที่สองวัดอุณหภูมิและความชื้นด้วย AHT21 และวัด eCO₂ กับ TVOC ด้วย ENS160",
     "Board 2: AHT21 for temperature and humidity, ENS160 for eCO2 and TVOC."),
    (72.0, 79.0, "ธง SG90 ต่อตรงที่ GPIO 2 ใช้ไฟ 5 โวลต์แยกจากไฟ 9 โวลต์ และต่อกราวด์ร่วมกัน",
     "The SG90 flag is on GPIO 2, powered by its own 5 V rail from 9 V, with a common ground."),
    (79.5, 85.0, "งาน Embedded มี FreeRTOS 5 Tasks บน 2 Core, Interrupt ของปุ่ม Mute และ ACK พร้อมตัดข้อมูลซ้ำ",
     "Embedded depth: FreeRTOS with 5 tasks on 2 cores, a mute interrupt, and ACK with dedup."),
    (85.0, 90.0, "รวมถึง TLS ที่ตรวจ CA, AI บนชิป และไดรเวอร์ I²C ที่กู้บัสค้างเองตอนบูต",
     "Plus CA-verified TLS, on-chip AI and an I2C driver that recovers a stuck bus at boot."),

    # ---- 4 · TinyML & Logic (slide 7)
    (90.5, 96.5, "โมเดลรับเสียง 16 kHz สกัด 20 ฟีเจอร์ เข้าโครงข่าย 24 นิวรอน รวม 579 พารามิเตอร์ ขนาด 2.3 KB",
     "The model takes 16 kHz audio, 20 features, a 24-neuron layer: 579 parameters, 2.3 KB."),
    (96.5, 101.0, "ประมวลผลเสร็จ บัฟเฟอร์เสียงถูกล้างด้วย memset ทันที",
     "After inference the audio buffer is wiped with memset right away."),
    (101.0, 106.0, "ถ้าได้ยินเสียงคุยหรือเสียงปลุก 20 จาก 30 วินาที ความมั่นใจ 0.8 ขึ้นไป ระบบจะยกธงและแจ้งเตือน",
     "Talking or an alarm in 20 of 30 seconds at confidence 0.8 or more raises the flag and an alert."),
    (106.0, 110.0, "ทดสอบบนเสียงจริง ESC-50 Fold 5 ได้ความแม่นยำ 71.9%",
     "On real ESC-50 Fold 5 test audio it scores 71.9% accuracy."),

    # ---- 5 · ระบบจริง & Demo (slide 9 + footage)
    (110.5, 115.0, "มาดูระบบทำงานจริงบนฮาร์ดแวร์ทั้งสองบอร์ดครับ",
     "Now the real system on both boards."),
    (115.0, 121.5, "หน้าเว็บบน Gateway พอร์ต 80 แสดงค่าอากาศ และผล AI จาก node-01 ทุกวินาที",
     "The gateway's web page on port 80 shows air quality and node-01's AI result every second."),
    (121.5, 127.5, "แดชบอร์ด 3D บนพอร์ต 3000 ดึงข้อมูลชุดเดียวกันจาก Gateway แบบเรียลไทม์",
     "The 3D dashboard on port 3000 reads the same data from the gateway in real time."),
    (128.0, 133.0, "ต่อไปกดปุ่ม Mute ที่ต่อกับ GPIO 15",
     "Next, the mute button on GPIO 15."),
    (133.0, 139.0, "Interrupt ตัดไมค์ภายในไม่ถึง 1 มิลลิวินาที ไฟเป็นสีแดง และหน้าเว็บขึ้น MUTED",
     "The interrupt cuts the mic in under 1 ms: LED red, dashboard shows MUTED."),
    (139.0, 143.0, "กดอีกครั้ง ระบบก็กลับมาฟังตามปกติ",
     "Press again and listening resumes."),
    (143.5, 149.5, "เมื่อเกิดเหตุ Gateway สั่งธง SG90 ยกขึ้น 70 องศา พร้อมเสียง Buzzer",
     "On an event the gateway raises the SG90 flag to 70 degrees with the buzzer."),
    (149.5, 156.0, "หมุนเสร็จแล้วเราตัด PWM ที่ 600 มิลลิวินาที ธงจึงนิ่ง ไม่สั่น และเซอร์โวไม่ร้อน",
     "PWM is cut after 600 ms, so the flag holds still without jitter or heat."),
    (156.0, 162.5, "กดรับทราบบนหน้าเว็บ ธงก็ลดกลับลง ส่วนนี้ทำงานได้แม้ไม่มีอินเทอร์เน็ต",
     "Acknowledge on the web and the flag lowers. This works with no internet."),
    (163.0, 170.0, "พร้อมกันนั้น Discord ได้รับแจ้งเตือนผ่าน Bot API บน HTTPS ที่ตรวจใบรับรอง CA",
     "Meanwhile Discord gets the alert through the Bot API over CA-verified HTTPS."),
    (170.0, 177.5, "และ ThingSpeak ได้ค่าเซนเซอร์ผ่าน MQTT TLS พอร์ต 8883 ส่งเฉพาะตัวเลข ไม่มีเสียง",
     "ThingSpeak gets sensor values over MQTT/TLS on 8883: numbers only, no audio."),
    (178.0, 184.0, "สุดท้าย ยิงข้อมูลจาก 3 โหนดพร้อมกันที่ 20 เฮิรตซ์ ด้วย run_benchmark.py",
     "Finally, three nodes at 20 Hz with run_benchmark.py."),
    (184.0, 189.5, "ได้ ACK ครบ 60 จาก 60 ไม่มีแพ็กเก็ตหายเลย",
     "60 of 60 ACKed, zero packets lost."),

    # ---- 6 · ผลทดสอบ & สรุป (slides 10-12)
    (190.5, 197.0, "เราทดสอบ 7 กรณี ทั้งภาวะปกติ ภาวะสุดขีด และภาวะขัดข้อง ผ่านครบทุกกรณี",
     "We ran 7 tests across normal, edge and failure conditions. All passed."),
    (197.0, 203.5, "ตัดแพ็กเก็ตซ้ำได้ 10 จาก 10 และข้อมูลค้าง 20 แพ็กเก็ตถูกส่งครบใน 1.98 วินาที",
     "10 of 10 duplicates dropped; a 20-packet backlog replayed in 1.98 s."),
    (203.5, 209.5, "เวลาตอบ ACK บน Gateway มีค่ามัธยฐาน 3.45 มิลลิวินาที จากเป้าหมายต่ำกว่า 50",
     "Gateway ACK latency: 3.45 ms median, against a 50 ms target."),
    (209.5, 215.0, "Gateway ใช้ RAM แค่ 14.3% และต้นทุนต้นแบบประมาณ 1,850 ถึง 2,400 บาท",
     "The gateway uses 14.3% RAM, and the prototype costs about 1,850-2,400 baht."),
    (215.0, 220.0, "ระหว่างทาง เราแก้ปัญหาจริง เช่น บัส I²C ค้างตอนบูต และเซอร์โวสั่นจนบอร์ดรีบูต",
     "Along the way we fixed real issues like a stuck I2C bus and servo brownouts."),
    (220.5, 226.5, "ทีม G31 มีผม ภัทรดนัย ดูแลโครงการและการทดสอบ จิรณินท์ ดูแลฮาร์ดแวร์และการเดินสาย",
     "Team G31: me, Pattaradanai, PM and testing; Jiranin, hardware and wiring;"),
    (226.5, 232.0, "ณภัทร ออกแบบสถาปัตยกรรมและ AI และศรวัสย์ ออกแบบกล่องและโมเดล 3D",
     "Napat, architecture and AI; and Sorawat, enclosure and 3D modeling."),
    (232.5, 238.5, "โค้ดทั้งหมดอยู่บน GitHub ตามลิงก์บนจอ ขอบคุณครับ",
     "All the code is on GitHub at the link on screen. Thank you."),
]

# bg: "slide:N" = deck page N, "card:<name>" = graphics/card_<name>.png,
# "asset:<path>" = repo photo standing in until the real footage is shot.
SHOTS = [
    (0.0, 7.5, "S01", "slide:1", None, "Deck slide 1 (cover). Slow push-in."),
    (7.5, 12.0, "S02", "asset:docs/assets/hw_enclosure_bench.jpg", "lt_product",
     "FILM: both finished black boxes side by side on the desk, slow push-in."),
    (12.0, 35.0, "S03", "slide:2", None, "Deck slide 2 (problem & value). Zoom to the stats row, then the table."),
    (35.0, 48.5, "S04", "slide:3", None, "Deck slide 3 (architecture)."),
    (48.5, 60.0, "S05", "slide:4", None, "Deck slide 4 (3D placement & scalability)."),
    (60.0, 66.0, "S06", "slide:5", None, "Deck slide 5 (hardware & pinout)."),
    (66.0, 72.0, "S07", "asset:docs/assets/hw_gateway_board.jpg", "lt_board2",
     "FILM: Board 2 macro pan: ESP32-S3 -> AHT21/ENS160 module."),
    (72.0, 79.5, "S08", "asset:docs/assets/mod_sg90.jpg", "co_power",
     "FILM: SG90 flag + 9 V input + 5 V regulator, show the shared GND wire."),
    (79.5, 90.0, "S09", "slide:6", None, "Deck slide 6 (embedded depth E1-E8)."),
    (90.0, 110.0, "S10", "slide:7", None, "Deck slide 7 (TinyML & closed-loop policy)."),
    (110.0, 115.0, "S11", "slide:9", None, "Deck slide 9 (live demo flow), 4 s."),
    (115.0, 121.5, "S12", "asset:docs/assets/dash_embedded_live.jpg", "co_telemetry",
     "SCREEN: http://<GW_IP>/ with live values; boards' LEDs in a corner if possible."),
    (121.5, 128.0, "S13", "asset:docs/assets/3d_dorm_dataflow.jpg", "co_dashboard",
     "SCREEN: Next.js 3D dashboard on :3000, rotate the room slowly."),
    (128.0, 143.0, "S14", "asset:docs/assets/hw_enclosure_bench.jpg", "co_mute",
     "FILM (one take): press KY-004 -> LED red -> MUTED on the web -> press again."),
    (143.0, 163.0, "S15", "asset:docs/assets/mod_sg90.jpg", "co_flag",
     "FILM (one take, tripod): flag 0 -> 70 deg + buzzer, hold 3 s, then Ack on the web and the flag lowers."),
    (163.0, 170.0, "S16", "asset:docs/assets/dash_embedded_live.jpg", "co_discord",
     "SCREEN: Discord channel, alert arriving."),
    (170.0, 178.0, "S17", "asset:docs/assets/dash_embedded_live.jpg", "co_thingspeak",
     "SCREEN: ThingSpeak channel 3599802 charts updating."),
    (178.0, 190.0, "S18", "asset:docs/assets/dash_healthcheck.jpg", "co_benchmark",
     "SCREEN: terminal running scripts/run_benchmark.py --gw <GW_IP>, end on the 60/60 line; /devices shows 3 nodes."),
    (190.0, 203.5, "S19", "slide:10", None, "Deck slide 10 (test matrix)."),
    (203.5, 215.0, "S20", "slide:11", None, "Deck slide 11 (benchmark charts & cost)."),
    (215.0, 232.0, "S21", "slide:12", None, "Deck slide 12 (fixes, M1-M8, team)."),
    (232.0, 240.0, "S22", "card:end", None, "End card with GitHub QR. Hold to 4:00."),
]
