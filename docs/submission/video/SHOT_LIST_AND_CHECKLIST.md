# SleepGuardian G31 · Demo video shot list & filming checklist

Target length **4:00** (must stay between 3:00 and 5:00). Voiceover lines and exact times are in
[`VOICEOVER_SCRIPT_TH.md`](VOICEOVER_SCRIPT_TH.md). Watch
[`G31_SleepGuardian_Demo_Animatic.mp4`](G31_SleepGuardian_Demo_Animatic.mp4) once before filming: it is
the whole video at the right timing, with repo photos standing in (red "STAND-IN" tag) for each shot you
still have to film.

Rubric VI · Video (4 pts): **Content 2** = members + university, short overview, system working, key
components explained. **Quality 2** = clear picture and sound, uploaded to a public platform (YouTube
**Unlisted** is fine, not Private).

---

## 1. Before you film (30 min)

**Gear**
- [ ] Phone on a tripod or a stack of books, **landscape 16:9, 1080p 30 fps**, lens wiped
- [ ] Daylight or a desk lamp from the side, plain table, cables tidied, nothing personal on screen
- [ ] Laptop screen recorder ready (macOS: Cmd+Shift+5 → Record Selected Portion · Windows: Win+G / OBS)
- [ ] Quiet room for the voiceover; earphone mic or phone held 15 cm from the mouth

**System**
- [ ] Board 2 (Gateway) on: 9 V DC plugged into the expansion board (5 V servo rail), USB on the ESP32-S3
- [ ] Board 2 joined the hotspot (Serial shows STA IP) and `AHT21` + `ENS160` read `ok` on `/devices`
- [ ] Board 1 (Node) on, LED green, `node-01` **online** on `http://<GW_IP>/`
- [ ] Next.js 3D dashboard running on the laptop:
      `cd dashboard && DATA_SOURCE=gateway GATEWAY_URL=http://<GW_IP> npm run dev` → `http://localhost:3000`
- [ ] Discord channel open in a tab, ThingSpeak channel **3599802** open in a tab
- [ ] Phone with an **alarm-clock sound** or a talking video ready to play next to Board 1 (for the flag shot)
- [ ] Browser zoom 125–150 %, bookmarks bar hidden, notifications off (Do Not Disturb)

**Privacy check before you share any screen**
- [ ] No `secrets.h`, Wi-Fi password, Discord bot token or ThingSpeak API key visible anywhere (editor tabs, Serial Monitor, terminal history)

---

## 2. Shot list (film in this order, it's the fastest)

`FILM` = phone camera · `SCREEN` = screen recording · `GFX` = ready-made PNG in `graphics/` (no filming).
Film every shot **3 s longer at both ends** than listed so the editor has room to cut.

| Shot | Time in video | Type | What to capture | Overlay PNG |
|---|---|---|---|---|
| S01 | 0:00–0:07 | GFX | Title card | `card_title.png` |
| S02 | 0:07–0:11 | FILM | Both finished black boxes side by side on the desk, slow push-in | `ov_lt_product.png` |
| S03 | 0:11–0:22.5 | SCREEN | 3D dorm model (`/3d` or the 3D artifact) slowly rotating, or `docs/assets/3d_dorm_overview.jpg` with a slow zoom | `ov_co_problem.png` |
| S04 | 0:22.5–0:29 | GFX | Cost card | `card_cost.png` |
| S05 | 0:29–0:35 | FILM | Close-up of the Board 1 box, mic hole in focus | `ov_co_zero_audio.png` |
| S06 | 0:35–0:41 | GFX | Architecture card | `card_architecture.png` |
| S07 | 0:41–0:53 | FILM | Board 1 macro pan: INMP441 → MPU-6050 → MAX30102, end on the KY-004 button on the lid | `ov_lt_board1.png` |
| S08 | 0:53–1:05.5 | FILM | Board 2 macro pan: ESP32-S3 → AHT21/ENS160 module → SG90 flag | `ov_lt_board2.png` |
| S09 | 1:05.5–1:11 | FILM | SG90 + 9 V input + 5 V regulator, show the shared GND wire | `ov_co_power.png` |
| S10 | 1:11–1:15 | SCREEN | 3D x-ray of the node, or slide 7 of the deck | `ov_co_tinyml.png` |
| S11 | 1:15–1:27.5 | SCREEN (+FILM) | `http://<GW_IP>/` with live Temp/RH/eCO₂/TVOC. Best as split-screen with the two boards' LEDs on | `ov_co_telemetry.png` |
| S12 | 1:27.5–1:38 | SCREEN | Next.js 3D dashboard `:3000`, rotate the room, show the latest sound class | `ov_co_dashboard.png` |
| **S13** | 1:38–1:58 | FILM + SCREEN | **One take:** finger presses KY-004 → LED turns red → cut to `MUTED` on the web → press again → LED back to normal | `ov_co_mute.png` |
| **S14** | 1:58–2:20 | FILM (tripod) | **One take:** play the alarm sound next to Board 1 for ~30 s until the flag rises 0° → 70° with the buzzer. Hold still 3 s (no jitter). Then click **Ack** on the web page and film the flag lowering | `ov_co_flag.png` |
| S15 | 2:20–2:27 | SCREEN | Discord channel: the alert message arriving | `ov_co_discord.png` |
| S16 | 2:27–2:35 | SCREEN | ThingSpeak channel 3599802 charts with fresh points | `ov_co_thingspeak.png` |
| S17 | 2:35–2:45 | SCREEN (optional) | Laptop joined to Wi-Fi `SleepGuardian-GW`, browser at `http://192.168.4.1/` still live | `ov_co_offline.png` |
| S18 | 2:45–2:50.5 | GFX | "วัดจากฮาร์ดแวร์จริง" | `card_measured.png` |
| S19 | 2:50.5–3:15.5 | GFX | Reliability KPIs, builds in 4 steps at 2:50.5 / 2:56.5 / 3:03.5 / 3:10.5 | `card_kpi_reliability_1..4.png` |
| S20 | 3:15.5–3:29 | GFX | AI KPIs, step 2 at 3:23 | `card_kpi_ai_1..2.png` |
| S21 | 3:29–3:35 | GFX | Cost | `card_kpi_cost.png` |
| S22 | 3:35–3:52 | GFX | Team, highlight moves at 3:35 / 3:39.5 / 3:43 / 3:47.5 | `card_team_1..4.png` |
| S23 | 3:52–4:00 | GFX | End card with GitHub QR | `card_end.png` |

On every FILM / SCREEN shot also put the chapter bar `ov_chapter_<1-5>.png` on top (1 = 0:00–0:35, 2 = 0:35–1:15,
3 = 1:15–2:45, 4 = 2:45–3:35, 5 = 3:35–4:00). The full-frame cards already carry their own header.

**Optional B-roll** (cut in anywhere it fits): team photos in `docs/assets/team_*.jpg`, the Matplotlib charts in
`docs/assets/charts/mpl_*.png` behind S19–S21.

### Backups if a live shot fails on the day

| If this fails | Do this instead (still real hardware) |
|---|---|
| Flag doesn't rise from the alarm sound (S14) | Click **Up** on the gateway web page (or `curl -X POST http://<GW_IP>/api/flag -d '{"action":"up"}'`) and change line 22 of the script to "เราสั่งยกธงจากหน้าเว็บ…". Don't claim the AI triggered it. |
| No Discord message (S15) | Click **Test Alert** on the gateway web page (`POST /api/notify/test`) and film it arriving |
| ThingSpeak looks stale (S16) | It posts about every 20 s: wait for 2–3 new points, then record |
| No hotspot / internet | Join `SleepGuardian-GW`, open `http://192.168.4.1/`. S11–S14 and S17 still work; film S15–S16 later |

---

## 3. Voiceover

1. Read [`VOICEOVER_SCRIPT_TH.md`](VOICEOVER_SCRIPT_TH.md) aloud twice before recording.
2. Record in one take per section (5 takes), with 2 s of silence at the start for noise reduction.
3. Drop each line onto the timeline at its start time. If a line runs long, trim the shot, not the words.
4. Check the speech is understandable without music; keep background music at least 18 dB under the voice, or none.

## 4. Editing (CapCut / iMovie / DaVinci Resolve)

1. New project **1920×1080, 30 fps**. Import `G31_SleepGuardian_Demo_Animatic.mp4` on the top track, muted, as a timing guide.
2. Lay the voiceover, then replace each STAND-IN segment with your footage. Delete the animatic when done.
3. Put the PNG overlays from `graphics/` on a track above the footage (they're transparent).
   Fade overlays in/out over 0.3 s; use simple cuts or 0.3 s cross-dissolves only.
4. Captions: import `captions/G31_SleepGuardian_Demo.th.srt` (CapCut: Text → Local captions → Import).
   `captions/G31_SleepGuardian_Demo.en.srt` is there if you want English instead.
5. If your timing drifted, nudge the SRT cues in the editor so each caption matches the voice.

## 5. Export & submit checklist

- [ ] Length between **3:00 and 5:00** (aim 4:00)
- [ ] All 4 members' names + "ภาควิชาวิศวกรรมคอมพิวเตอร์ คณะวิศวกรรมศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย" appear (title card + team card + spoken)
- [ ] Shows the real system end-to-end: Node → Gateway → SG90 flag → dashboard → Discord + ThingSpeak
- [ ] No Raspberry Pi, Telegram or PCA9685 in narration, captions or screens
- [ ] No secrets visible in any frame (pause on every screen-recording to check)
- [ ] Export **MP4 H.264, 1080p, 30 fps**
- [ ] Upload to YouTube as **Unlisted**, open the link in a private window to confirm it plays
- [ ] Put the link in the MyCourseVille submission before **Tue 8 Dec 2026 23:59**
