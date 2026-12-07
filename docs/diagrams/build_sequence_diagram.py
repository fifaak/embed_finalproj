#!/usr/bin/env python3
"""SleepGuardian business-logic sequence diagram (Swiss style) -> HTML/SVG + PNG.
Facts come from firmware/src/main.cpp, firmware/src/gateway_main.cpp and include/gateway_config.h.
Render: NODE_PATH=$(npm root -g) python3 docs/diagrams/build_sequence_diagram.py
"""
import html, json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); DOCS = os.path.dirname(HERE)
BLUE, INK, MUTED, LINE, RED, AMBER = "#2563EB", "#18181B", "#71717A", "#E4E4E7", "#DC2626", "#D97706"

P = [  # id, title, subtitle
    ("room", "ห้องนอน · นิสิต", "เสียงในห้อง / ผู้ใช้"),
    ("node", "Sensor Node", "ESP32-S3 #1 · หัวเตียง"),
    ("gw",   "Gateway", "ESP32-S3 #2 · Broker + Policy"),
    ("act",  "SG90 + Buzzer", "GPIO 2 LEDC 50 Hz"),
    ("web",  "Web Dashboard", ":80 SPA · Next.js :3000"),
    ("dc",   "Discord", "Bot API · HTTPS"),
    ("ts",   "ThingSpeak", "MQTT/TLS :8883"),
]
# steps: ("msg", a, b, label, sub, style) | ("self", a, label, sub) | ("frame", kind, title) | ("end",) | ("else", title) | ("gap",)
S = [
 ("frame", "loop", "ทุก 1 วินาที · ฟังและจำแนกเสียงบนบอร์ด (E1 · E7)"),
 ("msg", "room", "node", "เสียงในห้อง", "INMP441 · I²S 16 kHz PCM", "solid"),
 ("self", "node", "20 features → MLP 24 → Softmax 3 คลาส", "sg-mlp24-esc50-v1 · 579 params · snore / talking_alarm / ambient"),
 ("self", "node", "memset(0) ล้างบัฟเฟอร์เสียงทันที", "เสียงดิบไม่เคยออกจากบอร์ด · 0 Bytes"),
 ("msg", "node", "gw", "MQTT QoS 1 · sg/v1/node/<id>/telemetry", "{boot_id, seq, label, p_*} + ค่า IMU/mmWave", "solid"),
 ("self", "gw", "Allow-list → Dedup (node, boot_id, seq) → Commit", "PSRAM ring + LittleFS (E4 · E5)"),
 ("msg", "gw", "node", "ACK status = committed", "sg/v1/node/<id>/ack · p50 3.45 ms", "dashed"),
 ("end",),
 ("gap",),
 ("frame", "alt", "Policy Engine บน Gateway"),
 ("cond", "talking_alarm ≥ 0.80 อย่างน้อย 20 จาก 30 วินาที · cooldown 600 วินาที"),
 ("self", "gw", "สร้าง event sound_alert", "บันทึกลง LittleFS /events.json"),
 ("msg", "gw", "act", "ยกธง 70° + Buzzer", "ตัด PWM หลัง 600 ms กันเซอร์โวสั่น", "solid"),
 ("msg", "gw", "dc", "Sound Alert @ node-01", "outbox → HTTPS CA-verified · ไม่มีไฟล์เสียง", "solid"),
 ("msg", "dc", "room", "แจ้งเตือนเข้ามือถือ", "ห้อง sleepguardian-alerts", "dashed"),
 ("else", "snore ≥ เกณฑ์ · cooldown 300 วินาที → snore_marker บนไทม์ไลน์เท่านั้น (ไม่ยกธง)"),
 ("end",),
 ("gap",),
 ("frame", "opt", "eCO₂ ≥ 1,200 ppm นาน 30 วินาที → event + Discord · cooldown 30 นาที · ไม่ยกธง  [PR #1 รอ merge]"),
 ("msg", "gw", "dc", "Air Quality Alert", "เฉพาะเมื่อ merge PR #1 แล้ว", "pending"),
 ("end",),
 ("gap",),
 ("frame", "seq", "รับทราบเหตุการณ์ (Closed loop)"),
 ("msg", "web", "gw", "GET /api/dashboard", "polling · ค่าสด + event ที่ยังเปิดอยู่", "solid"),
 ("msg", "room", "web", "กด ACK บนแดชบอร์ด", "", "solid"),
 ("msg", "web", "gw", "POST /api/events/{id}/ack", "", "solid"),
 ("msg", "gw", "act", "ลดธง 0°", "เมื่อไม่มี sound_alert ค้างแล้ว", "solid"),
 ("end",),
 ("gap",),
 ("frame", "loop", "ทุก 20 วินาที · ส่งขึ้นคลาวด์ (M5)"),
 ("msg", "gw", "ts", "publish 8 fields", "eCO₂ · TVOC · temp · RH · lux · presence · alerts/15 นาที · online nodes", "solid"),
 ("end",),
 ("gap",),
 ("frame", "opt", "ความเป็นส่วนตัว · กดปุ่ม Mute (E2)"),
 ("msg", "room", "node", "กด KY-004", "ISR GPIO 15 FALLING · < 1 ms", "solid"),
 ("self", "node", "ถอด I²S driver · LED แดง", "ไม่มีการเก็บเสียงจนกว่าจะกดอีกครั้ง"),
 ("msg", "node", "gw", "status muted = 1", "retained QoS 1 · แดชบอร์ดขึ้น MUTED", "solid"),
 ("end",),
 ("gap",),
 ("frame", "opt", "Wi-Fi หลุด · Store & Forward (E4)"),
 ("self", "node", "เก็บแพ็กเก็ตใน PSRAM ring 600 ช่อง", "ประมาณ 10 นาที · LED เหลืองกะพริบ"),
 ("msg", "node", "gw", "ส่งย้อนหลัง replayed = true", "ต่อใหม่แล้วส่งคิวค้าง · 20/20 ใน 1.98 วินาที", "solid"),
 ("msg", "gw", "node", "cumulative ACK", "ตัดตัวซ้ำด้วย seq · 10/10 dedup", "dashed"),
 ("end",),
]

W = 1900; LEFT = 175; TOP = 250; COLW = (W - 2 * LEFT) / (len(P) - 1)
X = {p[0]: LEFT + i * COLW for i, p in enumerate(P)}
ROW = 64
def esc(s): return html.escape(s, quote=True)

def build():
    y = TOP + 70; out = []; fsvg = []; frames = []; num = 0
    for st in S:
        k = st[0]
        if k == "frame":
            frames.append({"kind": st[1], "title": st[2], "y0": y}); y += 76
        elif k == "cond":
            out.append(f'<text x="{40+14}" y="{y+4}" class="cond">[ {esc(st[1])} ]</text>'); y += 62
        elif k == "else":
            f = frames[-1]; y += 4
            out.append(f'<line x1="{40}" x2="{W-40}" y1="{y}" y2="{y}" class="elseline"/>')
            out.append(f'<text x="{40+14}" y="{y+28}" class="cond">[ else ] {esc(st[1])}</text>'); y += 50
        elif k == "end":
            f = frames.pop(); y += 6
            fill = {"loop": "#F8FAFF", "alt": "#FFFFFF", "opt": "#FFFFFF", "seq": "#FFFFFF"}[f["kind"]]
            dash = ' stroke-dasharray="6 5"' if f["kind"] == "opt" else ""
            col = AMBER if "PR #1" in f["title"] else (BLUE if f["kind"] != "opt" else MUTED)
            fsvg.append(f'<rect x="{40}" y="{f["y0"]}" width="{W-80}" height="{y-f["y0"]}" rx="10" fill="{fill}" stroke="{col}" stroke-width="1.6"{dash}/>'
                          f'<rect x="{40}" y="{f["y0"]}" width="{len(f["kind"])*13+30}" height="30" rx="10" fill="{col}"/>'
                          f'<text x="{40+14}" y="{f["y0"]+21}" class="tag">{f["kind"]}</text>'
                          f'<text x="{40+len(f["kind"])*13+44}" y="{f["y0"]+21}" class="ftitle" fill="{col}">{esc(f["title"])}</text>')
            y += 18
        elif k == "gap":
            y += 14
        elif k == "msg":
            _, a, b, label, sub, style = st; num += 1
            x1, x2 = X[a], X[b]; d = 1 if x2 > x1 else -1
            col = {"solid": INK, "dashed": BLUE, "pending": AMBER}[style]
            dash = ' stroke-dasharray="7 6"' if style in ("dashed", "pending") else ""
            out.append(f'<line x1="{x1+d*6}" x2="{x2-d*12}" y1="{y}" y2="{y}" stroke="{col}" stroke-width="2.2"{dash}/>'
                       f'<path d="M{x2-d*4},{y} l{-d*14},-7 l0,14 z" fill="{col}"/>')
            lx = min(x1, x2)
            out.append(f'<circle cx="{lx+24}" cy="{y-18}" r="12" fill="{col}"/><text x="{lx+24}" y="{y-13.5}" class="num">{num}</text>')
            out.append(f'<text x="{lx+46}" y="{y-12}" class="lbl">{esc(label)}</text>')
            if sub: out.append(f'<text x="{lx+20}" y="{y+22}" class="sub">{esc(sub)}</text>')
            y += ROW + (8 if sub else 0)
        elif k == "self":
            _, a, label, sub = st; num += 1; x = X[a]
            out.append(f'<path d="M{x+6},{y-14} h46 v28 h-40" fill="none" stroke="{INK}" stroke-width="2"/><path d="M{x+6},{y+14} l13,-6 l0,12 z" fill="{INK}"/>')
            out.append(f'<circle cx="{x+30}" cy="{y-30}" r="12" fill="{INK}"/><text x="{x+30}" y="{y-25.5}" class="num">{num}</text>')
            out.append(f'<text x="{x+66}" y="{y-2}" class="lbl">{esc(label)}</text>')
            if sub: out.append(f'<text x="{x+66}" y="{y+24}" class="sub">{esc(sub)}</text>')
            y += ROW + 14
    H = y + 120
    heads = []; lifelines = []
    for pid, t, s in P:
        x = X[pid]
        lifelines.append(f'<line x1="{x}" x2="{x}" y1="{TOP+60}" y2="{H-80}" stroke="#A1A1AA" stroke-width="1.6" stroke-dasharray="2 6" stroke-linecap="round"/>')
        heads.append(f'<rect x="{x-122}" y="{TOP-10}" width="244" height="70" rx="10" fill="{"#EFF4FF" if pid in ("node","gw") else "#FFFFFF"}" stroke="{BLUE if pid in ("node","gw") else INK}" stroke-width="1.6"/>'
                     f'<text x="{x}" y="{TOP+20}" class="head" text-anchor="middle">{esc(t)}</text>'
                     f'<text x="{x}" y="{TOP+44}" class="hsub" text-anchor="middle">{esc(s)}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="100%" height="100%" fill="#fff"/>
<text x="{40}" y="70" class="eyebrow">SLEEPGUARDIAN G31 · BUSINESS LOGIC</text>
<text x="{40}" y="132" class="title">ลำดับการทำงานของระบบ <tspan fill="{BLUE}">Sequence Diagram</tspan></text>
<text x="{40}" y="178" class="lead">จากเสียงในห้อง → AI บนบอร์ด → Gateway ตัดสินใจ → ธง / Discord / คลาวด์ → นิสิตกดรับทราบ · ทุกค่ามาจากเฟิร์มแวร์จริง</text>
{''.join(fsvg)}
{''.join(lifelines)}
{''.join(out)}
{''.join(heads)}
<line x1="{40}" x2="{W-40}" y1="{H-58}" y2="{H-58}" stroke="{LINE}"/>
<text x="{40}" y="{H-26}" class="foot">เส้นทึบ = คำสั่ง/ข้อมูล · เส้นประฟ้า = ตอบกลับ (ACK) · เส้นประส้ม = ยังไม่เปิดใช้ (PR #1) · ที่มา: firmware/src/main.cpp, gateway_main.cpp, gateway_config.h</text>
<text x="{W-40}" y="{H-26}" class="foot" text-anchor="end">2110366 CEDT Embedded Systems · Team G31 · Chulalongkorn University</text>
</svg>'''
    return svg, W, H

FONTS = "".join(f'@font-face{{font-family:"{f}";font-weight:{w};src:url("../assets/fonts/{n}")}}' for f, w, n in [
    ("IBM Plex Sans Thai", 400, "IBMPlexSansThai-Regular.ttf"), ("IBM Plex Sans Thai", 500, "IBMPlexSansThai-Medium.ttf"),
    ("IBM Plex Sans Thai", 600, "IBMPlexSansThai-SemiBold.ttf"), ("IBM Plex Sans Thai", 700, "IBMPlexSansThai-Bold.ttf"),
    ("IBM Plex Mono", 400, "IBMPlexMono-Regular.ttf"), ("IBM Plex Mono", 500, "IBMPlexMono-Medium.ttf")])
CSS = f'''{FONTS}
body{{margin:0;background:#fff}} svg text{{font-family:"IBM Plex Sans Thai",sans-serif;fill:{INK}}}
.eyebrow{{font-size:20px;font-weight:600;letter-spacing:.14em;fill:{BLUE}}} .title{{font-size:52px;font-weight:700}}
.lead{{font-size:22px;fill:{MUTED}}} .head{{font-size:22px;font-weight:700}} .hsub{{font-size:15px;fill:{MUTED}}}
.lbl{{font-size:19px;font-weight:600}} .sub{{font-size:15px;fill:{MUTED};font-family:"IBM Plex Sans Thai","IBM Plex Mono",sans-serif}}
.num{{font-size:13px;font-weight:700;fill:#fff;text-anchor:middle;font-family:"IBM Plex Mono"}}
.tag{{font-size:15px;font-weight:700;fill:#fff;font-family:"IBM Plex Mono"}} .ftitle{{font-size:17px;font-weight:600}}
.cond{{font-size:16px;font-weight:500;fill:{MUTED};font-family:"IBM Plex Mono","IBM Plex Sans Thai"}}
.lbl,.sub,.cond{{paint-order:stroke;stroke:#fff;stroke-width:6px;stroke-linejoin:round}} .elseline{{stroke:{MUTED};stroke-dasharray:4 5;stroke-width:1.4}} .foot{{font-size:15px;fill:{MUTED}}}'''

if __name__ == "__main__":
    svg, W_, H_ = build()
    page = f'<!doctype html><html><head><meta charset="utf-8"><title>SleepGuardian sequence diagram</title><style>{CSS}</style></head><body>{svg}</body></html>'
    hp = os.path.join(HERE, "business_logic_sequence.html"); open(hp, "w", encoding="utf-8").write(page)
    js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();
const p=await b.newPage({{viewport:{{width:{W_},height:{H_}}},deviceScaleFactor:2}});await p.goto('file://{hp}');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.screenshot({{path:'{os.path.join(HERE,"business_logic_sequence.png")}',fullPage:true}});
await p.pdf({{path:'{os.path.join(HERE,"business_logic_sequence.pdf")}',width:'{W_}px',height:'{H_+2}px',printBackground:true,pageRanges:'1'}});await b.close();}})();'''
    subprocess.run(["node", "-e", js], check=True)
    print("wrote", hp, f"{W_}x{H_}")
