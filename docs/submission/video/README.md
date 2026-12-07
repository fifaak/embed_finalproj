# SleepGuardian G31 · 3–5 minute demo video kit

Everything the team needs to film and edit the final demo video (rubric VI · Video, 4 pts), due
**Tue 8 Dec 2026 23:59**. Target length **4:00**.

The video follows the 12-slide deck (`../G31_SleepGuardian_Slides.pdf`) and **FIFA narrates all of it**.

| File | What it is |
|---|---|
| [`VO_RECORDER.html`](VO_RECORDER.html) | **FIFA starts here.** Open in Chrome, record one take per shot (S01–S22) with the script and a pacing highlight on screen, then "ดาวน์โหลดทั้งหมด (.zip)" |
| [`SHOT_LIST_AND_CHECKLIST.md`](SHOT_LIST_AND_CHECKLIST.md) | Workflow, prep checklist, 22-shot list (which are slides, which need filming), backups, submit checklist |
| [`VOICEOVER_SCRIPT_TH.md`](VOICEOVER_SCRIPT_TH.md) | The same 40 Thai lines as a timed table |
| [`FIFA_PRESENTATION_SCRIPT_TH.md`](FIFA_PRESENTATION_SCRIPT_TH.md) | FIFA's solo 10-minute script for presentation day, slide by slide |
| [`G31_SleepGuardian_Demo_Animatic.mp4`](G31_SleepGuardian_Demo_Animatic.mp4) | Silent 720p preview of the 4:00 cut with stand-ins (red tag) for shots still to film |
| `captions/*.srt` | Thai and English captions on the scripted timing (the assembler writes a fresh .srt matched to the real takes) |
| `graphics/slides/slide_01..12.png` | Deck pages at 1920×1080 |
| `graphics/card_end.png` | End card with GitHub QR |
| `graphics/ov_*.png` | Transparent 1920×1080 overlays: callouts (`ov_lt_*`, `ov_co_*`) and the 6-section chapter bar matching the deck (`ov_chapter_1..6`) |
| `tools/timeline.py` | Single source of truth: every line, time and shot |
| `tools/build_video_kit.py` | Rebuilds script, SRTs, slide PNGs, overlays and the animatic |
| `tools/build_vo_recorder.py` | Rebuilds `VO_RECORDER.html` from the timeline |
| `tools/assemble_video.py` | Cuts the final MP4 from the VO .zip + footage clips |

## Structure (4:00, same six tracks as the deck)

| Time | Section | Slides / shots |
|---|---|---|
| 0:00–0:35 | โจทย์ & เป้าหมาย | Slide 1, boxes on the desk, slide 2 |
| 0:35–1:00 | สถาปัตยกรรม | Slides 3–4 |
| 1:00–1:30 | ฮาร์ดแวร์ & Embedded | Slide 5, Board 2 + SG90 power footage, slide 6 |
| 1:30–1:50 | TinyML & Logic | Slide 7 |
| 1:50–3:10 | ระบบจริง & Demo | Slide 9, then live: `:80`, `:3000`, mute ISR, SG90 flag + Ack, Discord, ThingSpeak card, 3-node benchmark |
| 3:10–4:00 | ผลทดสอบ & สรุป | Slides 10–12, end card with QR |

## Facts used (do not change without changing the source)

All numbers come from `docs/metrics/benchmark_results.json` and `ml/benchmark_report.json`.
Two points were checked against the firmware and the ML report:

- **Flag + Discord trigger:** the gateway raises the SG90 flag and queues the Discord alert when the node reports
  `talking_alarm` with confidence ≥ 0.80 in ≥ 20 of the last 30 s (`firmware/src/gateway_main.cpp`,
  `GW_ALARM_*` in `gateway_config.h`). There is no eCO₂ alert in the firmware, so the video doesn't claim one.
- **Discord** uses the Bot API (`discord.com/api/v10/channels/<id>/messages`) over CA-verified HTTPS, not a webhook.
- **ML:** 71.9 % accuracy / macro-F1 0.719 is on the **unseen, fully real ESC-50 Fold 5** set (n=114). Training used
  about 50 % real and 50 % synthetic audio, so the video says "tested on real audio", not "trained on 100 % real audio".

## Rebuild

```bash
pip install pillow qrcode          # plus node + playwright (chromium) and ffmpeg
python3 docs/submission/video/tools/build_video_kit.py            # everything (≈1 min)
python3 docs/submission/video/tools/build_video_kit.py --no-animatic
python3 docs/submission/video/tools/build_vo_recorder.py            # after build_video_kit (needs slide PNGs)
python3 docs/submission/video/tools/assemble_video.py --vo SleepGuardian_VO_takes.zip --footage clips/
```

Fonts (IBM Plex Sans Thai, Inter, JetBrains Mono) load from Google Fonts, so rendering needs internet.
