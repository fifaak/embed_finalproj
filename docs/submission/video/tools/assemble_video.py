#!/usr/bin/env python3
"""Cut the final demo video from FIFA's VO takes (+ any real footage).

  python3 docs/submission/video/tools/assemble_video.py \
      --vo SleepGuardian_VO_takes.zip            # or a folder with S01.wav ... + manifest.json
      [--footage DIR]                            # S07.mp4, S14.mov ... (any ffmpeg-readable video/image)
      [--out G31_SleepGuardian_Demo.mp4]

Per shot: length = max(target, VO + 0.7 s). Slides/cards get a slow push-in, footage is
scaled/cropped to 1920x1080 and trimmed or frozen to length. Shots still without footage
use the repo stand-in photo with a red STAND-IN tag (so nothing fake slips through
unnoticed). Captions (Thai) are burned in and also written as .srt next to the output.
"""
import argparse, json, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
REPO = KIT.parents[2]
sys.path.insert(0, str(HERE))
from timeline import CUES, SHOTS, SECTIONS  # noqa: E402
import build_video_kit as kit  # noqa: E402

W, H, FPS = 1920, 1080, 30
PAD_IN, PAD_OUT = 0.3, 0.4
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}
IMAGE_EXT = {".png", ".jpg", ".jpeg"}

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:]); raise SystemExit(f"failed: {' '.join(map(str, cmd[:6]))} …")
    return r.stdout

def probe_dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).strip())

def load_vo(src: Path, tmp: Path) -> Path:
    if src.is_file() and src.suffix == ".zip":
        d = tmp / "vo_in"; zipfile.ZipFile(src).extractall(d)
        hits = list(d.rglob("S*.wav"))
        return hits[0].parent if hits else d
    return src

def find_footage(fdir, sid):
    if not fdir:
        return None
    for p in sorted(Path(fdir).glob(f"{sid}*")):
        if p.suffix.lower() in VIDEO_EXT | IMAGE_EXT:
            return p
    return None

# Ken Burns paths for deck slides: (fraction of shot, centre x, centre y, zoom), smoothstep between keys.
KB = {  # only the dense slides move; everything else stays still (FIFA, 7 Dec)
    2:  [(0, .5, .5, 1.0), (.10, .5, .5, 1.0), (.30, .45, .29, 1.45), (.55, .27, .63, 1.5), (.80, .74, .62, 1.45), (1, .5, .5, 1.0)],
    7:  [(0, .5, .5, 1.0), (.10, .5, .5, 1.0), (.28, .5, .32, 1.6), (.48, .5, .52, 1.6), (.68, .27, .76, 1.7), (.86, .72, .76, 1.6), (1, .5, .5, 1.0)],
    11: [(0, .5, .5, 1.0), (.10, .5, .5, 1.0), (.36, .27, .50, 1.6), (.62, .73, .45, 1.6), (.86, .40, .82, 1.6), (1, .5, .5, 1.0)],
}
KB_DEFAULT = [(0, .5, .5, 1.0), (1, .5, .5, 1.0)]

def kb_filter(keys, n, src_label="0:v", out_label="bg"):
    """zoompan with a piecewise smoothstep path; input upscaled to 4K so integer x/y steps stay sub-pixel."""
    F = [max(0, int(round(k[0] * (n - 1)))) for k in keys]
    def pw(i):
        expr = f"{keys[-1][i]}"
        for j in range(len(keys) - 2, -1, -1):
            a, b, f0, f1 = keys[j][i], keys[j + 1][i], F[j], max(F[j + 1], F[j] + 1)
            t = f"(clip((on-{f0})/{f1 - f0},0,1))"
            expr = f"if(lt(on,{f1}),{a}+({b}-{a})*{t}*{t}*(3-2*{t}),{expr})"
        return expr
    z = pw(3)
    x = f"clip(({pw(1)})*iw-iw/zoom/2,0,iw-iw/zoom)"
    y = f"clip(({pw(2)})*ih-ih/zoom/2,0,ih-ih/zoom)"
    return (f"[{src_label}]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
            f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},trim=duration={n / FPS:.3f},setsar=1[{out_label}]")

def caption_png(text, path):
    return kit.page(f'<div style="position:absolute;left:0;right:0;bottom:46px;text-align:center"><span class="th" '
                    f'style="display:inline-block;max-width:1560px;background:rgba(24,24,27,.82);color:#fff;font-size:40px;'
                    f'line-height:1.45;padding:10px 28px;white-space:pre-line">{text}</span></div>', transparent=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vo", required=True); ap.add_argument("--footage", default=str(KIT / "footage")); ap.add_argument("--music", help="background bed, e.g. docs/checkpoint/SleepGuardian_bgm_original.mp3 (original, royalty-free)")
    ap.add_argument("--out", default=str(KIT / "G31_SleepGuardian_Demo.mp4"))
    ap.add_argument("--tight", action="store_true", help="slides/cards follow the VO length instead of the scripted slot")
    ap.add_argument("--captions", help='JSON {"S01": {"th": [...], "en": [...]}} to replace a shot\'s captions when the take differs from the script')
    ap.add_argument("--no-burn", action="store_true", help="don't burn captions (SRT only)")
    ap.add_argument("--skip-vo", default="", help="comma list of shots whose take is dropped (no VO, no captions, 3 s hold), e.g. S11")
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="sgcut_"))
    vodir = load_vo(Path(a.vo), tmp)
    co = Path(a.captions) if a.captions else vodir / "captions_override.json"
    cap_over = json.loads(co.read_text(encoding="utf-8")) if co.exists() else {}

    # ---- plan
    plan, t, missing_vo, standins = [], 0.0, [], []
    skip = {x.strip() for x in a.skip_vo.split(",") if x.strip()}
    for (s0, s1, sid, bg, ov, note) in SHOTS:
        cues = [] if sid in skip else [c for c in CUES if s0 <= c[0] < s1]
        wav = vodir / f"{sid}.wav"
        vlen = probe_dur(wav) if wav.exists() and sid not in skip else 0.0
        if sid in skip:
            s1 = s0 + 3.0
        if cues and not wav.exists():
            missing_vo.append(sid)
        target = s1 - s0
        if vlen and a.tight and not bg.startswith("asset:"):
            # slides/cards: follow the real VO, keep only a short breath after it
            dur = max(vlen + PAD_IN + 0.8, min(target, vlen + PAD_IN + 1.6))
        else:
            dur = max(target, vlen + PAD_IN + PAD_OUT) if vlen else target
        # captions: spread each cue over the take in proportion to its scripted slot
        caps = []
        if sid in cap_over:
            cues = [(cues[0][0] if cues else s0, cues[-1][1] if cues else s1, " ".join(cap_over[sid]["th"]),
                     " ".join(cap_over[sid].get("en", [])))]
        if cues:
            span0, span1 = cues[0][0], cues[-1][1]
            speak = (vlen if vlen else (span1 - span0))
            off = PAD_IN if vlen else (span0 - s0)
            for c in cues:
                ca = off + (c[0] - span0) / (span1 - span0) * speak
                cb = off + (c[1] - span0) / (span1 - span0) * speak
                caps.append((ca, min(cb, dur), c[2], c[3] if len(c) > 3 else ""))
        foot = find_footage(a.footage, sid)
        if bg.startswith("asset:") and not foot:
            standins.append(sid)
        plan.append(dict(sid=sid, bg=bg, ov=ov, start=t, dur=dur, wav=wav if vlen else None, caps=caps, foot=foot,
                         chapter=next((s[0] for s in SECTIONS if s[1] <= s0 < s[2]), SECTIONS[-1][0])))
        t += dur

    # ---- caption + tag PNGs
    jobs = {}
    for p in plan:
        for i, (_, _, txt, _) in enumerate(p["caps"]):
            jobs[f"ov_cap_{p['sid']}_{i}"] = caption_png(kit.wrap_th(txt), None)
    jobs["ov_standin"] = kit.page('<div style="position:absolute;right:60px;top:120px;background:#DC2626;color:#fff;font-weight:600;'
                                  'font-size:26px;padding:10px 18px">STAND-IN · replace with real footage</div>', transparent=True)
    kit.render(jobs, tmp / "png")

    # ---- per-shot segments
    segs = []
    for p in plan:
        out = tmp / f"{p['sid']}.mp4"; d = p["dur"]; n = int(round(d * FPS))
        inputs, filt = [], []
        if p["foot"] and p["foot"].suffix.lower() in VIDEO_EXT:
            inputs += ["-i", str(p["foot"])]
            filt.append(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
                        f"tpad=stop_mode=clone:stop_duration={d},trim=duration={d},setsar=1[bg]")
        else:
            if p["foot"]:
                img = p["foot"]
            elif p["bg"].startswith("slide:"):
                img = KIT / "graphics/slides" / f"slide_{int(p['bg'][6:]):02d}.png"
            elif p["bg"].startswith("card:"):
                img = KIT / "graphics" / f"card_{p['bg'][5:]}.png"
            else:
                img = REPO / p["bg"].split(":", 1)[1]
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", str(img)]
            keys = KB.get(int(p["bg"][6:]), KB_DEFAULT) if p["bg"].startswith("slide:") and not p["foot"] else KB_DEFAULT
            if p["foot"] and p["foot"].suffix.lower() in IMAGE_EXT:
                keys = [(0, .5, .5, 1.0), (1, .5, .5, 1.05)]  # photos/screenshots keep a slight push-in
            filt.append(kb_filter(keys, max(n, 2)))
        layers = []
        if p["bg"].startswith("asset:"):
            layers.append((KIT / "graphics" / f"ov_chapter_{p['chapter']}.png", 0, d))
            if p["ov"]:
                layers.append((KIT / "graphics" / f"ov_{p['ov']}.png", 0.4, d))
            if not p["foot"]:
                layers.append((tmp / "png" / "ov_standin.png", 0, d))
        if not a.no_burn:
            for i, (ca, cb, _, _) in enumerate(p["caps"]):
                layers.append((tmp / "png" / f"ov_cap_{p['sid']}_{i}.png", ca, cb))
        last = "bg"
        for j, (png, s, e) in enumerate(layers, start=1):
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d:.3f}", "-i", str(png)]
            filt.append(f"[{last}][{j}:v]overlay=0:0:enable='between(t,{s:.3f},{e:.3f})'[v{j}]"); last = f"v{j}"
        ai = len(layers) + 1
        if p["wav"]:
            inputs += ["-i", str(p["wav"])]
            filt.append(f"[{ai}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(PAD_IN*1000)}:all=1,apad,atrim=duration={d}[a]")
        else:
            inputs += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
            filt.append(f"[{ai}:a]atrim=duration={d}[a]")
        filt.append(f"[{last}]format=yuv420p,fade=t=in:st=0:d=0.25,fade=t=out:st={max(0,d-0.25):.3f}:d=0.25[v]")
        run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]",
             "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
             "-t", f"{d:.3f}", str(out)])
        segs.append(out); print(f"  {p['sid']}  {d:5.1f}s  {'VO' if p['wav'] else '--'}  {'footage' if p['foot'] else p['bg']}")

    lst = tmp / "segs.txt"; lst.write_text("".join(f"file '{s}'\n" for s in segs))
    joined = tmp / "joined.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)])
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    if a.music:
        # loop the bed with 3 s cross-fades, -17 dB, ducked under the VO (sidechain), 5 s fade-out
        total_d = probe_dur(joined); md = probe_dur(Path(a.music)); n_loops = int(total_d // max(md - 3, 1)) + 1
        mins = sum((["-i", a.music] for _ in range(n_loops + 1)), [])
        chain = "[1:a]" if n_loops == 0 else ""
        fc = ""; last = "1:a"
        for k in range(n_loops):
            fc += f"[{last}][{k + 2}:a]acrossfade=d=3:c1=tri:c2=tri[x{k}];"; last = f"x{k}"
        fc += (f"[{last}]atrim=0:{total_d + 0.5:.2f},afade=t=in:d=1.5,afade=t=out:st={total_d - 4.5:.2f}:d=5,aresample=48000,"
               f"aformat=channel_layouts=stereo,volume=-17dB[m];[0:a]asplit=2[vo][key];"
               f"[m][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
               f"[vo][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), *mins, "-filter_complex", fc,
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    else:
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), "-af", "loudnorm=I=-16:TP=-1.5", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])

    srt, srt_en, n = [], [], 0
    for p in plan:
        for ca, cb, txt, en in p["caps"]:
            n += 1; tc = f"{kit.ts(p['start']+ca)} --> {kit.ts(p['start']+cb)}"
            srt.append(f"{n}\n{tc}\n{kit.wrap_th(txt)}\n"); srt_en.append(f"{n}\n{tc}\n{en}\n")
    out.with_suffix(".th.srt").write_text("\n".join(srt), encoding="utf-8")
    out.with_suffix(".en.srt").write_text("\n".join(srt_en), encoding="utf-8")
    total = probe_dur(out)
    print(f"\n{out}  {int(total//60)}:{total%60:04.1f}  ({out.stat().st_size/1e6:.1f} MB)")
    if not 180 <= total <= 300: print("WARNING: outside the 3:00-5:00 window")
    if missing_vo: print("Missing VO:", ", ".join(missing_vo))
    if standins: print("Still stand-in (no footage):", ", ".join(standins))
    shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
