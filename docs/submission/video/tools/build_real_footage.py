#!/usr/bin/env python3
"""Cut FIFA's real-hardware clips (8 Dec 2026) into per-shot footage for assemble_video.py.

Inputs : footage/raw_real/*.mp4 (phone + screen recordings, untouched)
         footage/sim3d/*.mp4    (3D-simulation clips kept for S06, S13, S14)
Outputs: footage/S02, S06, S07, S08, S12, S13, S14, S15, S16, S18 .mp4 (1920x1080, 30 fps, no audio)

Every real shot carries a "REAL HARDWARE" badge; the 3D shots get their old badge
(which said the real demo would only happen on presentation day) covered by a plain
"3D SIMULATION" badge in the same spot.
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
FOOT = KIT / "footage"
RAW = FOOT / "raw_real"
SIM = FOOT / "sim3d"
FONTS = REPO / "docs/assets/fonts"
W, H, FPS = 1920, 1080, 30
BADGE_BOX = (1346, 1001, 1892, 1054)  # where record_3d_demo.js drew its badge


def run(cmd):
    subprocess.run(cmd, check=True)


def badge(path: Path, text: str, fill: str, dot: str | None) -> Path:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = BADGE_BOX
    d.rectangle(BADGE_BOX, fill=fill)
    f = ImageFont.truetype(str(FONTS / "IBMPlexSansThai-SemiBold.ttf"), 25)
    tw = d.textlength(text, font=f)
    pad = 40 if dot else 0
    tx = x0 + (x1 - x0 - tw - pad) / 2 + pad
    ty = y0 + (y1 - y0) / 2
    if dot:
        cx, cy = tx - 22, ty
        d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=dot)
    d.text((tx, ty), text, font=f, fill="#FFFFFF", anchor="lm")
    im.save(path)
    return path


def enc(args_in: list[str], filt: str, out: Path, dur: float):
    run(["ffmpeg", "-y", "-loglevel", "error", *args_in, "-filter_complex", filt, "-map", "[v]", "-an",
         "-r", str(FPS), "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", str(out)])


FIT = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}"


def real(src: Path, out: Path, ss: float, dur: float, speed: float = 1.0, extra: str = ""):
    """Landscape clip -> 1920x1080 with the REAL badge."""
    pts = f"setpts=(PTS-STARTPTS)/{speed}," if speed != 1.0 else "setpts=PTS-STARTPTS,"
    enc(["-ss", f"{ss}", "-i", str(src), "-loop", "1", "-i", str(B_REAL)],
        f"[0:v]{pts}{FIT}{extra}[b];[b][1:v]overlay=0:0:shortest=1[v]", out, dur)


def main():
    global B_REAL
    tmp = Path(tempfile.mkdtemp(prefix="sgreal_"))
    B_REAL = badge(tmp / "b_real.png", "REAL HARDWARE · บอร์ดจริง", "#18181B", "#22C55E")
    b_sim = badge(tmp / "b_sim.png", "3D SIMULATION · ระบบจำลอง", "#2563EB", None)

    # S02 both finished boxes on the desk
    real(RAW / "phone_S02.mp4", FOOT / "S02.mp4", 0.0, 8.0)
    # S07 gateway box (Board 2) opened: ESP32-S3 + env sensor + SG90
    real(RAW / "phone_S07.mp4", FOOT / "S07.mp4", 1.5, 8.5)
    # S08 vertical phone clip of the SG90 + 9 V input: blurred fill behind the upright frame
    enc(["-i", str(RAW / "phone_S08.mp4"), "-loop", "1", "-i", str(B_REAL)],
        f"[0:v]setpts=PTS-STARTPTS,fps={FPS},split[a][b];"
        f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:2,eq=brightness=-0.08[bg];"
        f"[b]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1[c];[c][1:v]overlay=0:0:shortest=1[v]",
        FOOT / "S08.mp4", 6.9)
    # S06 node: real white box (Board 1) -> cross-fade into the 3D x-ray of the same node
    n_real = tmp / "s06_real.mp4"
    real(RAW / "EXTRA_node_box.mp4", n_real, 2.5, 4.6)
    sim6 = tmp / "s06_sim.mp4"
    enc(["-ss", "2.4", "-i", str(SIM / "S06.mp4"), "-loop", "1", "-i", str(b_sim)],
        f"[0:v]setpts=PTS-STARTPTS,{FIT}[b];[b][1:v]overlay=0:0:shortest=1[v]", sim6, 5.4)
    enc(["-i", str(n_real), "-i", str(sim6)],
        "[0:v][1:v]xfade=transition=fade:duration=0.6:offset=4.0[v]", FOOT / "S06.mp4", 9.4)
    # S12 real gateway dashboard (node-01 physical, live values, talking_alarm appears)
    real(RAW / "REAL_live.mp4", FOOT / "S12.mp4", 4.0, 10.0)
    # S13 / S14 stay 3D, re-badged
    for s in ("S13", "S14"):
        src = SIM / f"{s}.mp4"
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(src)], capture_output=True, text=True).stdout)
        enc(["-i", str(src), "-loop", "1", "-i", str(b_sim)],
            f"[0:v]{FIT}[b];[b][1:v]overlay=0:0:shortest=1[v]", FOOT / f"{s}.mp4", dur)
    # S15 real closed loop: alarm -> flag up (~21 s) -> ack on the web -> flag down (~35 s), 1.1x
    real(RAW / "REAL_flag.mp4", FOOT / "S15.mp4", 16.0, 19.9, speed=1.1)
    # S16 real Discord channel, slowed so the 4 s scroll fills the line
    real(RAW / "REAL_discord.mp4", FOOT / "S16.mp4", 0.0, 7.4, speed=0.55)
    # S18 real run_benchmark.py terminal (zoomed on the result lines) -> benchmark card
    term = tmp / "s18_term.mp4"
    enc(["-ss", "2.0", "-i", str(RAW / "REAL_bench.mp4"), "-loop", "1", "-i", str(B_REAL)],
        f"[0:v]setpts=(PTS-STARTPTS)/3,crop=1240:156:0:20,scale=1800:-2:flags=lanczos,fps={FPS},tpad=stop_mode=clone:stop_duration=3,"
        f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=white,"
        f"drawtext=fontfile={FONTS / 'IBMPlexMono-Medium.ttf'}:text='REAL RUN  ·  python3 scripts/run_benchmark.py  ·  node-01 + 2 sim nodes':"
        f"x=60:y=(h-th)/2-170:fontsize=30:fontcolor=0x2563EB,setsar=1[b];[b][1:v]overlay=0:0:shortest=1[v]",
        term, 5.6)
    card = tmp / "s18_card.mp4"
    enc(["-loop", "1", "-framerate", str(FPS), "-i", str(KIT / "graphics/card_benchmark.png")],
        f"[0:v]{FIT}[v]", card, 7.0)
    enc(["-i", str(term), "-i", str(card)],
        "[0:v][1:v]xfade=transition=fade:duration=0.6:offset=5.0[v]", FOOT / "S18.mp4", 12.0)
    print("real footage ->", FOOT)


if __name__ == "__main__":
    main()
