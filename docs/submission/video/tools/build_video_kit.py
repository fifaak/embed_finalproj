#!/usr/bin/env python3
"""Build the SleepGuardian G31 demo-video kit from timeline.py.

Outputs (relative to docs/submission/video/):
  graphics/*.png                         1920x1080 cards (white) + transparent overlays
  captions/G31_SleepGuardian_Demo.th.srt Thai captions
  captions/G31_SleepGuardian_Demo.en.srt English captions
  VOICEOVER_SCRIPT_TH.md                 timed Thai script (generated)
  G31_SleepGuardian_Demo_Animatic.mp4    silent 720p timing preview with stand-in images

Needs: python3 + Pillow + qrcode, node + playwright (chromium), ffmpeg.
Fonts load from Google Fonts (IBM Plex Sans Thai + Inter), so the render needs internet.

  python3 docs/submission/video/tools/build_video_kit.py [--no-animatic]
"""
import base64, json, os, re, subprocess, sys, tempfile, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
REPO = KIT.parents[2]
sys.path.insert(0, str(HERE))
from timeline import CUES, SHOTS, SECTIONS, TOTAL  # noqa: E402

GFX = KIT / "graphics"
CAP = KIT / "captions"
BLUE, INK, MUTED, LINE, LINE2, RED, GREEN = "#2563EB", "#18181B", "#71717A", "#E4E4E7", "#F4F4F5", "#DC2626", "#059669"
GITHUB = "github.com/fifaak/embed_finalproj"

# ------------------------------------------------------------------ helpers
def data_uri(path: Path) -> str:
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml"}[path.suffix.lower()]
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()

LOGO = data_uri(REPO / "docs/assets/brand/sleepguardian_logo.svg")

def qr_uri(text: str) -> str:
    import io, qrcode
    q = qrcode.QRCode(border=0, box_size=20, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(text); q.make(fit=True)
    img = q.make_image(fill_color=INK, back_color="white")
    buf = io.BytesIO(); img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

BASE_CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@300;400;500;600;700&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden}}
body{{font-family:'Inter','IBM Plex Sans Thai',sans-serif;color:{INK};-webkit-font-smoothing:antialiased}}
.th{{font-family:'IBM Plex Sans Thai','Inter',sans-serif}}
.mono{{font-family:'JetBrains Mono',ui-monospace,monospace}}
.card{{position:absolute;inset:0;background:#fff;padding:120px 140px}}
.eyebrow{{color:{BLUE};font-weight:600;font-size:26px;letter-spacing:.14em;text-transform:uppercase}}
.muted{{color:{MUTED}}}
.blue{{color:{BLUE}}}
.hair{{height:1px;background:{LINE};}}
.mark{{position:absolute;top:56px;right:70px;display:flex;align-items:center;gap:14px;font-weight:600;font-size:24px}}
.mark img{{width:40px;height:40px}}
.foot{{position:absolute;left:140px;right:140px;bottom:64px;display:flex;justify-content:space-between;font-size:22px;color:{MUTED}}}
.stat .v{{font-weight:700;font-size:104px;letter-spacing:-.03em;line-height:1}}
.stat .l{{font-size:30px;margin-top:18px;line-height:1.35}}
.stat .s{{font-size:24px;color:{MUTED};margin-top:8px;line-height:1.4}}
.dim{{opacity:.22}}
.v small{{font-size:.45em;font-weight:600;margin-left:8px;letter-spacing:0}}
"""

def brand_mark():
    return f'<div class="mark"><img src="{LOGO}"><span>SleepGuardian</span><span class="muted" style="font-weight:500">· G31</span></div>'

def foot(left="2110366 CEDT Embedded Systems · Final Project 2026", right="Team G31 · Chulalongkorn University"):
    return f'<div class="foot"><span>{left}</span><span>{right}</span></div>'

def page(body: str, transparent=False) -> str:
    bg = "transparent" if transparent else "#fff"
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE_CSS} html,body{{background:{bg}}}</style></head><body>{body}</body></html>"

# ------------------------------------------------------------------ full-frame cards
def card_title():
    return page(f"""<div class="card">
  <div style="display:flex;align-items:center;gap:22px"><img src="{LOGO}" style="width:84px"><div class="eyebrow">2110366 CEDT Embedded Systems · Final Project 2026</div></div>
  <div style="margin-top:120px;font-weight:800;font-size:200px;letter-spacing:-.045em;line-height:.95">Sleep<span class="blue">Guardian</span></div>
  <div class="th" style="margin-top:44px;font-size:48px;font-weight:500;line-height:1.35">ระบบดูแลเสียงรบกวนและคุณภาพอากาศในห้องนอนหอพัก</div>
  <div style="margin-top:18px;font-size:34px" class="muted">Privacy-first · Dual ESP32-S3 · Zero Docker · On-MCU TinyML</div>
  <div class="hair" style="position:absolute;left:140px;right:140px;bottom:200px"></div>
  <div class="th" style="position:absolute;left:140px;bottom:96px;font-size:34px;line-height:1.5">
    <b>Team G31</b> <span class="muted">· ภาควิชาวิศวกรรมคอมพิวเตอร์ คณะวิศวกรรมศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย</span></div>
</div>""")

def card_cost():
    return page(f"""<div class="card">{brand_mark()}
  <div class="eyebrow">01 · Problem</div>
  <div class="th" style="font-size:72px;font-weight:700;margin-top:28px;letter-spacing:-.01em">แพง และส่งข้อมูลออกนอกห้อง</div>
  <div style="display:flex;gap:140px;margin-top:150px">
    <div class="stat"><div class="v muted">฿2,600–5,500</div><div class="l th">อุปกรณ์ในตลาด</div><div class="s th">หลายรุ่นพึ่งคลาวด์ตลอดเวลา</div></div>
    <div style="width:1px;background:{LINE}"></div>
    <div class="stat"><div class="v blue">0 Bytes</div><div class="l th">เสียงดิบที่ SleepGuardian เก็บ</div><div class="s th">ประมวลผลบนชิป แล้ว memset(0) ทิ้งทันที</div></div>
  </div>
  {foot()}
</div>""")

def card_architecture():
    svg = data_uri(REPO / "docs/assets/charts/diagram_arch_editorial.svg")
    return page(f"""<div class="card">{brand_mark()}
  <div class="eyebrow">02 · Architecture</div>
  <div style="font-size:72px;font-weight:700;margin-top:28px;letter-spacing:-.02em">Dual ESP32-S3 <span class="muted" style="font-weight:500">· Zero Docker</span></div>
  <img src="{svg}" style="position:absolute;left:100px;top:300px;width:1720px">
  {foot()}
</div>""")

def card_measured():
    return page(f"""<div class="card">{brand_mark()}
  <div class="eyebrow">04 · Results</div>
  <div class="th" style="font-size:120px;font-weight:700;margin-top:250px;letter-spacing:-.02em;line-height:1.1">วัดจากฮาร์ดแวร์จริง</div>
  <div style="font-size:34px;margin-top:36px" class="muted mono">docs/metrics/benchmark_results.json · ml/benchmark_report.json</div>
  {foot()}
</div>""")

def stat_row(items, active, shown):
    cells = []
    for i, (v, l, s) in enumerate(items):
        cls = "" if i in shown else "dim"
        color = BLUE if i in active else INK
        cells.append(f'<div class="stat {cls}" style="flex:1"><div class="v" style="color:{color};font-size:96px;white-space:nowrap">{v}</div>'
                     f'<div class="l th">{l}</div><div class="s th">{s}</div></div>')
    return f'<div style="display:flex;gap:48px;margin-top:190px">' + "".join(cells) + "</div>"

KPI_REL = [
    ("3.45<small>ms</small>", "Commit → ACK (p50)", "p95 3.72 ms · n=71 · node-01"),
    ("60/60", "3 โหนดพร้อมกัน @ 20 Hz", "0.0% loss · RTT p50 68.23 ms"),
    ("10/10", "ตัดแพ็กเก็ตซ้ำ", "out-of-order seq 32→31: PASS"),
    ("20/20", "Backlog replay", "ครบใน 1.98 s"),
    ("14.3%", "Gateway RAM", "Flash 33.5% · PSRAM free 8,196 KB"),
]
REL_STEPS = [({0}, {0}), ({1}, {0, 1}), ({2, 3}, {0, 1, 2, 3}), ({4}, {0, 1, 2, 3, 4})]

def card_kpi_reliability(step):
    active, shown = REL_STEPS[step]
    return page(f"""<div class="card">{brand_mark()}
  <div class="eyebrow">04 · Reliability & Resources</div>
  <div style="font-size:64px;font-weight:700;margin-top:28px;letter-spacing:-.02em">E4 reliable comms <span class="muted" style="font-weight:500">· real hardware</span></div>
  {stat_row(KPI_REL, active, shown)}
  {foot(left="Source: docs/metrics/benchmark_results.json (6 Dec 2026)")}
</div>""")

def card_kpi_ai(step):
    hi = BLUE
    second = "" if step >= 1 else "dim"
    return page(f"""<div class="card">{brand_mark()}
  <div class="eyebrow">04 · On-device AI · sg-mlp24-esc50-v1</div>
  <div class="th" style="font-size:64px;font-weight:700;margin-top:28px">ทดสอบบนเสียงจริง ESC-50 Fold 5 <span class="muted" style="font-weight:500">(n=114, ไม่ใช้เทรน)</span></div>
  <div style="display:flex;gap:90px;margin-top:130px;align-items:flex-end">
    <div class="stat"><div class="v" style="color:{hi};font-size:180px">71.9%</div><div class="l th">Accuracy · Macro-F1 0.719</div></div>
    <div class="stat {second}"><div class="v" style="font-size:96px">2.16×</div><div class="l th">เทียบเดาสุ่ม 33.3%</div></div>
    <div class="stat {second}"><div class="v" style="font-size:96px">86%</div><div class="l th">Recall เสียงกรน</div></div>
    <div class="stat {second}"><div class="v" style="font-size:96px">2.3 KB</div><div class="l th">579 params · on-MCU</div></div>
  </div>
  {foot(left="Source: ml/benchmark_report.json · training mix ≈ 50% real ESC-50 + 50% synthetic; test set 100% real")}
</div>""")

def card_kpi_cost():
    def bar(label, lo, hi, color, note):
        scale = 1500 / 5500
        return (f'<div style="margin-top:56px"><div class="th" style="font-size:30px;margin-bottom:16px">{label} <span class="muted">· {note}</span></div>'
                f'<div style="position:relative;height:30px;background:{LINE2}"><div style="position:absolute;left:{lo*scale}px;width:{(hi-lo)*scale}px;height:30px;background:{color}"></div></div></div>')
    return page(f"""<div class="card">{brand_mark()}
  <div class="eyebrow">04 · Cost</div>
  <div style="display:flex;align-items:baseline;gap:40px;margin-top:60px">
    <div style="font-size:150px;font-weight:800;letter-spacing:-.04em" class="blue">฿1,850–2,400</div>
    <div class="th" style="font-size:40px">ต้นทุนต้นแบบทั้งระบบ</div></div>
  <div style="width:1500px;margin-top:40px">
    {bar("SleepGuardian (2 บอร์ด)", 1850, 2400, BLUE, "฿1,850–2,400")}
    {bar("อุปกรณ์ในตลาด", 2600, 5500, "#A1A1AA", "฿2,600–5,500")}
  </div>
  {foot()}
</div>""")

TEAM = [
    ("6833211521", "นายภัทรดนัย อัคราช", "Project Manager & Test Lead"),
    ("6833028021", "นายจิรณินท์ พิริยะวัฒน์", "Embedded Hardware Assembly & Wiring"),
    ("6833072621", "นายณภัทร ศรวิชัย", "System Architect, Circuit Blueprint & On-Device ML"),
    ("6833249421", "นายศรวัสย์ ศรีสาคร", "Enclosure, Mechanical Integration & 3D Modeling"),
]

def card_team(step):
    cols = []
    for i, (sid, name, role) in enumerate(TEAM):
        c = BLUE if i == step else INK
        bar = BLUE if i == step else LINE
        cols.append(f'<div style="flex:1;border-top:4px solid {bar};padding-top:34px">'
                    f'<div class="mono" style="font-size:24px;color:{MUTED}">{sid}</div>'
                    f'<div class="th" style="font-size:36px;font-weight:600;margin-top:16px;color:{c};line-height:1.3;white-space:nowrap">{name}</div>'
                    f'<div style="font-size:26px;margin-top:14px;line-height:1.4" class="muted">{role}</div></div>')
    return page(f"""<div class="card">{brand_mark()}
  <div class="eyebrow">05 · Team G31</div>
  <div class="th" style="font-size:64px;font-weight:700;margin-top:28px">ภาควิชาวิศวกรรมคอมพิวเตอร์ คณะวิศวกรรมศาสตร์</div>
  <div class="th muted" style="font-size:44px;margin-top:10px">จุฬาลงกรณ์มหาวิทยาลัย · CEDT Embedded Systems 2026</div>
  <div style="display:flex;gap:56px;margin-top:150px">{''.join(cols)}</div>
  {foot()}
</div>""")

def card_end():
    return page(f"""<div class="card">
  <div style="display:flex;align-items:center;gap:22px"><img src="{LOGO}" style="width:84px"><div class="eyebrow">Team G31 · Chulalongkorn University</div></div>
  <div style="margin-top:150px;font-weight:800;font-size:150px;letter-spacing:-.045em;line-height:1">Sleep<span class="blue">Guardian</span></div>
  <div class="th" style="font-size:64px;font-weight:600;margin-top:40px">ขอบคุณครับ</div>
  <div class="mono" style="font-size:40px;margin-top:120px">{GITHUB}</div>
  <div class="muted" style="font-size:26px;margin-top:14px">Source code · firmware · dashboard · benchmarks · report</div>
  <img src="{qr_uri('https://' + GITHUB)}" style="position:absolute;right:140px;bottom:140px;width:360px;height:360px">
  <div class="muted" style="position:absolute;right:140px;bottom:90px;width:360px;text-align:center;font-size:22px">Scan for GitHub</div>
</div>""")

# ------------------------------------------------------------------ transparent overlays
def lower_third(eyebrow, title, sub, eyebrow_color=BLUE):
    return page(f"""<div style="position:absolute;left:90px;bottom:250px;max-width:1300px;background:rgba(255,255,255,.96);
  border-left:8px solid {eyebrow_color};padding:30px 44px 32px 38px;box-shadow:0 10px 40px rgba(24,24,27,.12)">
  <div style="color:{eyebrow_color};font-weight:600;font-size:22px;letter-spacing:.14em;text-transform:uppercase">{eyebrow}</div>
  <div class="th" style="font-size:46px;font-weight:700;margin-top:8px;line-height:1.25">{title}</div>
  <div class="mono" style="font-size:24px;margin-top:12px;color:{MUTED};line-height:1.5">{sub}</div>
</div>""", transparent=True)

OVERLAYS = {
    "lt_product": ("SleepGuardian", "2 กล่อง · 2 ESP32-S3", "Board 1 Sensor Node (หัวเตียง) · Board 2 Gateway (โต๊ะ)"),
    "co_problem": ("Problem", "เสียงรบกวนกลางดึก + อากาศอับ", "snore · talking · alarm  |  eCO₂ > 1,000 ppm"),
    "co_zero_audio": ("Privacy by design", "0 Bytes raw audio", "16 kHz PCM 160 ms → on-MCU AI → memset(0)"),
    "lt_board1": ("Board 1 · Sensor Node · fw 3.0.1", "ESP32-S3 N16R8 · INMP441 I²S", "MPU-6050 0x69 · MAX30102 0x57 · DS3231 0x68 · KY-004 GPIO 15"),
    "lt_board2": ("Board 2 · Gateway · fw 3.0.0", "PicoMQTT :1883 · Web :80", "AHT21 0x38 + ENS160 0x53 (I²C 8/9) · SG90 GPIO 2 · Buzzer"),
    "co_power": ("Actuator power", "SG90 บนราง 5 V แยก", "9 V DC → 5 V regulator · common GND กับ ESP32-S3"),
    "co_tinyml": ("E7 · On-MCU TinyML", "579 params · 2.3 KB", "20-D DSP features → Dense(24) → Softmax(3)"),
    "co_telemetry": ("E4 · Reliable comms", "MQTT QoS 1 + ACK หลัง commit", "seq dedup · node allowlist · raw_audio rejected"),
    "co_dashboard": ("Dashboards", "Gateway Web :80 · Next.js 3D :3000", "DATA_SOURCE=gateway · GATEWAY_URL=http://&lt;GW_IP&gt;"),
    "co_mute": ("E2 · Hardware interrupt", "KY-004 → GPIO 15 FALLING ISR", "< 1 ms · หยุด I²S · LED แดง · สถานะ MUTED"),
    "co_flag": ("Closed-loop actuation", "SG90 0° ↔ 70° + Buzzer", "talking_alarm ≥ 20/30 s · PWM release 600 ms · cycle 958 ± 269 ms"),
    "co_discord": ("E5 · Alert", "Discord Bot API · HTTPS :443", "CA-verified TLS · ไม่มีเสียงดิบ"),
    "co_thingspeak": ("E5 · Cloud", "ThingSpeak MQTT/TLS :8883", "Channel 3599802 · ส่งเฉพาะตัวเลข"),
    "co_benchmark": ("II · E4 · Scalability", "3 nodes @ 20 Hz → 60/60 ACK", "scripts/run_benchmark.py · 0.0% loss · RTT p50 68.23 ms"),
    "co_offline": ("Offline-capable", "SoftAP SleepGuardian-GW · 192.168.4.1", "local sensing · flag · dashboard ทำงานต่อ · store-and-forward"),
}

def chapter_bar(active):
    cells = []
    for sid, _, _, th, en in SECTIONS:
        on = sid == active
        cells.append(f'<div style="flex:1;padding-top:14px;border-top:4px solid {BLUE if on else "rgba(24,24,27,.18)"};'
                     f'color:{BLUE if on else "rgba(24,24,27,.55)"};font-weight:{600 if on else 500}" class="th">'
                     f'<span class="mono" style="font-size:16px">0{sid}</span>&nbsp; <span style="font-size:20px;white-space:nowrap">{th}</span></div>')
    return page(f"""<div style="position:absolute;left:0;right:0;top:0;height:96px;background:rgba(255,255,255,.92)"></div>
<div style="position:absolute;left:90px;right:280px;top:22px;display:flex;gap:14px">{''.join(cells)}</div>
<div style="position:absolute;top:26px;right:70px;display:flex;align-items:center;gap:12px;font-weight:600;font-size:22px">
<img src="{LOGO}" style="width:34px">SleepGuardian</div>""", transparent=True)

# ------------------------------------------------------------------ jobs
def card_benchmark():
    b = json.loads((REPO / "docs/metrics/benchmark_results.json").read_text())
    m, e = b["multi_node_scalability"], b["e4_reliability"]
    n0 = next(n for n in b["nodes_post_benchmark"] if n["node_id"] == "node-01")
    rows = [
        ("3 nodes @ 20 Hz", f'{m["simulated_packets_acked"]}/{m["simulated_packets_sent"]} ACK', f'{m["packet_loss_pct"]:.1f}% loss · {m["stress_duration_s"]} s', True),
        ("RTT", f'p50 {m["e2e_rtt_stats_ms"]["p50"]} ms', f'p95 {m["e2e_rtt_stats_ms"]["p95"]} ms', False),
        ("Commit → ACK (node-01)", f'p50 {n0["ack_latency_p50_ms"]} ms', f'p95 {n0["ack_latency_p95_ms"]} ms', False),
        ("Duplicates dropped", f'{e["duplicates_detected_and_dropped"]}/{e["duplicates_injected"]}', "zero duplicate state updates", False),
        ("Out-of-order seq 32 → 31", "PASS" if e["out_of_order_recovered"] else "FAIL", "no crash, no corruption", False),
        ("Backlog replay", f'{e["backlog_replay_committed"]}/{e["backlog_replay_sent"]}', f'{e["backlog_replay_total_ms"]/1000:.2f} s', False),
        ("raw_audio payload", "REJECTED" if e["raw_audio_payload_rejected"] else "accepted", "privacy filter", False),
    ]
    lines = "".join(
        f'<div style="display:grid;grid-template-columns:520px 360px 1fr;padding:16px 0;border-bottom:1px solid #27272A">'
        f'<span style="color:#A1A1AA">{a}</span><span style="color:{"#60A5FA" if hi else "#FAFAFA"};font-weight:{700 if hi else 500}">{v}</span>'
        f'<span style="color:#71717A">{n}</span></div>' for a, v, n, hi in rows)
    return page(f"""<div class="card" style="background:#0B0B0F;color:#FAFAFA">
  <div class="mono" style="font-size:26px;color:#71717A">$ python3 scripts/run_benchmark.py --gw {b["gateway"]["host"]}</div>
  <div style="font-size:64px;font-weight:700;margin-top:34px;letter-spacing:-.02em">Real hardware benchmark <span style="color:#71717A;font-weight:500">· {b["gateway"]["fw_version"]}</span></div>
  <div class="mono" style="font-size:30px;margin-top:56px">{lines}</div>
  <div style="position:absolute;left:140px;bottom:64px;font-size:22px;color:#71717A" class="mono">docs/metrics/benchmark_results.json · {b["timestamp"][:10]}</div>
</div>""")

def card_cloud():
    return page(f"""<div class="card">{brand_mark()}
  <div class="eyebrow">M5 · E5 · Cloud</div>
  <div style="font-size:84px;font-weight:800;margin-top:120px;letter-spacing:-.03em">ThingSpeak <span class="blue">MQTT/TLS :8883</span></div>
  <div class="th" style="font-size:40px;margin-top:30px">ส่งค่าเซนเซอร์ขึ้นคลาวด์ทุกประมาณ 20 วินาที · ส่งเฉพาะตัวเลข ไม่มีเสียง</div>
  <div class="mono muted" style="font-size:30px;margin-top:70px;line-height:1.8">Channel 3599802<br>8 fields: eCO₂ · TVOC · temp · RH · lux · presence · alerts/15 min · online nodes<br>CA-verified TLS · no raw audio</div>
  {foot()}
</div>""")

def graphics_jobs():
    jobs = {"card_end": card_end(), "card_benchmark": card_benchmark(), "card_cloud": card_cloud()}
    for k, (e, t, s_) in OVERLAYS.items():
        jobs[f"ov_{k}"] = lower_third(e, t, s_)
    for sid, *_ in SECTIONS:
        jobs[f"ov_chapter_{sid}"] = chapter_bar(sid)
    return jobs

def export_slides():
    """Deck pages -> graphics/slides/slide_NN.png at exactly 1920x1080."""
    out = GFX / "slides"; out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.png"): f.unlink()
    pdf = REPO / "docs/submission/G31_SleepGuardian_Slides.pdf"
    subprocess.run(["pdftoppm", "-png", "-scale-to-x", "1920", "-scale-to-y", "1080", str(pdf), str(out / "slide")], check=True)
    for f in sorted(out.glob("slide-*.png")):
        n = int(f.stem.split("-")[1]); f.rename(out / f"slide_{n:02d}.png")

RENDER_JS = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
for(const j of jobs){await p.goto('file://'+j.html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:j.out,omitBackground:!!j.transparent});}
await b.close();})().catch(e=>{console.error(e);process.exit(1)});
"""

def render(jobs: dict, outdir: Path, transparent_prefix=("ov_", "anim_ov")):
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="sgvid_"))
    lst = []
    for name, html in jobs.items():
        h = tmp / f"{name}.html"; h.write_text(html, encoding="utf-8")
        lst.append({"html": str(h), "out": str(outdir / f"{name}.png"), "transparent": name.startswith(transparent_prefix)})
    (tmp / "jobs.json").write_text(json.dumps(lst))
    (tmp / "render.js").write_text(RENDER_JS)
    env = dict(os.environ)
    gm = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    env["NODE_PATH"] = gm + (":" + env["NODE_PATH"] if env.get("NODE_PATH") else "")
    subprocess.run(["node", str(tmp / "render.js"), str(tmp / "jobs.json")], check=True, env=env)

# ------------------------------------------------------------------ captions + script
def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def mmss(t):
    return f"{int(t)//60}:{t%60:04.1f}"

def wrap_th(text, limit=46):
    """Break a Thai/English line at a space near the middle when it's long (2 lines max)."""
    if len(text) <= limit:
        return text
    spaces = [m.start() for m in re.finditer(" ", text)]
    if not spaces:
        return text
    mid = len(text) / 2
    cut = min(spaces, key=lambda i: abs(i - mid))
    return text[:cut] + "\n" + text[cut + 1:]

def spoken_len(text):
    return sum(1 for ch in text if not ch.isspace() and unicodedata.category(ch) not in ("Mn", "Po", "Pd"))

def write_srt():
    CAP.mkdir(exist_ok=True)
    for lang, idx in (("th", 2), ("en", 3)):
        out = []
        for n, c in enumerate(CUES, 1):
            out.append(f"{n}\n{ts(c[0])} --> {ts(c[1])}\n{wrap_th(c[idx], 46 if lang == 'th' else 60)}\n")
        (CAP / f"G31_SleepGuardian_Demo.{lang}.srt").write_text("\n".join(out), encoding="utf-8")

def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]

def write_shot_table():
    md = KIT / "SHOT_LIST_AND_CHECKLIST.md"
    txt = md.read_text(encoding="utf-8")
    a, b = "<!-- SHOTS:BEGIN -->", "<!-- SHOTS:END -->"
    if a not in txt:
        return
    rows = ["| Shot | Time | Type | What | Overlay PNG |", "|---|---|---|---|---|"]
    for s0, s1, sid, bg, ov, note in SHOTS:
        kind = ("SLIDE" if bg.startswith("slide:") else "GFX" if bg.startswith("card:") else
                "3D SIM ✓" if note.startswith("3D SIM") else "REAL ✓" if note.startswith("REAL") else
                "SCREEN" if note.startswith("SCREEN") else "FILM")
        what = note.split(": ", 1)[1] if note.startswith(("FILM", "SCREEN", "3D SIM", "REAL:")) else note
        if bg.startswith("slide:"):
            what += f" → `graphics/slides/slide_{int(bg[6:]):02d}.png`"
        rows.append(f"| {'**'+sid+'**' if kind in ('FILM','SCREEN') else sid} | {mmss(s0)}–{mmss(s1)} | {kind} | {what} | {('`ov_'+ov+'.png`') if ov else ''} |")
    new = txt[:txt.index(a) + len(a)] + "\n" + "\n".join(rows) + "\n" + txt[txt.index(b):]
    md.write_text(new, encoding="utf-8")

def write_script_md():
    rates = [spoken_len(c[2]) / (c[1] - c[0]) for c in CUES]
    lines = [
        "# SleepGuardian G31 · Demo video voiceover (Thai, timed) — 4:00 · narrated by FIFA",
        "",
        "> Generated from `tools/timeline.py` by `tools/build_video_kit.py`. Edit the timeline, then rebuild; don't edit this file by hand.",
        "> Every number here is from `docs/metrics/benchmark_results.json` or `ml/benchmark_report.json`.",
        "",
        "**How to record:** open `VO_RECORDER.html` in Chrome and record one take per shot (S01–S22); it shows these lines "
        "with a pacing highlight and exports a .zip of WAVs that `tools/assemble_video.py` cuts into the video. "
        f"Average pace is about {sum(rates)/len(rates):.1f} Thai characters per second (excluding vowel/tone marks). "
        "Lines marked ⚠ are the densest: breathe before them. Running a little long is fine: the shot stretches to fit the voice.",
        "",
    ]
    for sid, a, b, th, en in SECTIONS:
        lines += [f"## {sid:02d} · {th} / {en}  `{mmss(a)} – {mmss(b)}`", "",
                  "| # | Time | Shot | Voiceover (Thai) | Pace |", "|---|---|---|---|---|"]
        for n, c in enumerate(CUES, 1):
            if a <= c[0] < b:
                r = spoken_len(c[2]) / (c[1] - c[0])
                flag = " ⚠" if r > 13.5 else ""
                lines.append(f"| {n} | `{mmss(c[0])}–{mmss(c[1])}` | {shot_at(c[0])[2]} | {c[2]} | {r:.1f}{flag} |")
        lines.append("")
    lines += ["## English subtitle track", "", "`captions/G31_SleepGuardian_Demo.en.srt` holds the same cues in English if the team wants bilingual captions.", ""]
    (KIT / "VOICEOVER_SCRIPT_TH.md").write_text("\n".join(lines), encoding="utf-8")
    return rates

# ------------------------------------------------------------------ animatic
def footage_still(sid):
    """A still of the ready footage for a shot (footage/<sid>.png|.jpg|.mp4), or None."""
    for ext in (".png", ".jpg", ".mp4"):
        f = KIT / "footage" / f"{sid}{ext}"
        if f.exists():
            if ext != ".mp4":
                return f
            out = Path(tempfile.mkdtemp(prefix="sgfs_")) / f"{sid}.png"
            subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-sseof", "-4", "-i", str(f), "-frames:v", "1", str(out)], check=True)
            return out
    return None

def anim_frame(bg, overlays, caption, shot, chapter):
    fs = footage_still(shot[2]) if bg.startswith("asset:") else None
    if fs:
        bgimg = data_uri(fs); tag = ""
    elif bg.startswith("card:"):
        bgimg = data_uri(GFX / f"card_{bg[5:]}.png")
        tag = ""
    elif bg.startswith("slide:"):
        bgimg = data_uri(GFX / "slides" / f"slide_{int(bg[6:]):02d}.png")
        tag = ""
    else:
        bgimg = data_uri(REPO / bg.split(":", 1)[1])
        tag = (f'<div style="position:absolute;right:60px;top:120px;background:{RED};color:#fff;font-weight:600;'
               f'font-size:24px;padding:10px 18px;letter-spacing:.06em">STAND-IN · {shot[2]} · replace with real footage</div>')
    ov = "".join(f'<img src="{data_uri(GFX / f"ov_{o}.png")}" style="position:absolute;inset:0;width:1920px;height:1080px">' for o in overlays)
    cap = ""
    if caption:
        cap = (f'<div style="position:absolute;left:0;right:0;bottom:46px;text-align:center"><span class="th" '
               f'style="display:inline-block;max-width:1500px;background:rgba(24,24,27,.82);color:#fff;font-size:38px;'
               f'line-height:1.45;padding:10px 26px;white-space:pre-line">{caption}</span></div>')
    fit = "contain" if (bg.startswith("asset:docs/assets/mod_") and not fs) else "cover"
    return page(f'<img src="{bgimg}" style="position:absolute;inset:0;width:1920px;height:1080px;object-fit:{fit};background:#fff">{ov}{tag}{cap}')

def build_animatic(out: Path):
    cuts = sorted({0.0, TOTAL} | {c[0] for c in CUES} | {c[1] for c in CUES} | {s[0] for s in SHOTS} | {s[1] for s in SHOTS}
)
    segs = [(a, b) for a, b in zip(cuts, cuts[1:]) if b - a > 0.01]
    jobs, plan = {}, []
    for i, (a, b) in enumerate(segs):
        mid = (a + b) / 2
        shot = shot_at(mid)
        cue = next((c for c in CUES if c[0] <= mid < c[1]), None)
        bg = shot[3]
        overlays = []
        chapter = next((s[0] for s in SECTIONS if s[1] <= mid < s[2]), SECTIONS[-1][0])
        if bg.startswith("asset:"):
            overlays.append(f"chapter_{chapter}")
            if shot[4]:
                overlays.append(shot[4])
        key = f"anim_{i:03d}"
        jobs[key] = anim_frame(bg, overlays, wrap_th(cue[2]) if cue else "", shot, chapter)
        plan.append((key, b - a))
    tmp = Path(tempfile.mkdtemp(prefix="sganim_"))
    render(jobs, tmp)
    concat = tmp / "list.txt"
    with concat.open("w") as f:
        for key, d in plan:
            f.write(f"file '{tmp / (key + '.png')}'\nduration {d:.3f}\n")
        f.write(f"file '{tmp / (plan[-1][0] + '.png')}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-vf", "scale=1280:720:flags=lanczos,fps=10,format=yuv420p", "-c:v", "libx264", "-crf", "30",
                    "-preset", "slow", "-tune", "stillimage", "-movflags", "+faststart", str(out)], check=True)

# ------------------------------------------------------------------ main
def main():
    write_srt()
    write_shot_table()
    rates = write_script_md()
    print(f"cues={len(CUES)} pace avg={sum(rates)/len(rates):.1f} max={max(rates):.1f} min={min(rates):.1f} chars/s")
    for f in GFX.glob("card_*.png"): f.unlink()
    for f in GFX.glob("ov_*.png"): f.unlink()
    export_slides()
    render(graphics_jobs(), GFX)
    print(f"graphics -> {GFX}")
    if "--no-animatic" not in sys.argv:
        out = KIT / "G31_SleepGuardian_Demo_Animatic.mp4"
        build_animatic(out)
        print(f"animatic -> {out} ({out.stat().st_size/1e6:.1f} MB)")

if __name__ == "__main__":
    main()
