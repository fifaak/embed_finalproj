"""Single source of truth for the SleepGuardian G31 demo video (target 4:00).

Every number spoken or shown here comes from docs/metrics/benchmark_results.json,
ml/benchmark_report.json or the final hardware spec. Do not add new numbers.

CUES   = voiceover lines (start s, end s, Thai VO, English subtitle)
SHOTS  = what is on screen (start s, end s, shot id, background, overlay, note)
"""

TOTAL = 240.0  # 4:00

SECTIONS = [
    # (id, start, end, Thai label, English label)
    (1, 0.0, 35.0, "โจทย์ & ปัญหา", "Problem"),
    (2, 35.0, 75.0, "สถาปัตยกรรม & ฮาร์ดแวร์", "Architecture"),
    (3, 75.0, 165.0, "ระบบทำงานจริง", "Live demo"),
    (4, 165.0, 215.0, "ผลวัดจริง", "Results"),
    (5, 215.0, 240.0, "ทีม G31", "Team"),
]

CUES = [
    # ---- 1 · Hook & problem (0:00-0:35)
    (0.5, 7.0, "สวัสดีครับ พวกเราทีม G31 ภาควิชาวิศวกรรมคอมพิวเตอร์ คณะวิศวกรรมศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย",
     "Hi, we are Team G31, Department of Computer Engineering, Faculty of Engineering, Chulalongkorn University."),
    (7.0, 11.0, "ขอนำเสนอ SleepGuardian ระบบดูแลการนอนสำหรับห้องหอพัก",
     "This is SleepGuardian, a sleep-environment guardian for dorm rooms."),
    (11.0, 17.0, "ในหอพัก เสียงกรน เสียงคุย และนาฬิกาปลุกของรูมเมต ทำให้เราสะดุ้งตื่นกลางดึก",
     "In a dorm, a roommate's snoring, talking and alarms wake us up at night."),
    (17.0, 22.5, "ห้องที่ปิดแอร์สนิทยังทำให้ eCO₂ สูงเกิน 1,000 ppm ตื่นมาก็มึนหัว",
     "A sealed air-conditioned room also pushes eCO2 above 1,000 ppm."),
    (22.5, 29.0, "อุปกรณ์ในตลาดราคา 2,600 ถึง 5,500 บาท และหลายรุ่นต้องส่งข้อมูลขึ้นคลาวด์ตลอดเวลา",
     "Devices on the market cost 2,600-5,500 baht, and many stream data to the cloud all the time."),
    (29.0, 34.5, "SleepGuardian จึงฟังเสียงด้วย AI บนชิป โดยไม่เก็บเสียงดิบแม้แต่ไบต์เดียว",
     "SleepGuardian listens with on-chip AI and keeps zero bytes of raw audio."),

    # ---- 2 · Architecture & hardware (0:35-1:15)
    (35.5, 41.0, "ระบบของเราใช้ ESP32-S3 สองบอร์ด ไม่ใช้ Docker และไม่ต้องมีคอมพิวเตอร์เพิ่ม",
     "The system is two ESP32-S3 boards. No Docker, no extra computer."),
    (41.0, 47.5, "บอร์ดแรกคือ Sensor Node วางหัวเตียง มีไมค์ INMP441 แบบ I²S, MPU-6050 และ MAX30102",
     "Board 1, the sensor node by the bed: INMP441 I2S mic, MPU-6050 and MAX30102."),
    (47.5, 53.0, "บนฝากล่องมีปุ่ม Mute KY-004 สำหรับตัดไมค์ด้วยฮาร์ดแวร์",
     "A KY-004 hardware mute button sits on the lid."),
    (53.0, 59.5, "บอร์ดที่สองคือ Gateway วางบนโต๊ะ เป็นทั้ง MQTT Broker และเว็บเซิร์ฟเวอร์ในตัว",
     "Board 2, the gateway on the desk, is both the MQTT broker and the web server."),
    (59.5, 65.5, "วัดอุณหภูมิและความชื้นด้วย AHT21 และวัด eCO₂ กับ TVOC ด้วย ENS160",
     "AHT21 measures temperature and humidity; ENS160 measures eCO2 and TVOC."),
    (65.5, 71.0, "พร้อมธง SG90 ที่ขา GPIO 2 ใช้ไฟ 5 โวลต์แยก แปลงจากไฟ 9 โวลต์",
     "An SG90 flag on GPIO 2 runs from its own 5 V rail, stepped down from 9 V."),
    (71.0, 75.0, "โมเดล AI ฟังเสียงมีขนาดแค่ 2.3 KB และรันบน MCU ทั้งหมด",
     "The sound AI model is only 2.3 KB and runs entirely on the MCU."),

    # ---- 3 · Live hardware proof (1:15-2:45)
    (75.5, 81.0, "มาดูการทำงานจริงครับ บอร์ดทั้งสองเปิดอยู่ และส่งข้อมูลหากันผ่าน MQTT QoS 1",
     "Now the real system. Both boards are on and talk over MQTT QoS 1."),
    (81.0, 87.5, "หน้าเว็บบน Gateway พอร์ต 80 แสดงอุณหภูมิ ความชื้น eCO₂ และ TVOC แบบสด",
     "The gateway's own web page on port 80 shows live temperature, humidity, eCO2 and TVOC."),
    (87.5, 93.0, "แดชบอร์ด 3D บนพอร์ต 3000 แสดงห้องนอนจำลอง และคลาสเสียงล่าสุดจาก AI",
     "The 3D dashboard on port 3000 shows the room and the latest sound class."),
    (93.0, 98.0, "ทุกแพ็กเก็ตมีเลข seq และ Gateway ตอบ ACK หลังบันทึกเสร็จเท่านั้น",
     "Every packet carries a sequence number; the gateway ACKs only after it commits."),
    (98.5, 102.5, "ทีนี้ลองกดปุ่ม Mute ครับ",
     "Now let's press the mute button."),
    (102.5, 109.0, "ปุ่มนี้ต่อกับ GPIO 15 ใช้ Hardware Interrupt ตัดการรับเสียง I²S ภายในไม่ถึง 1 มิลลิวินาที",
     "It's wired to a GPIO 15 hardware interrupt that cuts I2S capture in under 1 ms."),
    (109.0, 113.5, "ไฟ LED เปลี่ยนเป็นสีแดง และหน้าเว็บขึ้นสถานะ MUTED ทันที",
     "The LED turns red and the dashboard shows MUTED right away."),
    (113.5, 118.0, "กดอีกครั้ง ระบบก็กลับมาฟังตามปกติ",
     "Press again and listening resumes."),
    (118.5, 124.0, "ถ้า AI ได้ยินเสียงคุยหรือเสียงปลุก 20 จาก 30 วินาที Gateway จะยกธงเตือนในห้อง",
     "If the AI hears talking or an alarm for 20 of 30 seconds, the gateway raises a flag."),
    (124.0, 130.0, "ธง SG90 หมุนจาก 0 ไป 70 องศา พร้อมเสียง Buzzer",
     "The SG90 flag swings from 0 to 70 degrees with a buzzer."),
    (130.0, 135.5, "พอหมุนเสร็จ เราตัด PWM ที่ 600 มิลลิวินาที ธงจึงไม่สั่นและเซอร์โวไม่ร้อน",
     "PWM is released after 600 ms, so the flag doesn't jitter or overheat."),
    (135.5, 140.0, "กดรับทราบบนหน้าเว็บ ธงก็ลดกลับลงมา",
     "Acknowledge on the dashboard and the flag comes back down."),
    (140.5, 147.0, "เหตุการณ์เดียวกันถูกส่งเป็นแจ้งเตือนเข้า Discord ผ่าน HTTPS ที่ตรวจใบรับรอง CA",
     "The same event is pushed to Discord over CA-verified HTTPS."),
    (147.0, 155.0, "และส่งค่าเซนเซอร์ขึ้น ThingSpeak ผ่าน MQTT แบบ TLS พอร์ต 8883 โดยส่งแค่ตัวเลข ไม่มีเสียง",
     "Metrics go to ThingSpeak over MQTT/TLS on port 8883: numbers only, never audio."),
    (155.5, 160.5, "ถ้าอินเทอร์เน็ตหลุด Gateway ยังเปิด Wi-Fi ของตัวเองที่ 192.168.4.1",
     "If the internet drops, the gateway still runs its own Wi-Fi at 192.168.4.1."),
    (160.5, 165.0, "ระบบในห้องยังทำงานครบ และข้อมูลที่ค้างจะถูกส่งต่อจนครบ",
     "Everything in the room keeps working, and the backlog is replayed in full."),

    # ---- 4 · Quantitative proof (2:45-3:35)
    (165.5, 170.5, "ตัวเลขต่อจากนี้ทั้งหมด วัดจากฮาร์ดแวร์จริงครับ",
     "Every number from here on was measured on the real hardware."),
    (170.5, 176.5, "เวลาจากบันทึกข้อมูลถึงตอบ ACK บน Gateway มีค่ามัธยฐาน 3.45 มิลลิวินาที",
     "Commit-to-ACK on the gateway: 3.45 ms median."),
    (176.5, 183.5, "ส่งข้อมูลจาก 3 โหนดพร้อมกันที่ 20 เฮิรตซ์ ได้ ACK ครบ 60 จาก 60 ไม่มีแพ็กเก็ตหาย",
     "Three nodes at 20 Hz: 60 of 60 ACKed, zero packet loss."),
    (183.5, 190.5, "ตัดแพ็กเก็ตซ้ำได้ 10 จาก 10 และส่งข้อมูลค้าง 20 แพ็กเก็ตครบภายใน 1.98 วินาที",
     "10 of 10 duplicates dropped; a 20-packet backlog replayed in 1.98 s."),
    (190.5, 195.5, "Gateway ใช้ RAM แค่ 14.3% ยังเหลือที่สำหรับเพิ่มโหนดอีกมาก",
     "The gateway uses just 14.3% RAM, leaving room for more nodes."),
    (195.5, 203.0, "โมเดล AI ทดสอบด้วยเสียงจริงจาก ESC-50 ชุด Fold 5 ที่ไม่เคยใช้เทรน ได้ความแม่นยำ 71.9%",
     "On unseen real ESC-50 audio (Fold 5), the model scores 71.9% accuracy."),
    (203.0, 209.0, "สูงกว่าการเดาสุ่ม 2.16 เท่า และจับเสียงกรนได้ถึง 86%",
     "That's 2.16x random chance, with 86% recall on snoring."),
    (209.0, 214.5, "ต้นทุนต้นแบบทั้งระบบประมาณ 1,850 ถึง 2,400 บาทเท่านั้น",
     "The whole prototype costs about 1,850-2,400 baht."),

    # ---- 5 · Team wrap-up (3:35-4:00)
    (215.5, 219.5, "ทีม G31 มี ภัทรดนัย ผู้จัดการโครงการและหัวหน้าทดสอบ",
     "Team G31: Pattaradanai, project manager and test lead."),
    (219.5, 223.0, "จิรณินท์ ประกอบและเดินสายฮาร์ดแวร์",
     "Jiranin, hardware assembly and wiring."),
    (223.0, 227.5, "ณภัทร ออกแบบสถาปัตยกรรม วงจร และ AI บนอุปกรณ์",
     "Napat, system architecture, circuits and on-device ML."),
    (227.5, 232.0, "และศรวัสย์ ออกแบบกล่องและโมเดล 3D",
     "And Sorawat, enclosure and 3D modeling."),
    (232.0, 238.5, "โค้ดทั้งหมดอยู่บน GitHub ตามลิงก์บนจอ ขอบคุณครับ",
     "All the code is on GitHub at the link on screen. Thank you."),
]

# Shots. bg: "card:<name>" = full-frame graphic we render, "asset:<path>" = repo
# image used as a stand-in until the real footage is shot, "slide:<n>" = page of the
# slides PDF. overlay: graphics/<name>.png placed on top (transparent PNG) or None.
SHOTS = [
    (0.0, 7.0, "S01", "card:title", None, "Title card. Hold 7 s under the opening line."),
    (7.0, 11.0, "S02", "asset:docs/assets/hw_enclosure_bench.jpg", "lt_product",
     "FILM: both finished black boxes side by side on a desk, slow push-in."),
    (11.0, 22.5, "S03", "asset:docs/assets/3d_dorm_overview.jpg", "co_problem",
     "3D dorm render with a slow zoom (Ken Burns). Use the 3D model or the render."),
    (22.5, 29.0, "S04", "card:cost", None, "Cost card: market vs SleepGuardian."),
    (29.0, 35.0, "S05", "asset:docs/assets/hw_enclosure_bench.jpg", "co_zero_audio",
     "FILM: close-up of Board 1 box, mic hole in focus."),

    (35.0, 41.0, "S06", "card:architecture", None, "Architecture card (two boards, no Docker)."),
    (41.0, 53.0, "S07", "asset:docs/assets/hw_node_breadboard.jpg", "lt_board1",
     "FILM: Board 1 macro pan: INMP441 -> MPU-6050 -> MAX30102, then the KY-004 button on the lid."),
    (53.0, 65.5, "S08", "asset:docs/assets/hw_gateway_board.jpg", "lt_board2",
     "FILM: Board 2 macro pan: ESP32-S3 -> AHT21/ENS160 module -> SG90 flag."),
    (65.5, 71.0, "S09", "asset:docs/assets/hw_gateway_board.jpg", "co_power",
     "FILM: SG90 + 9 V input + 5 V regulator, show the common GND wire."),
    (71.0, 75.0, "S10", "asset:docs/assets/3d_node_xray.jpg", "co_tinyml",
     "3D x-ray of the node or slide 7 diagram."),

    (75.0, 87.5, "S11", "asset:docs/assets/dash_embedded_live.jpg", "co_telemetry",
     "SCREEN: http://<GW_IP>/ live values. Split-screen with boards' LEDs on is ideal."),
    (87.5, 98.0, "S12", "asset:docs/assets/3d_dorm_dataflow.jpg", "co_dashboard",
     "SCREEN: Next.js 3D dashboard on :3000, rotate the room slowly."),
    (98.0, 118.0, "S13", "asset:docs/assets/hw_enclosure_bench.jpg", "co_mute",
     "FILM (one take): finger presses KY-004 -> LED red -> cut to MUTED badge -> press again -> LED back."),
    (118.0, 140.0, "S14", "asset:docs/assets/mod_sg90.jpg", "co_flag",
     "FILM (one take, tripod): flag 0 -> 70 deg + buzzer, hold still, then Ack on the web page and flag lowers."),
    (140.0, 147.0, "S15", "asset:docs/assets/dash_embedded_live.jpg", "co_discord",
     "SCREEN: Discord channel, alert card arriving (blur server/channel names if wanted)."),
    (147.0, 155.0, "S16", "asset:docs/assets/dash_embedded_live.jpg", "co_thingspeak",
     "SCREEN: ThingSpeak channel 3599802 charts updating."),
    (155.0, 165.0, "S17", "asset:docs/assets/dash_embedded_live.jpg", "co_offline",
     "SCREEN (optional): laptop on SleepGuardian-GW, browser at 192.168.4.1 still live."),

    (165.0, 170.5, "S18", "card:measured", None, "Section card: measured on real hardware."),
    (170.5, 195.5, "S19", "card:kpi_reliability", None,
     "KPI card. Optionally cut to mpl_latency_distribution.png / mpl_reliability_and_resources.png."),
    (195.5, 209.0, "S20", "card:kpi_ai", None, "AI card. Optionally cut to mpl_ai_performance.png or slide 7."),
    (209.0, 215.0, "S21", "card:kpi_cost", None, "Cost card. Optionally mpl_cost_comparison.png."),

    (215.0, 232.0, "S22", "card:team", None, "Team card. Optional: B-roll of team photos behind."),
    (232.0, 240.0, "S23", "card:end", None, "End card with GitHub QR. Hold to 4:00."),
]
