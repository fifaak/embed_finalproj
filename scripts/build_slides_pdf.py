#!/usr/bin/env python3
"""
Generates a 12-slide Swiss-minimalist, visual-first presentation deck
(docs/submission/G31_SleepGuardian_Slides.pdf) aligned 100% with the
70-point CEDT Embedded Systems 2026 rubric.

Design System:
  - Pure white canvas (#ffffff), generous whitespace, zero heavy boxes
  - Single signature accent (#2563eb) + charcoal ink (#18181b) + muted zinc (#71717a)
  - Persistent 6-section top progress bar + minimal logo & page number
  - Borderless floating icon-flow SVGs with curved Bezier connectors
  - Open horizontal-rule tables & bottom hairline spec strips
  - 300-DPI Matplotlib real-data plots from benchmark_results.json & ml/benchmark_report.json
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SUB_DIR = os.path.join(DOCS, "submission")
HTML_DIR = os.path.join(SUB_DIR, "html")
os.makedirs(HTML_DIR, exist_ok=True)
OUT_HTML = os.path.join(HTML_DIR, "G31_SleepGuardian_Slides.html")
OUT_PDF = os.path.join(SUB_DIR, "G31_SleepGuardian_Slides.pdf")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

SECTIONS = [
    "โจทย์ & เป้าหมาย",
    "สถาปัตยกรรม",
    "ฮาร์ดแวร์ & Embedded",
    "TinyML & Logic",
    "ระบบจริง & Demo",
    "ผลทดสอบ & สรุป",
]

LOGO_MARK = """<svg viewBox="0 0 64 64" width="22" height="22" xmlns="http://www.w3.org/2000/svg" style="display:block;">
  <path d="M32 6L54 15V31C54 45.2 44.6 55.6 32 60C19.4 55.6 10 45.2 10 31V15L32 6Z" fill="none" stroke="#2563eb" stroke-width="3.6" stroke-linejoin="round"/>
  <path d="M37.5 21.5A10.5 10.5 0 1 0 43.5 39A8.5 8.5 0 1 1 37.5 21.5Z" fill="#2563eb"/>
</svg>"""

LOGO_COVER = """<svg viewBox="0 0 64 64" width="38" height="38" xmlns="http://www.w3.org/2000/svg" style="display:block;">
  <path d="M32 6L54 15V31C54 45.2 44.6 55.6 32 60C19.4 55.6 10 45.2 10 31V15L32 6Z" fill="#eff6ff" stroke="#2563eb" stroke-width="3.2" stroke-linejoin="round"/>
  <path d="M37.5 21.5A10.5 10.5 0 1 0 43.5 39A8.5 8.5 0 1 1 37.5 21.5Z" fill="#2563eb"/>
</svg>"""


def top_nav(active_idx: int, page_num: int) -> str:
    tabs = []
    for i, label in enumerate(SECTIONS):
        cls = "nav-tab active" if i == active_idx else "nav-tab"
        tabs.append(f'<div class="{cls}"><div class="nav-bar"></div><span>{label}</span></div>')
    return f'''<header class="top-nav">
  <div class="nav-track">{"".join(tabs)}</div>
  <div class="nav-meta">{LOGO_MARK}<span class="page-num">{page_num}</span></div>
</header>'''


# Inline clean SVG for Slide 9 (Live Demo 5-Step Flow)
DEMO_FLOW_SVG = '''<svg viewBox="0 0 1120 215" width="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="dArr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 1.5 1.8 L 8.2 5 L 1.5 8.2" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
  </defs>
  <!-- Step 01 -->
  <text x="95" y="24" text-anchor="middle" font-size="11" font-weight="700" fill="#2563eb">01 · M1 · M6</text>
  <g transform="translate(77,42) scale(1.5)" fill="none" stroke="#2563eb" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">
    <polyline points="2 12 6 12 9 4 15 20 18 12 22 12"/>
  </g>
  <text x="95" y="114" text-anchor="middle" font-size="14" font-weight="700" fill="#18181b">Live Telemetry</text>
  <text x="95" y="134" text-anchor="middle" font-size="11.5" fill="#71717a">INMP441 + AHT21/ENS160</text>
  <text x="95" y="152" text-anchor="middle" font-size="11" fill="#a1a1aa">1 Hz Real-Time Stream</text>

  <path d="M 155 60 C 190 60, 210 60, 255 60" fill="none" stroke="#cbd5e1" stroke-width="1.5" marker-end="url(#dArr)"/>

  <!-- Step 02 -->
  <text x="325" y="24" text-anchor="middle" font-size="11" font-weight="700" fill="#2563eb">02 · E1 · E5</text>
  <g transform="translate(307,42) scale(1.5)" fill="none" stroke="#2563eb" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">
    <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
  </g>
  <text x="325" y="114" text-anchor="middle" font-size="14" font-weight="700" fill="#18181b">KY-004 Mute ISR</text>
  <text x="325" y="134" text-anchor="middle" font-size="11.5" fill="#71717a">กดปุ่ม GPIO 15 (&lt;1 ms)</text>
  <text x="325" y="152" text-anchor="middle" font-size="11" fill="#a1a1aa">ตัดไมค์ · LED แดง · MUTED</text>

  <path d="M 385 60 C 420 60, 440 60, 485 60" fill="none" stroke="#cbd5e1" stroke-width="1.5" marker-end="url(#dArr)"/>

  <!-- Step 03 -->
  <text x="560" y="24" text-anchor="middle" font-size="11" font-weight="700" fill="#2563eb">03 · M2 · E7</text>
  <g transform="translate(542,42) scale(1.5)" fill="none" stroke="#2563eb" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">
    <path d="M4 22V4"/><path d="M4 4h13l-2.5 4.5L17 13H4"/>
  </g>
  <text x="560" y="114" text-anchor="middle" font-size="14" font-weight="700" fill="#18181b">SG90 Flag &amp; Buzzer</text>
  <text x="560" y="134" text-anchor="middle" font-size="11.5" fill="#71717a">GPIO 2 (0°↔70°) + 600ms Cut</text>
  <text x="560" y="152" text-anchor="middle" font-size="11" fill="#a1a1aa">ทำงานออฟไลน์ 100% ไร้สั่น</text>

  <path d="M 620 60 C 655 60, 675 60, 720 60" fill="none" stroke="#cbd5e1" stroke-width="1.5" marker-end="url(#dArr)"/>

  <!-- Step 04 -->
  <text x="795" y="24" text-anchor="middle" font-size="11" font-weight="700" fill="#2563eb">04 · M5 · E5</text>
  <g transform="translate(777,42) scale(1.5)" fill="none" stroke="#2563eb" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">
    <path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/>
  </g>
  <text x="795" y="114" text-anchor="middle" font-size="14" font-weight="700" fill="#18181b">Cloud TLS &amp; Discord</text>
  <text x="795" y="134" text-anchor="middle" font-size="11.5" fill="#71717a">ThingSpeak :8883 + Webhook</text>
  <text x="795" y="152" text-anchor="middle" font-size="11" fill="#a1a1aa">CA-Verified · Zero Raw Audio</text>

  <path d="M 855 60 C 890 60, 910 60, 955 60" fill="none" stroke="#cbd5e1" stroke-width="1.5" marker-end="url(#dArr)"/>

  <!-- Step 05 -->
  <text x="1025" y="24" text-anchor="middle" font-size="11" font-weight="700" fill="#2563eb">05 · II · E4</text>
  <g transform="translate(1007,42) scale(1.5)" fill="none" stroke="#2563eb" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">
    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>
  </g>
  <text x="1025" y="114" text-anchor="middle" font-size="14" font-weight="700" fill="#18181b">3-Node Stress</text>
  <text x="1025" y="134" text-anchor="middle" font-size="11.5" fill="#71717a">run_benchmark.py @ 20 Hz</text>
  <text x="1025" y="152" text-anchor="middle" font-size="11" fill="#a1a1aa">60/60 ACK · 0% Loss · Dedup</text>
</svg>'''

# Inline clean SVG for Slide 10 (Auto-Recovery Flow)
RECOVERY_FLOW_SVG = '''<svg viewBox="0 0 1120 92" width="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="rArr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 1.5 1.8 L 8.2 5 L 1.5 8.2" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
  </defs>
  <!-- 1 -->
  <g transform="translate(24,18) scale(1.2)" fill="none" stroke="#dc2626" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <line x1="1" y1="1" x2="23" y2="23"/><path d="M16.72 11.06A10.94 10.94 0 0 1 19 12.55"/><path d="M5 12.55a10.94 10.94 0 0 1 5.17-2.39"/><line x1="12" y1="20" x2="12.01" y2="20"/>
  </g>
  <text x="64" y="34" font-size="12.5" font-weight="700" fill="#18181b">1. Wi-Fi / Power Cut</text>
  <text x="64" y="52" font-size="11" fill="#71717a">Hotspot หลุดหรือบอร์ดรีบูต</text>
  <path d="M 235 38 L 285 38" fill="none" stroke="#cbd5e1" stroke-width="1.5" marker-end="url(#rArr)"/>

  <!-- 2 -->
  <g transform="translate(302,18) scale(1.2)" fill="none" stroke="#2563eb" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>
  </g>
  <text x="342" y="34" font-size="12.5" font-weight="700" fill="#18181b">2. Local Buffer &amp; SG90</text>
  <text x="342" y="52" font-size="11" fill="#71717a">PSRAM 600 + ธงทำงานออฟไลน์</text>
  <path d="M 530 38 L 580 38" fill="none" stroke="#cbd5e1" stroke-width="1.5" marker-end="url(#rArr)"/>

  <!-- 3 -->
  <g transform="translate(596,18) scale(1.2)" fill="none" stroke="#2563eb" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>
  </g>
  <text x="636" y="34" font-size="12.5" font-weight="700" fill="#18181b">3. Auto-Reconnect</text>
  <text x="636" y="52" font-size="11" fill="#71717a">STA + SoftAP ต่อกลับอัตโนมัติ</text>
  <path d="M 818 38 L 868 38" fill="none" stroke="#cbd5e1" stroke-width="1.5" marker-end="url(#rArr)"/>

  <!-- 4 -->
  <g transform="translate(884,18) scale(1.2)" fill="none" stroke="#059669" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>
  </g>
  <text x="924" y="34" font-size="12.5" font-weight="700" fill="#18181b">4. Zero-Loss Replay</text>
  <text x="924" y="52" font-size="11" fill="#71717a">Replay 20/20 ใน 1.98 วิ (0% Loss)</text>
</svg>'''


SLIDES_HTML = f"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="utf-8" />
<title>SleepGuardian — Team G31 Presentation</title>
<style>
  @page {{
    size: 13.333in 7.5in;
    margin: 0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Sukhumvit Set", "Thonburi", "Noto Sans Thai", -apple-system, BlinkMacSystemFont, sans-serif;
    background: #ffffff;
    color: #18181b;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .slide {{
    width: 13.333in;
    height: 7.5in;
    padding: 0.36in 0.62in 0.34in 0.62in;
    background: #ffffff;
    page-break-after: always;
    break-after: page;
    display: flex;
    flex-direction: column;
    position: relative;
    overflow: hidden;
  }}
  .slide:last-child {{ page-break-after: auto; break-after: auto; }}

  /* ---------- Persistent 6-Tab Top Progress Bar (Reference Style) ---------- */
  .top-nav {{
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 0.35in;
    margin-bottom: 0.22in;
  }}
  .nav-track {{
    flex: 1;
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 0.14in;
  }}
  .nav-tab {{
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .nav-bar {{
    height: 2.5px;
    background: #e4e4e7;
    border-radius: 2px;
  }}
  .nav-tab span {{
    font-size: 8.4pt;
    color: #a1a1aa;
    font-weight: 500;
    white-space: nowrap;
  }}
  .nav-tab.active .nav-bar {{ background: #2563eb; }}
  .nav-tab.active span {{ color: #2563eb; font-weight: 700; }}
  .nav-meta {{
    display: flex;
    align-items: center;
    gap: 10px;
    padding-top: 2px;
  }}
  .page-num {{
    font-size: 11pt;
    font-weight: 600;
    color: #71717a;
    min-width: 18px;
    text-align: right;
  }}

  /* ---------- Editorial Header Hierarchy ---------- */
  .kicker {{
    font-size: 10.2pt;
    font-weight: 600;
    color: #2563eb;
    margin-bottom: 3px;
    letter-spacing: 0.1px;
  }}
  h1 {{
    font-size: 25pt;
    font-weight: 800;
    color: #18181b;
    letter-spacing: -0.5px;
    line-height: 1.15;
    margin-bottom: 5px;
  }}
  .subtitle {{
    font-size: 11.4pt;
    color: #52525b;
    font-weight: 400;
    line-height: 1.4;
    margin-bottom: 0.18in;
  }}
  code {{
    font-family: "SF Mono", "Menlo", monospace;
    font-size: 0.88em;
    background: #f4f4f5;
    color: #27272a;
    padding: 1.5px 6px;
    border-radius: 4px;
  }}

  /* ---------- Main Flexible Stage ---------- */
  .stage {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 0;
  }}

  /* ---------- Hairline Bottom Spec Strip (Reference Style) ---------- */
  .spec-strip {{
    border-top: 1px solid #e4e4e7;
    padding-top: 0.14in;
    display: grid;
    gap: 0.24in;
  }}
  .spec-strip.cols-5 {{ grid-template-columns: repeat(5, 1fr); }}
  .spec-strip.cols-4 {{ grid-template-columns: repeat(4, 1fr); }}
  .spec-strip.cols-3 {{ grid-template-columns: repeat(3, 1fr); }}
  .spec-strip.cols-2 {{ grid-template-columns: repeat(2, 1fr); }}
  .spec-col h4 {{
    font-size: 9.2pt;
    font-weight: 700;
    color: #2563eb;
    margin-bottom: 5px;
  }}
  .spec-col p {{
    font-size: 9pt;
    color: #3f3f46;
    line-height: 1.55;
  }}
  .spec-col .dim {{ color: #71717a; }}

  /* ---------- Open Horizontal-Rule Tables (Zero Vertical Lines) ---------- */
  table.clean {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9.6pt;
  }}
  table.clean th {{
    text-align: left;
    font-size: 8.6pt;
    font-weight: 700;
    color: #71717a;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    padding: 7px 8px;
    border-bottom: 1.5px solid #e4e4e7;
  }}
  table.clean td {{
    padding: 8px 8px;
    border-bottom: 1px solid #f4f4f5;
    color: #27272a;
    vertical-align: middle;
  }}
  table.clean tr:last-child td {{ border-bottom: none; }}
  .chk {{ color: #2563eb; font-weight: 800; font-size: 11pt; }}
  .dash {{ color: #d4d4d8; font-weight: 600; }}

  /* ---------- Subtle Typographic Pills ---------- */
  .tag {{
    display: inline-block;
    font-size: 7.8pt;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 4px;
    letter-spacing: 0.3px;
  }}
  .tag.norm {{ background: #eff6ff; color: #2563eb; }}
  .tag.edge {{ background: #f4f4f5; color: #3f3f46; }}
  .tag.fail {{ background: #fef2f2; color: #dc2626; }}
  .tag.pass {{ color: #059669; font-weight: 800; font-size: 9pt; }}

  /* ---------- Editorial Media Frames (Frameless + Soft Elevation) ---------- */
  .media-img {{
    width: 100%;
    display: block;
    border-radius: 8px;
    box-shadow: 0 4px 18px rgba(15, 23, 42, 0.08);
    border: 1px solid #f1f5f9;
  }}
  .cap {{
    font-size: 8.6pt;
    color: #71717a;
    margin-top: 6px;
  }}
  .cap strong {{ color: #18181b; font-weight: 700; }}

  /* ---------- Typographic KPI Row (Vertical Hairlines Only) ---------- */
  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    border-top: 1px solid #e4e4e7;
    border-bottom: 1px solid #e4e4e7;
    padding: 0.14in 0;
    margin-bottom: 0.18in;
  }}
  .kpi-cell {{
    padding: 0 0.18in;
    border-right: 1px solid #e4e4e7;
  }}
  .kpi-cell:first-child {{ padding-left: 0; }}
  .kpi-cell:last-child {{ border-right: none; padding-right: 0; }}
  .kpi-val {{
    font-size: 26pt;
    font-weight: 800;
    color: #2563eb;
    letter-spacing: -0.8px;
    line-height: 1.05;
  }}
  .kpi-val.ink {{ color: #18181b; }}
  .kpi-lbl {{
    font-size: 9.2pt;
    font-weight: 700;
    color: #18181b;
    margin-top: 4px;
  }}
  .kpi-sub {{
    font-size: 8.4pt;
    color: #71717a;
    margin-top: 2px;
  }}

  /* ---------- Cover Slide Specific ---------- */
  .cover-grid {{
    flex: 1;
    display: grid;
    grid-template-columns: 1.05fr 1.15fr;
    gap: 0.5in;
    align-items: center;
  }}
  .cover-title {{
    font-size: 46pt;
    font-weight: 800;
    color: #18181b;
    letter-spacing: -1.4px;
    line-height: 1.04;
    margin: 0.14in 0 0.16in 0;
  }}
  .cover-title span {{ color: #2563eb; }}
  .cover-accent {{
    width: 48px;
    height: 3.5px;
    background: #2563eb;
    border-radius: 2px;
    margin: 0.22in 0;
  }}
</style>
</head>
<body>

<!-- ==================== SLIDE 1: EDITORIAL COVER ==================== -->
<section class="slide" style="padding: 0.52in 0.68in 0.44in 0.68in;">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.2in;">
    <div style="display:flex;align-items:center;gap:12px;">
      {LOGO_COVER}
      <div>
        <div style="font-size:9.5pt;font-weight:700;color:#2563eb;letter-spacing:0.4px;">2110366 CEDT EMBEDDED SYSTEMS · FINAL PROJECT 2026</div>
        <div style="font-size:8.6pt;color:#71717a;">Chulalongkorn University · Group G31 (putterlovemom2)</div>
      </div>
    </div>
    <div style="font-size:9.2pt;color:#71717a;font-weight:600;">ธันวาคม 2569</div>
  </div>

  <div class="cover-grid">
    <div>
      <h1 class="cover-title">Sleep<span>Guardian</span></h1>
      <div style="font-size:14.5pt;color:#3f3f46;line-height:1.45;font-weight:500;">
        ระบบตรวจวัดเสียงรบกวนและคุณภาพอากาศห้องนอน<br/>แบบ Zero-Docker บน Dual ESP32-S3
      </div>
      <div class="cover-accent"></div>
      <div style="display:flex;gap:18px;font-size:9.5pt;color:#52525b;font-weight:600;">
        <span><strong style="color:#2563eb;">On-MCU</strong> TinyML 2.3 KB</span>
        <span>·</span>
        <span><strong style="color:#2563eb;">0 B</strong> Raw Audio</span>
        <span>·</span>
        <span><strong style="color:#2563eb;">100%</strong> Offline Ready</span>
      </div>
    </div>
    <div>
      <img src="assets/3d_dorm_overview.jpg" class="media-img" style="height:4.35in;object-fit:cover;"/>
      <div class="cap" style="text-align:right;"><strong>3D Bedroom Digital Twin</strong> — Dual ESP32-S3 Sensor Node &amp; Standalone Gateway</div>
    </div>
  </div>

  <div class="spec-strip cols-4" style="margin-top:0.24in;">
    <div class="spec-col">
      <h4>6833211521</h4>
      <p><strong>นายภัทรดนัย อัคราช</strong><br/><span class="dim">Project Manager &amp; Test Lead</span></p>
    </div>
    <div class="spec-col">
      <h4>6833028021</h4>
      <p><strong>นายจิรณินท์ พิริยะวัฒน์</strong><br/><span class="dim">Hardware Assembly &amp; Wiring</span></p>
    </div>
    <div class="spec-col">
      <h4>6833072621</h4>
      <p><strong>นายณภัทร ศรวิชัย</strong><br/><span class="dim">System Architect &amp; Edge ML</span></p>
    </div>
    <div class="spec-col">
      <h4>6833249421</h4>
      <p><strong>นายศรวัสย์ ศรีสาคร</strong><br/><span class="dim">Enclosure &amp; 3D Modeling</span></p>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 2: PROBLEM & VALUE PROPOSITION ==================== -->
<section class="slide">
  {top_nav(0, 2)}
  <div class="kicker">Problem &amp; Value · I. ปัญหาและเป้าหมายระบบ (5 คะแนน)</div>
  <h1>ทำไมหอพักนิสิตจึงต้องการ SleepGuardian</h1>
  <div class="subtitle">รวมการแยกเสียงรบกวนบน MCU · คุณภาพอากาศ eCO₂/TVOC · และธงแจ้งเตือนออฟไลน์ไว้ในงบประหยัด โดยไม่บันทึกเสียงดิบ</div>

  <div class="stage">
    <div class="kpi-row">
      <div class="kpi-cell">
        <div class="kpi-val">31%</div>
        <div class="kpi-lbl">เสียงรบกวนการนอน</div>
        <div class="kpi-sub">เสียงกรน · เสียงคุย · นาฬิกาปลุก</div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-val ink">1,000+</div>
        <div class="kpi-lbl">ppm eCO₂ ห้องปิดแอร์</div>
        <div class="kpi-sub">อากาศอับสะสมทำให้ตื่นมาเพลีย</div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-val">~1,850 ฿</div>
        <div class="kpi-lbl">ต้นทุน Dual ESP32-S3</div>
        <div class="kpi-sub">ถูกกว่าอุปกรณ์พาณิชย์ 2–3 เท่า</div>
      </div>
      <div class="kpi-cell">
        <div class="kpi-val ink">0 Bytes</div>
        <div class="kpi-lbl">Raw Audio Stored</div>
        <div class="kpi-sub">ประมวลผลบน MCU + ล้าง RAM ทันที</div>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:1.15fr 1fr;gap:0.4in;align-items:center;flex:1;">
      <div>
        <table class="clean">
          <thead>
            <tr>
              <th>ความสามารถหลัก</th>
              <th style="text-align:center;color:#2563eb;">SleepGuardian</th>
              <th style="text-align:center;">Cloud Monitor</th>
              <th style="text-align:center;">Air Monitor</th>
            </tr>
          </thead>
          <tbody>
            <tr><td>On-MCU Audio AI (ไม่ส่งเสียงดิบ)</td><td style="text-align:center;"><span class="chk">✓</span></td><td style="text-align:center;"><span class="dash">—</span></td><td style="text-align:center;"><span class="dash">—</span></td></tr>
            <tr><td>วัดสภาพอากาศ eCO₂ / TVOC / T / RH</td><td style="text-align:center;"><span class="chk">✓</span></td><td style="text-align:center;"><span class="dash">—</span></td><td style="text-align:center;"><span class="chk">✓</span></td></tr>
            <tr><td>แจ้งเตือนกายภาพออฟไลน์ (SG90 + Buzzer)</td><td style="text-align:center;"><span class="chk">✓</span></td><td style="text-align:center;"><span class="dash">—</span></td><td style="text-align:center;"><span class="dash">—</span></td></tr>
            <tr><td>Hardware Privacy Mute ISR (&lt;1 ms)</td><td style="text-align:center;"><span class="chk">✓</span></td><td style="text-align:center;"><span class="dash">—</span></td><td style="text-align:center;"><span class="dash">—</span></td></tr>
            <tr><td>Zero-Docker ทำงานได้ 100% ไม่ง้อเน็ต</td><td style="text-align:center;"><span class="chk">✓</span></td><td style="text-align:center;"><span class="dash">—</span></td><td style="text-align:center;"><span class="chk">✓</span></td></tr>
            <tr><td><strong>ราคาโดยประมาณ (บาท)</strong></td><td style="text-align:center;"><strong style="color:#2563eb;">~฿1,850–2,400</strong></td><td style="text-align:center;color:#71717a;">฿5,000+</td><td style="text-align:center;color:#71717a;">฿2,600–3,800</td></tr>
          </tbody>
        </table>
      </div>
      <div>
        <img src="assets/3d_dorm_overview.jpg" class="media-img" style="height:2.85in;object-fit:cover;"/>
        <div class="cap"><strong>การจัดวางจริงในห้องนอน</strong> — Node ข้างเตียง + Gateway บนโต๊ะอ่านหนังสือ</div>
      </div>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 3: SYSTEM ARCHITECTURE (EXACT REFERENCE STYLE!) ==================== -->
<section class="slide">
  {top_nav(1, 3)}
  <div class="kicker">Architecture · Dual ESP32-S3 Zero-Docker + On-Device TinyML</div>
  <h1>System Architecture</h1>
  <div class="subtitle">จากเสียงดิบและอากาศจริงสู่ธงแจ้งเตือนและ 3D Dashboard ภายในบอร์ด ESP32-S3: <code>Local MQTT :1883</code> + <code>TLS Cloud</code></div>

  <div class="stage">
    <div style="flex:1;display:flex;align-items:center;justify-content:center;padding:0.04in 0;">
      <img src="assets/charts/diagram_arch_editorial.svg" style="width:100%;max-height:3.72in;object-fit:contain;display:block;"/>
    </div>

    <div class="spec-strip cols-5">
      <div class="spec-col">
        <h4>Board 1 · Sensor Node</h4>
        <p>ESP32-S3 · FreeRTOS<br/><span class="dim">INMP441 I²S · MPU-6050<br/>MAX30102 · DS3231 · KY-004</span></p>
      </div>
      <div class="spec-col">
        <h4>Board 2 · Gateway</h4>
        <p>PicoMQTT :1883 (QoS 1)<br/><span class="dim">AHT21 + ENS160 (I²C)<br/>SG90 GPIO 2 · Active Buzzer</span></p>
      </div>
      <div class="spec-col">
        <h4>On-Device TinyML</h4>
        <p>ESC-50 Real Audio<br/><span class="dim">20-D DSP + 14 Goertzel<br/>MLP 24 ReLU · 2.3 KB</span></p>
      </div>
      <div class="spec-col">
        <h4>3D &amp; Web Dashboard</h4>
        <p>ESP32 SPA :80 (gzip)<br/><span class="dim">Next.js + Three.js :3000<br/>SoftAP 192.168.4.1</span></p>
      </div>
      <div class="spec-col">
        <h4>Cloud &amp; Security</h4>
        <p>ThingSpeak TLS :8883<br/><span class="dim">Discord HTTPS Webhook<br/>Allowlist · 0 B Raw Audio</span></p>
      </div>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 4: 3D PLACEMENT & MULTI-NODE SCALABILITY ==================== -->
<section class="slide">
  {top_nav(1, 4)}
  <div class="kicker">Placement &amp; Scalability · II.2 การติดตั้งในห้องจริงและการขยายระบบหลายโหนด</div>
  <h1>3D Room Placement &amp; Multi-Node Scalability</h1>
  <div class="subtitle">รองรับการขยายจาก 1 เป็น N โหนดผ่าน <code>sleepguardian/node/&lt;id&gt;/telemetry</code> โดยไม่แก้โค้ด Gateway</div>

  <div class="stage">
    <div style="display:grid;grid-template-columns:1.45fr 1fr 1fr;gap:0.2in;align-items:start;">
      <div>
        <img src="assets/3d_dorm_dataflow.jpg" class="media-img" style="height:3.45in;object-fit:cover;"/>
        <div class="cap"><strong>Data Flow ในห้องนอนจริง</strong> — Wi-Fi Local MQTT + SG90 Flag + Cloud TLS</div>
      </div>
      <div>
        <img src="assets/3d_node_xray.jpg" class="media-img" style="height:3.45in;object-fit:cover;"/>
        <div class="cap"><strong>Board 1 X-Ray</strong> — โหนดหัวเตียง (INMP441 + I²C + ปุ่ม Mute)</div>
      </div>
      <div>
        <img src="assets/3d_gateway_xray.jpg" class="media-img" style="height:3.45in;object-fit:cover;"/>
        <div class="cap"><strong>Board 2 X-Ray</strong> — เกตเวย์โต๊ะทำงาน (AHT21/ENS160 + SG90)</div>
      </div>
    </div>

    <div class="spec-strip cols-4">
      <div class="spec-col">
        <h4>Topic Namespace</h4>
        <p><code>.../node/&lt;id&gt;/telemetry</code><br/><span class="dim">แยกโหนดและตรวจสิทธิ์ด้วย Allowlist</span></p>
      </div>
      <div class="spec-col">
        <h4>3-Node Stress Tested</h4>
        <p><strong>60 / 60 ACKs (0.0% Loss)</strong><br/><span class="dim">ทดสอบยิงพร้อมกัน 20 Hz · p50 68.2 ms</span></p>
      </div>
      <div class="spec-col">
        <h4>Headroom เหลือเฟือ</h4>
        <p><strong>PSRAM ว่าง 8,196 KB</strong><br/><span class="dim">Internal RAM 14.3% · Flash 33.5%</span></p>
      </div>
      <div class="spec-col">
        <h4>Zero-Docker Deployment</h4>
        <p><strong>Dual ESP32-S3 เท่านั้น</strong><br/><span class="dim">เสียบปลั๊กใช้ได้ทันที ไม่ง้อ PC/Raspberry Pi</span></p>
      </div>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 5: HARDWARE PROTOTYPE & PINOUT ==================== -->
<section class="slide">
  {top_nav(2, 5)}
  <div class="kicker">Hardware · III.1 ต้นแบบฮาร์ดแวร์ที่ประกอบและเดินสายจริง (Dual ESP32-S3)</div>
  <h1>Hardware Prototype &amp; Pinout</h1>
  <div class="subtitle">แยกภาระงานชัดเจนระหว่างฝั่งตรวจวัดเสียงความเร็วสูง (Board 1) และฝั่งรวมข้อมูล/สั่งการแอคชูเอเตอร์ (Board 2)</div>

  <div class="stage">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.28in;align-items:start;">
      <div>
        <img src="assets/hw_node_breadboard.jpg" class="media-img" style="height:3.25in;object-fit:cover;"/>
        <div class="cap"><strong>Board 1 — Sensor Node</strong> · <code>fw=3.0.1-esp32-node</code> · MAC <code>14:c1:9f:50:a4:68</code></div>
      </div>
      <div>
        <img src="assets/hw_gateway_board.jpg" class="media-img" style="height:3.25in;object-fit:cover;"/>
        <div class="cap"><strong>Board 2 — Standalone Gateway</strong> · <code>fw=3.0.0-esp32-gateway</code> · MAC <code>ec:d6:1b:3f:08:4c</code></div>
      </div>
    </div>

    <div class="spec-strip cols-2">
      <div class="spec-col">
        <h4>Board 1 Pinout (Sensor Node)</h4>
        <p>
          <code>INMP441 I²S</code> SCK=6 · WS=4 · SD=5 &nbsp;|&nbsp;
          <code>I²C Bus</code> SDA=2 · SCL=1 (MPU 0x69 · MAX 0x57 · RTC 0x68)<br/>
          <code>KY-004 Mute ISR</code> GPIO 15 &nbsp;|&nbsp;
          <code>KY-016 RGB</code> 11/12/13 &nbsp;|&nbsp;
          <span class="dim">LD2410C Optional UART 18/21</span>
        </p>
      </div>
      <div class="spec-col">
        <h4>Board 2 Pinout (Gateway + Actuator)</h4>
        <p>
          <code>AHT21 + ENS160</code> I²C SDA=8 · SCL=9 (0x38 · 0x53) &nbsp;|&nbsp;
          <code>SG90 Servo</code> Direct PWM GPIO 2 (LEDC 50 Hz)<br/>
          <code>Power Rail</code> 9V DC → 5V แยกเลี้ยง SG90 (Common GND) &nbsp;|&nbsp;
          <code>Buzzer</code> GPIO 1 &nbsp;|&nbsp; <code>RGB</code> 4/5/6
        </p>
      </div>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 6: EMBEDDED ENGINEERING DEPTH ==================== -->
<section class="slide">
  {top_nav(2, 6)}
  <div class="kicker">Embedded Depth · II'. ความลึกด้านวิศวกรรมฝังตัว 6 ระบบหลัก (10 คะแนน)</div>
  <h1>Embedded Engineering Depth</h1>
  <div class="subtitle">ออกแบบกลไกระดับฮาร์ดแวร์และเฟิร์มแวร์ครบทั้ง Interrupt · Bus Recovery · Store &amp; Replay · Zero-Trust · PWM Cut · FreeRTOS</div>

  <div class="stage">
    <div style="flex:1;display:flex;align-items:center;justify-content:center;">
      <img src="assets/charts/diagram_embedded_editorial.svg" style="width:100%;max-height:4.95in;object-fit:contain;display:block;"/>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 7: TINYML ARCHITECTURE & BUSINESS LOGIC ==================== -->
<section class="slide">
  {top_nav(3, 7)}
  <div class="kicker">Edge AI &amp; Policy · E3 On-MCU TinyML + E6 Closed-Loop Business Logic</div>
  <h1>On-Device TinyML &amp; Closed-Loop Policy</h1>
  <div class="subtitle">รันโมเดล <code>sg-mlp24-esc50-v1</code> (579 พารามิเตอร์ · 2.3 KB) บน ESP32-S3 และสั่งธง/แจ้งเตือนอัตโนมัติตามกติกาเวลา</div>

  <div class="stage">
    <div style="margin-bottom:0.12in;">
      <img src="assets/charts/diagram_ml_logic_editorial.svg" style="width:100%;max-height:2.45in;object-fit:contain;display:block;"/>
    </div>

    <div style="border-top:1px solid #e4e4e7;padding-top:0.14in;display:grid;grid-template-columns:0.85fr 1.55fr;gap:0.32in;align-items:center;">
      <div style="display:flex;flex-direction:column;gap:0.12in;">
        <div>
          <div style="font-size:9pt;font-weight:700;color:#2563eb;margin-bottom:2px;">DATASET &amp; VALIDATION</div>
          <div style="font-size:10.5pt;font-weight:700;color:#18181b;">ESC-50 เสียงจริง 100% (569 คลิป)</div>
          <div style="font-size:8.8pt;color:#71717a;">แบ่ง 5-Fold Cross-Validation · ประเมินบน Fold 5 (n=114) ที่โมเดลไม่เคยเห็น</div>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.14in;border-top:1px solid #f4f4f5;padding-top:0.1in;">
          <div>
            <div style="font-size:20pt;font-weight:800;color:#2563eb;line-height:1;">71.9%</div>
            <div style="font-size:8.4pt;color:#52525b;margin-top:3px;">Accuracy / Macro-F1<br/><span style="color:#a1a1aa;">สูงกว่าสุ่ม 2.16×</span></div>
          </div>
          <div>
            <div style="font-size:20pt;font-weight:800;color:#18181b;line-height:1;">2.3 KB</div>
            <div style="font-size:8.4pt;color:#52525b;margin-top:3px;">Float32 Weights<br/><span style="color:#a1a1aa;">0 B Raw Audio</span></div>
          </div>
        </div>
      </div>
      <div>
        <img src="assets/charts/mpl_ai_performance.png" style="width:100%;max-height:2.4in;object-fit:contain;display:block;"/>
      </div>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 8: LIVE DASHBOARD & 3D WEBGL ==================== -->
<section class="slide">
  {top_nav(4, 8)}
  <div class="kicker">User Interface · III.1 + M6 Embedded Web SPA &amp; 3D Bedroom Visualization</div>
  <h1>Live Dashboard &amp; 3D Visualization</h1>
  <div class="subtitle">ดูค่าเซนเซอร์เรียลไทม์ สั่งยกธง SG90 และตรวจสถานะฮาร์ดแวร์ได้ทั้งจาก ESP32 โดยตรง (<code>:80</code>) และ Next.js (<code>:3000</code>)</div>

  <div class="stage">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.26in;align-items:start;">
      <div>
        <img src="assets/dash_embedded_live.jpg" class="media-img" style="height:3.5in;object-fit:cover;object-position:top;"/>
        <div class="cap"><strong>Overview Dashboard</strong> — 3D ห้องนอนสด · ค่า AHT21/ENS160 จริง · สัญญาณเสียงและปุ่มสั่งธง</div>
      </div>
      <div>
        <img src="assets/dash_healthcheck.jpg" class="media-img" style="height:3.5in;object-fit:cover;object-position:top;"/>
        <div class="cap"><strong>Devices &amp; Diagnostics</strong> — เช็ก MAC, Firmware, RSSI, ขา Pinout และปุ่มทดสอบ SG90 / Buzzer</div>
      </div>
    </div>

    <div class="spec-strip cols-4">
      <div class="spec-col">
        <h4>Embedded UI (:80)</h4>
        <p>ฝังใน Flash ESP32-S3<br/><span class="dim">หน้า <code>/</code> และ <code>/3d</code> แบบ gzip</span></p>
      </div>
      <div class="spec-col">
        <h4>Next.js 3D (:3000)</h4>
        <p>Three.js Interactive Room<br/><span class="dim">อัปเดตสถานะธง/เสียง/อากาศสด</span></p>
      </div>
      <div class="spec-col">
        <h4>Manual &amp; Auto Control</h4>
        <p><code>POST /api/flag</code><br/><span class="dim">สั่งยกธง 70° · ทดสอบ Buzzer ได้ทันที</span></p>
      </div>
      <div class="spec-col">
        <h4>Offline Fallback</h4>
        <p>SoftAP <code>192.168.4.1</code><br/><span class="dim">เข้าใช้งานได้แม้ห้องสอบไม่มี Wi-Fi</span></p>
      </div>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 9: LIVE DEMONSTRATION FLOW ==================== -->
<section class="slide">
  {top_nav(4, 9)}
  <div class="kicker">Live Demo · V. การสาธิตการทำงานจริงหน้าชั้นเรียน (5 ขั้นตอน · ~2.5 นาที)</div>
  <h1>Live Demonstration Flow</h1>
  <div class="subtitle">พิสูจน์ครบทุกข้อบังคับ M1–M7 และ Embedded Depth E1–E8 บนฮาร์ดแวร์จริงทั้ง 2 บอร์ด</div>

  <div class="stage">
    <div style="flex:1;display:flex;align-items:center;justify-content:center;padding:0.15in 0;">
      {DEMO_FLOW_SVG}
    </div>

    <div class="spec-strip cols-3">
      <div class="spec-col">
        <h4>ESP32 Embedded UI</h4>
        <p><code>http://&lt;GW_IP&gt;/</code> &amp; <code>/3d</code><br/><span class="dim">เปิดจากมือถือหรือเบราว์เซอร์ได้ทันทีไม่ต้องรันเซิร์ฟเวอร์</span></p>
      </div>
      <div class="spec-col">
        <h4>Next.js 3D Room UI</h4>
        <p><code>http://localhost:3000</code> &amp; <code>/devices</code><br/><span class="dim">เชื่อมต่อตรงกับ Gateway REST API แบบเรียลไทม์</span></p>
      </div>
      <div class="spec-col">
        <h4>Zero-Internet Fallback (Plan B)</h4>
        <p>Wi-Fi <code>SleepGuardian-GW</code> → <code>192.168.4.1</code><br/><span class="dim">สาธิตครบทุกฟีเจอร์ได้ 100% แม้ไม่มีอินเทอร์เน็ต</span></p>
      </div>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 10: TEST MATRIX & AUTO-RECOVERY ==================== -->
<section class="slide">
  {top_nav(5, 10)}
  <div class="kicker">Testing &amp; Robustness · IV.1 Test Matrix (3 คะแนน) + III.3 Auto-Recovery</div>
  <h1>Test Matrix &amp; Auto-Recovery</h1>
  <div class="subtitle">ทดสอบครบทั้งภาวะปกติ (Normal) · ภาวะสุดขีด (Edge) · และภาวะขัดข้อง (Failure) ผ่านครบ 7/7 กรณี</div>

  <div class="stage">
    <table class="clean" style="margin-bottom:0.14in;">
      <thead>
        <tr>
          <th style="width:6%;">ID</th>
          <th style="width:12%;">Type</th>
          <th style="width:36%;">Test Trigger</th>
          <th style="width:36%;">Measured Outcome</th>
          <th style="width:10%;text-align:right;">Status</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>T1</strong></td><td><span class="tag norm">NORMAL</span></td><td><code>node-01</code> 1 Hz + <code>AHT21/ENS160</code></td><td>Live <code>:80</code>/<code>:3000</code> + ThingSpeak TLS + Discord</td><td style="text-align:right;"><span class="tag pass">PASS ✓</span></td></tr>
        <tr><td><strong>T2</strong></td><td><span class="tag norm">NORMAL</span></td><td><code>POST /api/flag</code> &amp; Policy <code>20/30s</code></td><td>SG90 <code>0°↔70°</code> + 600ms PWM Cut + Buzzer</td><td style="text-align:right;"><span class="tag pass">PASS ✓</span></td></tr>
        <tr><td><strong>T3</strong></td><td><span class="tag edge">EDGE</span></td><td>3 Nodes @ 20 Hz (<code>run_benchmark.py</code>)</td><td><strong>60/60 ACKs (0.0% loss)</strong> · p50 68.2 ms</td><td style="text-align:right;"><span class="tag pass">PASS ✓</span></td></tr>
        <tr><td><strong>T4</strong></td><td><span class="tag edge">EDGE</span></td><td>Unauthorized <code>node-sim-03</code> + <code>raw_audio</code></td><td>Allowlist &amp; Privacy Filter Rejected 100%</td><td style="text-align:right;"><span class="tag pass">PASS ✓</span></td></tr>
        <tr><td><strong>T5</strong></td><td><span class="tag fail">FAILURE</span></td><td>10× Dup + <code>seq 32→31</code> + 20× Backlog</td><td><strong>10/10</strong> dedup · OOO ok · <strong>20/20</strong> in 1.98s</td><td style="text-align:right;"><span class="tag pass">PASS ✓</span></td></tr>
        <tr><td><strong>T6</strong></td><td><span class="tag fail">FAILURE</span></td><td>Forced I²C <code>SDA=LOW</code> Stuck at Boot</td><td>9-Clock Recovery → Wi-Fi &amp; SG90 Boot OK</td><td style="text-align:right;"><span class="tag pass">PASS ✓</span></td></tr>
        <tr><td><strong>T7</strong></td><td><span class="tag fail">FAILURE</span></td><td>Press <code>KY-004 (GPIO 15)</code> Mid-Stream</td><td>ISR <code>&lt;1 ms</code> → I²S Cut · LED Red · <code>MUTED</code></td><td style="text-align:right;"><span class="tag pass">PASS ✓</span></td></tr>
      </tbody>
    </table>

    <div style="border-top:1px solid #e4e4e7;padding-top:0.12in;">
      <div style="font-size:8.8pt;font-weight:700;color:#2563eb;letter-spacing:0.4px;margin-bottom:4px;">AUTO-RECOVERY FLOW (WHEN WI-FI / POWER DROPS)</div>
      {RECOVERY_FLOW_SVG}
    </div>
  </div>
</section>

<!-- ==================== SLIDE 11: QUANTITATIVE METRICS & COST (MATPLOTLIB) ==================== -->
<section class="slide">
  {top_nav(5, 11)}
  <div class="kicker">Quantitative Analysis · IV.2–3 ผลวัดเชิงปริมาณจริงและต้นทุนเปรียบเทียบ (7 คะแนน)</div>
  <h1>Benchmark Metrics &amp; Cost Analysis</h1>
  <div class="subtitle">สร้างจากข้อมูลทดสอบฮาร์ดแวร์จริงใน <code>benchmark_results.json</code> และ <code>ml/benchmark_report.json</code> (Matplotlib 300 DPI)</div>

  <div class="stage">
    <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:0.24in;align-items:center;padding-bottom:0.12in;">
      <div style="border-right:1px solid #f4f4f5;padding-right:0.18in;">
        <img src="assets/charts/mpl_latency_distribution.png" style="width:100%;max-height:3.05in;object-fit:contain;display:block;"/>
      </div>
      <div>
        <img src="assets/charts/mpl_reliability_and_resources.png" style="width:100%;max-height:3.05in;object-fit:contain;display:block;"/>
      </div>
    </div>

    <div style="border-top:1px solid #e4e4e7;padding-top:0.1in;">
      <img src="assets/charts/mpl_cost_comparison.png" style="width:100%;max-height:1.78in;object-fit:contain;display:block;"/>
    </div>
  </div>
</section>

<!-- ==================== SLIDE 12: ENGINEERING FIXES, M1-M8 & TEAM G31 ==================== -->
<section class="slide">
  {top_nav(5, 12)}
  <div class="kicker">Summary &amp; Team · บทเรียนทางวิศวกรรม · ความครบถ้วน M1–M8 &amp; ทีมงาน G31</div>
  <h1>Key Engineering Fixes &amp; Team G31</h1>
  <div class="subtitle">ปัญหาหน้างานที่แก้จบจริงบนฮาร์ดแวร์ · เช็กลิสต์ส่งงานครบทุกข้อ · พร้อมเปิดรับคำถาม (Q&amp;A)</div>

  <div class="stage">
    <div style="display:grid;grid-template-columns:1.1fr 1fr;gap:0.42in;align-items:start;flex:1;">
      <!-- Left: Problem -> Fix open list -->
      <div>
        <div style="font-size:9pt;font-weight:700;color:#2563eb;letter-spacing:0.4px;margin-bottom:8px;">REAL HARDWARE PROBLEMS SOLVED</div>
        <table class="clean">
          <tbody>
            <tr>
              <td style="width:44%;"><strong style="color:#dc2626;">✗</strong> I²C <code>SDA=LOW</code> ค้างตอนบูต</td>
              <td><strong style="color:#2563eb;">→</strong> Pre-boot 9-Clock Recovery บน GPIO 8/9</td>
            </tr>
            <tr>
              <td><strong style="color:#dc2626;">✗</strong> SG90 สั่นค้างและบอร์ดรีบูต</td>
              <td><strong style="color:#2563eb;">→</strong> แยกไฟ 5V จาก 9V DC + ตัด PWM หลัง 600ms</td>
            </tr>
            <tr>
              <td><strong style="color:#dc2626;">✗</strong> ไฟ/Wi-Fi หลุดระหว่างทดสอบ</td>
              <td><strong style="color:#2563eb;">→</strong> SoftAP Fallback + PSRAM Backlog Replay 20/20</td>
            </tr>
            <tr>
              <td><strong style="color:#dc2626;">✗</strong> ความเสี่ยงหลุด API Key / เสียงดิบ</td>
              <td><strong style="color:#2563eb;">→</strong> ล้าง RAM ทันที (0 B) + Gitignore <code>secrets.h</code></td>
            </tr>
          </tbody>
        </table>

        <div style="border-top:1px solid #e4e4e7;margin-top:0.18in;padding-top:0.14in;">
          <div style="font-size:9pt;font-weight:700;color:#2563eb;letter-spacing:0.4px;margin-bottom:8px;">MANDATORY REQUIREMENTS (M1–M8)</div>
          <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;font-size:8.8pt;">
            <div><span class="chk">✓</span> <strong>M1</strong> Sensors</div>
            <div><span class="chk">✓</span> <strong>M2</strong> Actuator</div>
            <div><span class="chk">✓</span> <strong>M3</strong> Comms</div>
            <div><span class="chk">✓</span> <strong>M4</strong> Logic</div>
            <div><span class="chk">✓</span> <strong>M5</strong> Cloud TLS</div>
            <div><span class="chk">✓</span> <strong>M6</strong> Dashboard</div>
            <div><span class="chk">✓</span> <strong>M7</strong> Working</div>
            <div><span class="chk">✓</span> <strong>M8</strong> Git Repo</div>
          </div>
        </div>
      </div>

      <!-- Right: Team Photo & Clean Directory -->
      <div>
        <img src="assets/team_bench_integration.jpg" class="media-img" style="height:2.7in;object-fit:cover;object-position:center 28%;"/>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.12in 0.22in;margin-top:0.14in;font-size:8.8pt;">
          <div><strong>นายภัทรดนัย อัคราช</strong> <span style="color:#a1a1aa;">6833211521</span><div style="color:#71717a;">PM &amp; Test Lead</div></div>
          <div><strong>นายจิรณินท์ พิริยะวัฒน์</strong> <span style="color:#a1a1aa;">6833028021</span><div style="color:#71717a;">Hardware &amp; Wiring</div></div>
          <div><strong>นายณภัทร ศรวิชัย</strong> <span style="color:#a1a1aa;">6833072621</span><div style="color:#71717a;">Architect &amp; Edge ML</div></div>
          <div><strong>นายศรวัสย์ ศรีสาคร</strong> <span style="color:#a1a1aa;">6833249421</span><div style="color:#71717a;">Enclosure &amp; 3D</div></div>
        </div>
      </div>
    </div>
  </div>
</section>

</body>
</html>
"""


def main():
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(SLIDES_HTML)

    # Create temporary HTML at docs/ root so relative `assets/...` paths resolve cleanly
    tmp_html = os.path.join(DOCS, "_tmp_slides_build.html")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(SLIDES_HTML)

    try:
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={OUT_PDF}",
            f"file://{tmp_html}",
        ]
        subprocess.run(cmd, check=True)
        print(f"Generated Slides PDF: {OUT_PDF} ({os.path.getsize(OUT_PDF)} bytes)")
    finally:
        if os.path.exists(tmp_html):
            os.remove(tmp_html)


if __name__ == "__main__":
    main()
