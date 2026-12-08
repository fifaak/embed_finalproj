# SleepGuardian G31 · Demo video shot list & filming checklist

The video follows the 12-slide deck (`docs/submission/G31_SleepGuardian_Slides.pdf`) section by section, and
**FIFA narrates all of it**. Target length **4:00** (must stay between 3:00 and 5:00).

**Workflow**
1. FIFA records the voiceover in [`VO_RECORDER.html`](VO_RECORDER.html), one take per shot, and exports
   `SleepGuardian_VO_takes.zip`.
2. Film the **FILM / SCREEN** shots below (bold IDs). Name each clip after its shot, e.g. `S14.mp4`, `S15.mov`.
   No sound needed on the clips: the voice comes from the VO takes.
3. Send the .zip and the clips to Claude, or run it yourself:
   `python3 docs/submission/video/tools/assemble_video.py --vo SleepGuardian_VO_takes.zip --footage <clips folder>`.
   Each shot stretches to fit the voice, captions are burned in, and any shot still without footage keeps a red
   STAND-IN tag so nothing fake slips through.

Rubric VI · Video (4 pts): **Content 2** = members + university, short overview, system working, key components
explained. **Quality 2** = clear picture and sound, uploaded to a public platform (YouTube **Unlisted** is fine,
not Private).

---

## 1. Before you film (30 min)

**Gear**
- [ ] Phone on a tripod or a stack of books, **landscape 16:9, 1080p 30 fps**, lens wiped
- [ ] Daylight or a desk lamp from the side, plain table, cables tidied, nothing personal on screen
- [ ] Laptop screen recorder ready (macOS: Cmd+Shift+5 → Record Selected Portion)
- [ ] Quiet room for the voiceover; earphone mic or laptop mic 20–30 cm away, no fan/aircon blowing on it

**System**
- [ ] Board 2 (Gateway) on: 9 V DC into the expansion board (5 V servo rail), USB on the ESP32-S3
- [ ] Board 2 joined the hotspot (Serial shows the STA IP) and `AHT21` + `ENS160` read `ok` on `/devices`
- [ ] Board 1 (Node) on, LED green, `node-01` **online** on `http://<GW_IP>/`
- [ ] Next.js 3D dashboard: `cd dashboard && DATA_SOURCE=gateway GATEWAY_URL=http://<GW_IP> npm run dev` → `http://localhost:3000`
- [ ] Discord channel open in a tab
- [ ] Phone with an **alarm-clock sound** or a talking video ready next to Board 1 (for the flag shot)
- [ ] Browser zoom 125–150 %, bookmarks bar hidden, notifications off (Do Not Disturb)

**Privacy check before sharing any screen**
- [ ] No `secrets.h`, Wi-Fi password, Discord bot token or ThingSpeak API key visible (editor tabs, Serial Monitor, terminal history)

---

## 2. Shot list

`SLIDE` = deck page (ready) · `GFX` = ready-made card · `FILM` = phone camera · `SCREEN` = screen recording.
Film every FILM/SCREEN shot **3 s longer at both ends** than listed. This table is generated from `tools/timeline.py`.

<!-- SHOTS:BEGIN -->
| Shot | Time | Type | What | Overlay PNG |
|---|---|---|---|---|
| S01 | 0:00.0–0:07.5 | SLIDE | Deck slide 1 (cover). Slow push-in. → `graphics/slides/slide_01.png` |  |
| **S02** | 0:07.5–0:12.0 | FILM | both finished black boxes side by side on the desk, slow push-in. | `ov_lt_product.png` |
| S03 | 0:12.0–0:35.0 | SLIDE | Deck slide 2 (problem & value). Zoom to the stats row, then the table. → `graphics/slides/slide_02.png` |  |
| S04 | 0:35.0–0:48.5 | SLIDE | Deck slide 3 (architecture). → `graphics/slides/slide_03.png` |  |
| S05 | 0:48.5–1:00.0 | SLIDE | Deck slide 4 (3D placement & scalability). → `graphics/slides/slide_04.png` |  |
| S06 | 1:00.0–1:06.0 | SLIDE | Deck slide 5 (hardware & pinout). → `graphics/slides/slide_05.png` |  |
| **S07** | 1:06.0–1:12.0 | FILM | Board 2 macro pan: ESP32-S3 -> AHT21/ENS160 module. | `ov_lt_board2.png` |
| **S08** | 1:12.0–1:19.5 | FILM | SG90 flag + 9 V input + 5 V regulator, show the shared GND wire. | `ov_co_power.png` |
| S09 | 1:19.5–1:30.0 | SLIDE | Deck slide 6 (embedded depth E1-E8). → `graphics/slides/slide_06.png` |  |
| S10 | 1:30.0–1:50.0 | SLIDE | Deck slide 7 (TinyML & closed-loop policy). → `graphics/slides/slide_07.png` |  |
| S11 | 1:50.0–1:55.0 | SLIDE | Deck slide 9, 3 s, no VO (the take said the real demo was only on presentation day). |  |
| S12 | 1:55.0–2:01.5 | REAL ✓ | gateway web dashboard, node-01 physical, live (raw_real/REAL_live.mp4). | `ov_co_telemetry.png` |
| S13 | 2:01.5–2:08.0 | 3D SIM ✓ | 3D room view, badge re-covered as plain "3D SIMULATION". | `ov_co_dashboard.png` |
| S14 | 2:08.0–2:23.0 | 3D SIM ✓ | mute on/off in the 3D twin, badge re-covered. | `ov_co_mute.png` |
| S15 | 2:23.0–2:43.0 | REAL ✓ | talking_alarm -> flag up -> ack -> flag down on the real boards (raw_real/REAL_flag.mp4, 1.1x). | `ov_co_flag.png` |
| S16 | 2:43.0–2:50.0 | REAL ✓ | Discord channel, Sound Alert @ node-01 (raw_real/REAL_discord.mp4, slowed). |  |
| S17 | 2:50.0–2:58.0 | GFX | Cloud card (ThingSpeak MQTT/TLS); no screenshot needed. |  |
| S18 | 2:58.0–3:10.0 | REAL ✓ | run_benchmark.py terminal (8 Dec run) -> results card. |  |
| S19 | 3:10.0–3:23.5 | SLIDE | Deck slide 10 (test matrix). → `graphics/slides/slide_10.png` |  |
| S20 | 3:23.5–3:35.0 | SLIDE | Deck slide 11 (benchmark charts & cost). → `graphics/slides/slide_11.png` |  |
| S21 | 3:35.0–3:52.0 | SLIDE | Deck slide 12 (fixes, M1-M8, team). → `graphics/slides/slide_12.png` |  |
| S22 | 3:52.0–4:00.0 | GFX | End card with GitHub QR. Hold to 4:00. |  |
<!-- SHOTS:END -->

### Backups if a live shot fails on the day

| If this fails | Do this instead (still real hardware) |
|---|---|
| Flag doesn't rise from the alarm sound (S15) | Click **Up** on the gateway web page (or `curl -X POST http://<GW_IP>/api/flag -H 'Content-Type: application/json' -d '{"action":"up"}'`). The script line says "เมื่อเกิดเหตุ…", which stays true either way. |
| No Discord message (S16) | Click **Test Alert** on the gateway web page (`POST /api/notify/test`) and film it arriving |
| No hotspot / internet | Join `SleepGuardian-GW`, open `http://192.168.4.1/`. S12–S15 still work; film S16–S18 later |

---

## 3. Export & submit checklist

- [ ] Length between **3:00 and 5:00** (aim 4:00)
- [ ] All 4 members' names + "ภาควิชาวิศวกรรมคอมพิวเตอร์ คณะวิศวกรรมศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย" appear (slide 1 + slide 12 + spoken)
- [ ] Shows the real system end-to-end: Node → Gateway → SG90 flag → dashboard → Discord + ThingSpeak
- [ ] No STAND-IN tag left in the final cut
- [ ] No Raspberry Pi, Telegram or PCA9685 in narration, captions or screens
- [ ] No secrets visible in any frame
- [ ] **MP4 H.264, 1080p, 30 fps**
- [ ] Upload to YouTube as **Unlisted**, open the link in a private window to confirm it plays
- [ ] Put the link in the MyCourseVille submission before **Tue 8 Dec 2026 23:59**

## 8 Dec 2026: real-hardware cut
FIFA's real clips live in `footage/raw_real/`; `tools/build_real_footage.py` cuts them into S02, S06 (real node box -> 3D x-ray), S07, S08, S12, S15, S16, S18 and re-badges the 3D clips S13/S14 (originals in `footage/sim3d/`). Build:
`python3 tools/build_real_footage.py && python3 tools/assemble_video.py --vo <studio VO dir> --tight --no-burn --skip-vo S11 --music ../../checkpoint/SleepGuardian_bgm_original.mp3 --captions tools/captions_override_fifa_take1.json`
