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
    (0.5, 7.5, "สวัสดีครับ ผมภัทรดนัย ทีม G31 ภาควิชาวิศวกรรมคอมพิวเตอร์ คณะวิศวกรรมศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย",
     "Hi, I'm Pattaradanai from Team G31, Department of Computer Engineering, Faculty of Engineering, Chulalongkorn University."),
    (7.5, 12.0, "วันนี้ขอนำเสนอ SleepGuardian ตัวช่วยดูแลการนอนในห้องหอพักครับ",
     "This is SleepGuardian, a sleep helper for dorm rooms."),
    (12.0, 18.0, "อยู่หอ เราเจอเสียงกรน เสียงคุย และนาฬิกาปลุกของรูมเมต จนตื่นกลางดึก",
     "In a dorm, a roommate's snoring, talking and alarms wake us up at night."),
    (18.0, 23.5, "ห้องที่ปิดแอร์ทั้งคืน อากาศก็อับ ตื่นมาเลยยังเพลีย",
     "With the AC on all night, the air gets stale and we wake up tired."),
    (23.5, 29.5, "อุปกรณ์ในตลาดทำได้ทีละอย่าง ราคาแพงกว่าเราสองถึงสามเท่า และส่วนใหญ่ต้องพึ่งคลาวด์",
     "Devices on the market do one thing each, cost 2-3x more, and mostly rely on the cloud."),
    (29.5, 35.0, "SleepGuardian ทำได้ครบในชุดเดียว และไม่เก็บเสียงของเราไว้เลย",
     "SleepGuardian does it all in one kit and never keeps your voice."),

    # ---- 2 · สถาปัตยกรรม (slides 3-4)
    (35.5, 42.0, "ระบบของเราใช้บอร์ด ESP32-S3 แค่สองตัว ไม่ต้องมีคอมพิวเตอร์เพิ่ม",
     "It uses just two ESP32-S3 boards. No extra computer."),
    (42.0, 48.5, "ตัวแรกวางที่หัวเตียง ฟังเสียงด้วย AI บนชิป แล้วส่งแค่ผลลัพธ์ออกไป",
     "One sits by the bed, listens with on-chip AI and sends out only the result."),
    (48.5, 54.5, "ตัวที่สองวางบนโต๊ะ รับข้อมูล สั่งธงเตือน เปิดหน้าเว็บ และส่งข้อมูลขึ้นคลาวด์",
     "The other sits on the desk: it collects data, raises the flag, serves the web page and uploads to the cloud."),
    (54.5, 60.0, "ถ้าอยากเพิ่มบอร์ดในห้องอื่น ก็เพิ่มได้เลย ไม่ต้องแก้โค้ด",
     "Want another room? Just add a board, no code changes."),

    # ---- 3 · ฮาร์ดแวร์ & Embedded (slides 5-6 + footage)
    (60.5, 66.0, "บอร์ดหัวเตียงมีไมโครโฟน เซนเซอร์จับการขยับ เซนเซอร์ชีพจร นาฬิกา และปุ่มปิดไมค์",
     "The bedside board has a mic, a motion sensor, a pulse sensor, a clock and a mute button."),
    (66.0, 72.0, "บอร์ดบนโต๊ะวัดอุณหภูมิ ความชื้น และคุณภาพอากาศในห้อง",
     "The desk board measures temperature, humidity and air quality."),
    (72.0, 79.0, "ธงเตือนใช้เซอร์โว SG90 มีไฟเลี้ยงแยกของตัวเอง บอร์ดจะได้ไม่ดับตอนธงขยับ",
     "The warning flag is an SG90 servo with its own power, so the board never browns out."),
    (79.5, 85.0, "ในบอร์ดเราแบ่งงานเป็นหลาย Task มีปุ่ม Mute แบบ Interrupt และระบบยืนยันว่าข้อมูลถึงจริง",
     "Inside, work is split into tasks, the mute button is an interrupt, and every packet is confirmed."),
    (85.0, 90.0, "ส่งข้อมูลแบบเข้ารหัส มี AI บนชิป และบอร์ดกู้ตัวเองได้ถ้าเซนเซอร์ค้างตอนเปิดเครื่อง",
     "Data is encrypted, the AI runs on-chip, and the board unsticks its sensor bus at boot."),

    # ---- 4 · TinyML & Logic (slide 7)
    (90.5, 96.5, "โมเดล AI ของเราเล็กมาก แค่ 2.3 KB รันบนชิปตัวเล็กได้สบาย",
     "Our AI model is tiny, just 2.3 KB, and runs easily on the chip."),
    (96.5, 101.0, "ฟังเสร็จ เสียงถูกลบจากหน่วยความจำทันที",
     "Once it has listened, the audio is wiped from memory."),
    (101.0, 106.0, "ถ้าได้ยินเสียงคุยหรือเสียงปลุกอย่างน้อย 20 วินาทีภายในครึ่งนาที ระบบจะยกธงและแจ้งเตือน",
     "If it hears talking or an alarm for at least 20 of 30 seconds, it raises the flag and alerts."),
    (106.0, 110.0, "ทดสอบกับเสียงจริงที่โมเดลไม่เคยได้ยิน แม่นยำ 71.9 เปอร์เซ็นต์",
     "On real audio it had never heard, it is 71.9% accurate."),

    # ---- 5 · ระบบจริง & Demo (slide 9 + footage)
    (110.5, 115.0, "มาดูการทำงานผ่านโมเดล 3D กันครับ ของจริงจะสาธิตในวันนำเสนอ",
     "Let's see it work in the 3D model; the real boards are demoed on presentation day."),
    (115.0, 121.5, "หน้าเว็บแสดงค่าอากาศ และผล AI ของบอร์ดหัวเตียงทุกวินาที",
     "The dashboard shows air quality and the bedside board's AI result every second."),
    (121.5, 127.5, "ห้อง 3D นี้ เปลี่ยนตามข้อมูลแบบสดๆ",
     "The 3D room follows the data live."),
    (128.0, 133.0, "ลองกดปุ่มปิดไมค์ดูครับ",
     "Let's press the mute button."),
    (133.0, 139.0, "ไมค์ถูกตัดทันที และหน้าเว็บขึ้นว่าปิดไมโครโฟน",
     "The mic is cut instantly and the dashboard shows it is muted."),
    (139.0, 143.0, "กดอีกที ก็กลับมาฟังตามปกติ",
     "Press again and it listens normally."),
    (143.5, 149.5, "พอเจอเสียงคุยหรือเสียงปลุก บอร์ดจะยกธงขึ้น 70 องศา พร้อมเสียงเตือน",
     "On talking or an alarm, the board raises the flag to 70 degrees with a beep."),
    (149.5, 156.0, "บนบอร์ดจริง เราตัดไฟเซอร์โวหลังหมุนเสร็จ ธงจึงนิ่งไม่สั่น",
     "On the real board we cut servo power after the move, so the flag stays still."),
    (156.0, 162.5, "กดรับทราบบนเว็บ ธงก็ลดลง ส่วนนี้ใช้ได้แม้ไม่มีอินเทอร์เน็ต",
     "Acknowledge on the web and the flag goes down. This works even without internet."),
    (163.0, 170.0, "และนี่คือข้อความเตือนจริง ที่บอร์ดของเราส่งเข้า Discord",
     "And this is a real alert our board sent to Discord."),
    (170.0, 177.5, "และค่าต่างๆ ถูกส่งขึ้น ThingSpeak แบบเข้ารหัส ส่งแค่ตัวเลข ไม่มีเสียง",
     "Readings go to ThingSpeak encrypted: numbers only, no audio."),
    (178.0, 184.0, "ส่วนผลทดสอบจริง เราส่งข้อมูลจากสามบอร์ดพร้อมกันแบบรัวๆ",
     "In the real test, three boards sent data at full speed at once."),
    (184.0, 189.5, "ได้รับครบ 60 จาก 60 ไม่หายเลยสักแพ็กเก็ต",
     "60 of 60 received. Not a single packet lost."),

    # ---- 6 · ผลทดสอบ & สรุป (slides 10-12)
    (190.5, 197.0, "เราทดสอบทั้งหมด 7 แบบ ทั้งตอนปกติ ตอนโหลดหนัก และตอนระบบมีปัญหา ผ่านครบทุกแบบ",
     "We ran 7 tests: normal, heavy load and failures. All passed."),
    (197.0, 203.5, "ข้อมูลซ้ำถูกตัดทิ้งครบ และถ้าเน็ตหลุด ข้อมูลที่ค้างก็ส่งต่อได้ครบในไม่ถึงสองวินาที",
     "Duplicates are dropped, and after a network drop the backlog is delivered in under two seconds."),
    (203.5, 209.5, "บอร์ดตอบกลับเร็วมาก แค่ 3.45 มิลลิวินาที",
     "The board replies in just 3.45 milliseconds."),
    (209.5, 215.0, "ใช้หน่วยความจำไปแค่ 14.3 เปอร์เซ็นต์ และต้นทุนทั้งชุดประมาณ 1,850 ถึง 2,400 บาท",
     "It uses only 14.3% of memory, and the whole kit costs about 1,850-2,400 baht."),
    (215.0, 220.0, "ระหว่างทำ เราเจอปัญหาจริงหลายอย่าง และแก้ได้หมด",
     "We hit many real problems along the way and solved them all."),
    (220.5, 226.5, "ทีม G31 มีผม ภัทรดนัย ดูแลโปรเจกต์และการทดสอบ จิรณินท์ ดูแลฮาร์ดแวร์",
     "Team G31: me, Pattaradanai, project and testing; Jiranin, hardware;"),
    (226.5, 232.0, "ณภัทร ออกแบบระบบและ AI และศรวัสย์ ออกแบบกล่องและโมเดล 3D",
     "Napat, system design and AI; and Sorawat, enclosure and 3D model."),
    (232.5, 238.5, "โค้ดทั้งหมดอยู่บน GitHub ตามลิงก์บนจอ ขอบคุณครับ",
     "All the code is on GitHub at the link on screen. Thank you."),
]

# bg: "slide:N" = deck page N, "card:<name>" = graphics/card_<name>.png,
# "asset:<path>" = repo photo standing in until the real footage is shot.
SHOTS = [
    (0.0, 7.5, "S01", "slide:1", None, "Deck slide 1 (cover). Slow push-in."),
    (7.5, 12.0, "S02", "asset:docs/assets/hw_enclosure_bench.jpg", "lt_product",
     "REAL: both finished boxes on the desk (footage/raw_real/phone_S02.mp4)."),
    (12.0, 35.0, "S03", "slide:2", None, "Deck slide 2 (problem & value). Zoom to the stats row, then the table."),
    (35.0, 48.5, "S04", "slide:3", None, "Deck slide 3 (architecture)."),
    (48.5, 60.0, "S05", "slide:4", None, "Deck slide 4 (3D placement & scalability)."),
    (60.0, 66.0, "S06", "slide:5", None, "Deck slide 5 (hardware & pinout)."),
    (66.0, 72.0, "S07", "asset:docs/assets/hw_gateway_board.jpg", "lt_board2",
     "REAL: gateway box opened, ESP32-S3 + SG90 flag (raw_real/phone_S07.mp4)."),
    (72.0, 79.5, "S08", "asset:docs/assets/mod_sg90.jpg", "co_power",
     "REAL: SG90 + 9 V input, vertical phone clip on blurred fill (raw_real/phone_S08.mp4)."),
    (79.5, 90.0, "S09", "slide:6", None, "Deck slide 6 (embedded depth E1-E8)."),
    (90.0, 110.0, "S10", "slide:7", None, "Deck slide 7 (TinyML & closed-loop policy)."),
    (110.0, 115.0, "S11", "slide:9", None, "Deck slide 9 (live demo flow), 4 s."),
    (115.0, 121.5, "S12", "asset:docs/assets/dash_embedded_live.jpg", "co_telemetry",
     "REAL: gateway web dashboard, node-01 physical, live (raw_real/REAL_live.mp4)."),
    (121.5, 128.0, "S13", "asset:docs/assets/3d_dorm_dataflow.jpg", "co_dashboard",
     "3D SIM: 3D room view (recorded by tools/demo3d)."),
    (128.0, 143.0, "S14", "asset:docs/assets/hw_enclosure_bench.jpg", "co_mute",
     "3D SIM: mute on -> dashboard shows muted -> mute off (recorded by tools/demo3d)."),
    (143.0, 163.0, "S15", "asset:docs/assets/mod_sg90.jpg", "co_flag",
     "REAL: talking_alarm -> flag up -> ack -> flag down on the real boards (raw_real/REAL_flag.mp4, 1.1x)."),
    (163.0, 170.0, "S16", "asset:docs/assets/dash_embedded_live.jpg", None,
     "REAL: Discord channel with Sound Alert @ node-01 (raw_real/REAL_discord.mp4, slowed)."),
    (170.0, 178.0, "S17", "card:cloud", None, "Cloud card (ThingSpeak MQTT/TLS); no screenshot needed."),
    (178.0, 190.0, "S18", "card:benchmark", None,
     "REAL numbers: run_benchmark.py results card from docs/metrics/benchmark_results.json."),
    (190.0, 203.5, "S19", "slide:10", None, "Deck slide 10 (test matrix)."),
    (203.5, 215.0, "S20", "slide:11", None, "Deck slide 11 (benchmark charts & cost)."),
    (215.0, 232.0, "S21", "slide:12", None, "Deck slide 12 (fixes, M1-M8, team)."),
    (232.0, 240.0, "S22", "card:end", None, "End card with GitHub QR. Hold to 4:00."),
]
