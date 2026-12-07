#!/usr/bin/env python3
"""Build VO_RECORDER.html: a single-file page FIFA opens in Chrome to record the
voiceover one shot at a time. Takes are kept in the browser (IndexedDB) and exported
as one .zip of WAV files + manifest.json, which assemble_video.py turns into the video.

  python3 docs/submission/video/tools/build_vo_recorder.py
"""
import base64, io, json, sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
REPO = KIT.parents[2]
sys.path.insert(0, str(HERE))
from timeline import CUES, SHOTS, SECTIONS  # noqa: E402

def thumb(path: Path, w=1280) -> str:
    im = Image.open(path).convert("RGB")
    im.thumbnail((w, w * 9 // 16 + 200))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def section_of(t):
    for sid, a, b, th, en in SECTIONS:
        if a <= t < b:
            return sid, th
    return SECTIONS[-1][0], SECTIONS[-1][3]

takes = []
for a, b, sid, bg, ov, note in SHOTS:
    lines = [{"t": round(c[0] - a, 2), "d": round(c[1] - c[0], 2), "th": c[2], "en": c[3]} for c in CUES if a <= c[0] < b]
    if not lines:
        continue
    if bg.startswith("slide:"):
        n = int(bg[6:]); img = thumb(KIT / "graphics/slides" / f"slide_{n:02d}.png"); where = f"สไลด์หน้า {n}"; film = False
    elif bg.startswith("card:"):
        img = thumb(KIT / "graphics" / f"card_{bg[5:]}.png"); where = "End card" if bg == "card:end" else "การ์ดผลทดสอบจริง"; film = False
    else:
        import build_video_kit as kit
        fs = kit.footage_still(sid)
        if fs:
            img = thumb(fs); where = "3D demo (พร้อมแล้ว)" if note.startswith("3D SIM") else "ภาพจริง (พร้อมแล้ว)"; film = False
        else:
            img = thumb(REPO / bg.split(":", 1)[1]); where = "ฟุตเทจจริง (ภาพนี้เป็นภาพแทน)"; film = True
    sec, secname = section_of(a)
    takes.append({"id": sid, "start": a, "target": round(b - a, 2), "where": where, "film": film,
                  "note": note, "section": sec, "sectionName": secname, "img": img, "lines": lines})

html = (HERE / "vo_recorder_template.html").read_text(encoding="utf-8")
html = html.replace("/*__TAKES__*/[]", json.dumps(takes, ensure_ascii=False))
out = KIT / "VO_RECORDER.html"
out.write_text(html, encoding="utf-8")
print(f"{out} ({out.stat().st_size/1e6:.1f} MB, {len(takes)} takes)")
