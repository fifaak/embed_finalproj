# SleepGuardian G31 · 3–5 minute demo video kit

Everything the team needs to film and edit the final demo video (rubric VI · Video, 4 pts), due
**Tue 8 Dec 2026 23:59**. Target length **4:00**.

| File | What it is |
|---|---|
| [`SHOT_LIST_AND_CHECKLIST.md`](SHOT_LIST_AND_CHECKLIST.md) | **Start here.** Prep checklist, 23-shot list with times and overlays, backups, edit steps, submit checklist |
| [`VOICEOVER_SCRIPT_TH.md`](VOICEOVER_SCRIPT_TH.md) | Thai voiceover, 42 lines timed to the tenth of a second, grouped by section |
| [`G31_SleepGuardian_Demo_Animatic.mp4`](G31_SleepGuardian_Demo_Animatic.mp4) | Silent 720p preview of the whole 4:00 cut: cards, overlays and captions in place, repo photos standing in (red tag) for shots still to film. Use it as the timing guide track |
| `captions/G31_SleepGuardian_Demo.th.srt` | Thai captions, same timing as the script |
| `captions/G31_SleepGuardian_Demo.en.srt` | English captions (optional) |
| `graphics/card_*.png` | 1920×1080 full-frame cards (white Swiss style, `#2563EB` accent, `#18181B` ink) |
| `graphics/ov_*.png` | 1920×1080 **transparent** overlays: lower-thirds/callouts (`ov_lt_*`, `ov_co_*`) and the chapter bar (`ov_chapter_1..5`) |
| `tools/timeline.py` | Single source of truth: every cue, time and shot |
| `tools/build_video_kit.py` | Rebuilds the script, SRTs, PNGs and animatic from the timeline |

## Structure (4:00)

| Time | Section | Content |
|---|---|---|
| 0:00–0:35 | 01 Problem | Team + university, dorm noise and stale air, market price and privacy, 0 bytes raw audio |
| 0:35–1:15 | 02 Architecture | Dual ESP32-S3, zero Docker. Board 1 node sensors + KY-004, Board 2 gateway + AHT21/ENS160 + SG90 on its own 5 V rail, 2.3 KB on-MCU model |
| 1:15–2:45 | 03 Live demo | Live telemetry on `:80` and `:3000`, mute ISR, SG90 flag + buzzer + Ack, Discord alert, ThingSpeak TLS, SoftAP offline |
| 2:45–3:35 | 04 Results | 3.45 ms ACK p50, 60/60 at 20 Hz, 10/10 dedup, 20/20 backlog in 1.98 s, 14.3 % RAM, 71.9 % on ESC-50 Fold 5, ฿1,850–2,400 |
| 3:35–4:00 | 05 Team | 4 members, roles, GitHub QR |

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
```

Fonts (IBM Plex Sans Thai, Inter, JetBrains Mono) load from Google Fonts, so rendering needs internet.
