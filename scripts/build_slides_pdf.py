#!/usr/bin/env python3
"""
Builds polished Thai-primary 12-slide 16:9 widescreen PDF (docs/submission/G31_SleepGuardian_Slides.pdf)
aligned 1:1 with the 70-point CEDT Embedded Systems 2026 marking rubric (I -> II -> II' -> III -> Live Demo -> IV -> Summary).
Includes SleepGuardian SVG Logo, inline vector icons, 4 3D dorm bedroom renders, JSON contract,
real hardware & enclosure photos, ESC-50 Confusion Matrix, 7-case Test Plan (Normal/Edge/Failure),
real-data SVG benchmark charts, live dashboard screenshots, and Team G31 collaboration gallery.
"""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_PATH = os.path.join(ROOT, "docs", "submission", "html", "G31_SleepGuardian_Slides.html")
PDF_PATH = os.path.join(ROOT, "docs", "submission", "G31_SleepGuardian_Slides.pdf")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

LOGO_LG = """<svg viewBox="0 0 64 64" width="64" height="64" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#3b82f6"/><stop offset="55%" stop-color="#6366f1"/><stop offset="100%" stop-color="#06b6d4"/></linearGradient></defs><path d="M32 4 L56 13 V31 C56 46 45 55.5 32 60 C19 55.5 8 46 8 31 V13 Z" fill="url(#g1)"/><path d="M36 18 A12 12 0 1 0 47 35 A9.5 9.5 0 1 1 36 18 Z" fill="#fef08a"/><polyline points="16,41 23,41 27,34 31,46 35,38 39,41 48,41" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

LOGO_SM = """<svg viewBox="0 0 64 64" width="22" height="22" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;"><path d="M32 4 L56 13 V31 C56 46 45 55.5 32 60 C19 55.5 8 46 8 31 V13 Z" fill="#2563eb"/><path d="M36 18 A12 12 0 1 0 47 35 A9.5 9.5 0 1 1 36 18 Z" fill="#fef08a"/><polyline points="16,41 23,41 27,34 31,46 35,38 39,41 48,41" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

ICO_SHIELD = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:6px;"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>"""
ICO_ALERT = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:6px;"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>"""
ICO_CPU = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>"""
ICO_ZAP = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>"""
ICO_WIFI = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>"""
ICO_LOCK = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>"""
ICO_MIC = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>"""
ICO_BOX = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>"""
ICO_BELL = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>"""
ICO_WRENCH = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>"""
ICO_CHECK = """<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><polyline points="20 6 9 17 4 12"/></svg>"""

SLIDES_HTML = f"""<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8"/>
<base href="../../"/>
<title>SleepGuardian G31 — สไลด์นำเสนอฉบับสมบูรณ์ (12 สไลด์ตรงเกณฑ์ 70 คะแนน)</title>
<style>
  @page {{ size: 13.333in 7.5in; margin: 0; }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0;
    font-family: 'Sukhumvit Set', 'Thonburi', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
    background: #0f172a;
    color: #0f172a;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .slide {{
    width: 13.333in;
    height: 7.5in;
    page-break-after: always;
    position: relative;
    overflow: hidden;
    padding: 0.42in 0.54in 0.48in 0.54in;
    background: linear-gradient(180deg, #f8fafc 0%, #ffffff 100%);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .slide.dark {{
    background: radial-gradient(circle at 82% 16%, #1e3a8a 0%, #0f172a 55%, #020617 100%);
    color: #f8fafc;
  }}
  .top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1.5px solid #cbd5e1;
    padding-bottom: 7px;
    margin-bottom: 10px;
  }}
  .slide.dark .top-bar {{ border-bottom-color: #334155; }}
  .brand-left {{ display: flex; align-items: center; gap: 8px; }}
  .pill {{
    display: inline-block;
    background: #dbeafe;
    color: #1e3a8a;
    font-size: 9.5pt;
    font-weight: 700;
    padding: 3px 11px;
    border-radius: 999px;
  }}
  .pill.green {{ background: #d1fae5; color: #065f46; }}
  .pill.orange {{ background: #ffedd5; color: #9a3412; }}
  .pill.indigo {{ background: #e0e7ff; color: #3730a3; }}
  .slide.dark .pill {{ background: rgba(59,130,246,0.22); color: #bfdbfe; border: 1px solid #60a5fa; }}
  .speaker {{ font-size: 10pt; color: #475569; font-weight: 600; }}
  .slide.dark .speaker {{ color: #94a3b8; }}
  h1 {{ font-size: 32pt; margin: 0; line-height: 1.1; letter-spacing: -0.02em; }}
  h2 {{ font-size: 21pt; margin: 0 0 8px 0; color: #0f172a; line-height: 1.18; }}
  .slide.dark h2 {{ color: #ffffff; }}
  h3 {{ font-size: 12.5pt; margin: 0 0 5px 0; color: #1d4ed8; }}
  .slide.dark h3 {{ color: #93c5fd; }}
  .content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.22in; }}
  .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.16in; }}
  .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.14in; }}
  .card {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 11px;
    padding: 0.14in 0.18in;
    box-shadow: 0 2px 6px rgba(15,23,42,0.04);
  }}
  .card.blue {{ border-top: 4px solid #1d4ed8; }}
  .card.green {{ border-top: 4px solid #059669; }}
  .card.orange {{ border-top: 4px solid #ea580c; }}
  .card.indigo {{ border-top: 4px solid #4f46e5; }}
  .slide.dark .card {{
    background: rgba(30,41,59,0.72);
    border-color: #334155;
    color: #e2e8f0;
  }}
  ul, ol {{ margin: 4px 0 0 0; padding-left: 18px; font-size: 11.2pt; line-height: 1.44; }}
  li {{ margin-bottom: 4px; }}
  code {{
    font-family: 'SF Mono', Menlo, monospace;
    font-size: 9.2pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 1px 4px;
    border-radius: 4px;
  }}
  .slide.dark code {{ background: #1e293b; color: #93c5fd; }}
  .kpi-num {{ font-size: 21pt; font-weight: 800; color: #38bdf8; line-height: 1.05; }}
  .kpi-sub {{ font-size: 8.5pt; color: #cbd5e1; margin-top: 3px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 9.6pt; background: #fff; border-radius: 9px; overflow: hidden; border: 1px solid #cbd5e1; }}
  th {{ background: #1e293b; color: #fff; text-align: left; padding: 6px 8px; font-weight: 700; }}
  td {{ padding: 5px 8px; border-bottom: 1px solid #e2e8f0; vertical-align: top; line-height: 1.32; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .badge {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 8.5pt; font-weight: 700; }}
  .badge.ok {{ background: #d1fae5; color: #065f46; }}
  .badge.edge {{ background: #dbeafe; color: #1e40af; }}
  .badge.fail {{ background: #ffedd5; color: #9a3412; }}
  .photo-tile {{
    background: #fff;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .photo-tile img {{ width: 100%; object-fit: cover; display: block; }}
  .photo-tile .cap {{ padding: 5px 8px; font-size: 9.2pt; color: #334155; line-height: 1.28; background: #fff; }}
  .code-box {{
    background: #0f172a;
    color: #e2e8f0;
    border-radius: 8px;
    padding: 6px 10px;
    font-family: 'SF Mono', Menlo, monospace;
    font-size: 8.2pt;
    line-height: 1.4;
    overflow-wrap: anywhere;
  }}
  .footer {{
    display: flex;
    justify-content: space-between;
    font-size: 9pt;
    color: #64748b;
    border-top: 1px solid #e2e8f0;
    padding-top: 6px;
    margin-top: 8px;
  }}
  .slide.dark .footer {{ border-top-color: #334155; color: #94a3b8; }}
</style>
</head>
<body>

<!-- ==================== SLIDE 1: COVER ==================== -->
<section class="slide dark">
  <div class="top-bar">
    <span class="pill">CEDT EMBEDDED SYSTEMS FINAL PROJECT 2026 · SMART DEVICES</span>
    <span class="speaker">กลุ่ม G31 (putterlovemom2) · ภาควิชาวิศวกรรมคอมพิวเตอร์ จุฬาลงกรณ์มหาวิทยาลัย</span>
  </div>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.35fr 1fr;gap:0.32in;align-items:center;margin-bottom:0.2in;">
      <div>
        <div style="display:flex;align-items:center;gap:14px;margin-bottom:8px;">
          {LOGO_LG}
          <div>
            <h1>SleepGuardian</h1>
            <div style="font-size:12.5pt;color:#93c5fd;font-weight:600;">Privacy-First Edge-AI Dormitory Sleep Monitor</div>
          </div>
        </div>
        <p style="font-size:14.5pt;color:#e2e8f0;margin:8px 0 14px 0;line-height:1.42;">
          ระบบติดตามสภาพแวดล้อมการนอนในหอพักแบบเน้นความเป็นส่วนตัวด้วย Edge AI<br/>
          <span style="font-size:11.8pt;color:#94a3b8;">Dual ESP32-S3 ไร้ Docker · Audio AI บน MCU · แอคชูเอเตอร์ปิดวงจรออฟไลน์ · TLS Cloud</span>
        </p>
        <div class="grid-4" style="gap:9px;">
          <div class="card" style="padding:9px;"><div class="kpi-num">3.45 ms</div><div class="kpi-sub">Commit-to-ACK p50</div></div>
          <div class="card" style="padding:9px;"><div class="kpi-num" style="color:#34d399;">0.0%</div><div class="kpi-sub">Packet Loss (3 โหนด)</div></div>
          <div class="card" style="padding:9px;"><div class="kpi-num" style="color:#fb923c;">71.9%</div><div class="kpi-sub">ESC-50 F1 บน MCU</div></div>
          <div class="card" style="padding:9px;"><div class="kpi-num" style="color:#a5b4fc;">10/10</div><div class="kpi-sub">Embedded Depth</div></div>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:9px;">
        <div style="background:rgba(255,255,255,0.96);border-radius:11px;padding:8px;text-align:center;">
          <img src="assets/mod_esp32s3.png" style="width:100%;height:1.38in;object-fit:contain;"/>
          <div style="color:#0f172a;font-size:8.8pt;font-weight:700;">Dual ESP32-S3-DevKitC-1</div>
        </div>
        <div style="background:rgba(255,255,255,0.96);border-radius:11px;padding:8px;text-align:center;">
          <img src="assets/mod_sg90.jpg" style="width:100%;height:1.38in;object-fit:contain;"/>
          <div style="color:#0f172a;font-size:8.8pt;font-weight:700;">SG90 Flag Actuator (GPIO 2)</div>
        </div>
        <div style="grid-column:span 2;border-radius:11px;overflow:hidden;border:1.5px solid #334155;">
          <img src="assets/dash_embedded_live.jpg" style="width:100%;height:1.72in;object-fit:cover;display:block;"/>
        </div>
      </div>
    </div>
    <div class="grid-4" style="font-size:9.8pt;color:#e2e8f0;background:rgba(15,23,42,0.6);border:1px solid #334155;border-radius:10px;padding:9px 13px;">
      <div><strong>6833211521</strong> · นายภัทรดนัย อัคราช<br/><span style="color:#94a3b8;">Project Manager &amp; Test Lead</span></div>
      <div><strong>6833028021</strong> · นายจิรณินท์ พิริยะวัฒน์<br/><span style="color:#94a3b8;">HW Assembly &amp; Board Wiring</span></div>
      <div><strong>6833072621</strong> · นายณภัทร ศรวิชัย<br/><span style="color:#94a3b8;">Architect, Circuit &amp; On-Device ML</span></div>
      <div><strong>6833249421</strong> · นายศรวัสย์ ศรีสาคร<br/><span style="color:#94a3b8;">Enclosure &amp; 3D Mechanical</span></div>
    </div>
  </div>
  <div class="footer">
    <span>GitHub: https://github.com/fifaak/embed_finalproj</span>
    <span>สไลด์ 1 / 12 · 0:00–0:25</span>
  </div>
</section>

<!-- ==================== SLIDE 2: I. PROBLEM, PRIVACY FLOW & VISUAL MATRIX ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">I. นิยามปัญหา ช่องว่างตลาด &amp; Privacy by Design (5 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (0:25–1:10)</span>
  </div>
  <h2>ทำไมต้อง SleepGuardian? รวม 3 สิ่งที่อุปกรณ์ในตลาดยังขาดไว้ในงบ ~฿2,400</h2>
  <div class="content">
    <div class="grid-3" style="margin-bottom:0.16in;">
      <div class="card orange" style="text-align:center;padding:0.14in;">
        <div style="font-size:24pt;font-weight:800;color:#ea580c;line-height:1.05;">&gt;1,200 ppm</div>
        <div style="font-size:11.5pt;font-weight:700;color:#0f172a;margin:4px 0;">CO₂ สะสมในห้องแอร์ปิด</div>
        <div style="font-size:9.3pt;color:#475569;">อากาศอับ · นอนไม่เต็มอิ่ม · ตื่นมาอ่อนเพลีย</div>
      </div>
      <div class="card blue" style="text-align:center;padding:0.14in;">
        <div style="font-size:24pt;font-weight:800;color:#1d4ed8;line-height:1.05;">3 Classes</div>
        <div style="font-size:11.5pt;font-weight:700;color:#0f172a;margin:4px 0;">เสียงรบกวน &amp; นาฬิกาปลุกค้าง</div>
        <div style="font-size:9.3pt;color:#475569;"><code>ambient</code> · <code>snore</code> · <code>talking_alarm</code> (Non-Medical)</div>
      </div>
      <div class="card green" style="text-align:center;padding:0.14in;">
        <div style="font-size:24pt;font-weight:800;color:#059669;line-height:1.05;">0 Bytes</div>
        <div style="font-size:11.5pt;font-weight:700;color:#0f172a;margin:4px 0;">เสียงดิบออกนอกบอร์ด (M7)</div>
        <div style="font-size:9.3pt;color:#475569;"><code>memset()</code> ล้าง RAM + ปุ่ม Mute <code>KY-004</code> (&lt;1 ms)</div>
      </div>
    </div>
    <table style="font-size:10pt;">
      <thead>
        <tr>
          <th style="width:24%;">ผลิตภัณฑ์</th>
          <th style="width:14%;text-align:center;">วัด CO₂ / อากาศ</th>
          <th style="width:15%;text-align:center;">On-MCU Audio AI</th>
          <th style="width:15%;text-align:center;">Actuator ออฟไลน์</th>
          <th style="width:18%;text-align:center;">ไม่ส่งเสียงขึ้น Cloud</th>
          <th style="width:14%;text-align:center;">ราคาโดยประมาณ</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>Withings Sleep Analyzer</strong></td><td style="text-align:center;color:#dc2626;font-weight:700;">✗ ไม่มี</td><td style="text-align:center;color:#d97706;font-weight:700;">Cloud</td><td style="text-align:center;color:#dc2626;font-weight:700;">✗ ไม่มี</td><td style="text-align:center;color:#dc2626;font-weight:700;">✗ ระบบปิด</td><td style="text-align:center;">~฿5,500</td></tr>
        <tr><td><strong>Amazon Halo Rise</strong></td><td style="text-align:center;color:#dc2626;font-weight:700;">✗ ไม่วัด CO₂</td><td style="text-align:center;color:#d97706;font-weight:700;">Cloud</td><td style="text-align:center;color:#d97706;font-weight:700;">ต้องต่อเน็ต</td><td style="text-align:center;color:#dc2626;font-weight:700;">✗ ส่ง Cloud</td><td style="text-align:center;">~฿5,000</td></tr>
        <tr><td><strong>Eve Room / Qingping Air</strong></td><td style="text-align:center;color:#059669;font-weight:700;">✓ มี</td><td style="text-align:center;color:#dc2626;font-weight:700;">✗ ไม่มี</td><td style="text-align:center;color:#dc2626;font-weight:700;">✗ ไม่มี</td><td style="text-align:center;color:#64748b;">—</td><td style="text-align:center;">~฿2,600–3,800</td></tr>
        <tr style="background:#ecfdf5;"><td><strong style="color:#065f46;">SleepGuardian G31 (ของเรา)</strong></td><td style="text-align:center;color:#047857;font-weight:800;">✓ 6+ เซ็นเซอร์</td><td style="text-align:center;color:#047857;font-weight:800;">✓ MLP 2.3 KB</td><td style="text-align:center;color:#047857;font-weight:800;">✓ SG90 + Buzzer</td><td style="text-align:center;color:#047857;font-weight:800;">✓ 100% Local RAM</td><td style="text-align:center;color:#047857;font-weight:800;">~฿2,400</td></tr>
      </tbody>
    </table>
  </div>
  <div class="footer"><span>I. Problem Definition (Relevance 3 + Evidence 2) · Target: Dorm Students (Multi-Node Scalable)</span><span>สไลด์ 2 / 12 · 0:25–1:10</span></div>
</section>

<!-- ==================== SLIDE 3: 3D BEDROOM USE-CASE PLACEMENT ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill green">ภาพจำลอง 3 มิติ · ตำแหน่งติดตั้งจริงในห้องนอน (3D Digital Twin)</span></div>
    <span class="speaker">ผู้บรรยาย: นายศรวัสย์ ศรีสาคร (1:10–1:45)</span>
  </div>
  <h2>การใช้งานจริงในห้องนอนหอพัก: ตำแหน่งติดตั้ง &amp; ภายในกล่อง (แบบเดียวกับ <code>/3d</code>)</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.15in;">
      <div class="photo-tile">
        <img src="assets/3d_dorm_overview.jpg" style="height:2.18in;object-fit:cover;"/>
        <div class="cap"><strong>1. ภาพรวมตำแหน่งในห้องนอน:</strong> <strong>Box 1 (Sensor Node)</strong> วางโต๊ะหัวเตียงข้างหมอน · <strong>Box 2 (Gateway)</strong> วางโต๊ะทำงานข้างโน้ตบุ๊กแดชบอร์ด</div>
      </div>
      <div class="photo-tile">
        <img src="assets/3d_dorm_dataflow.jpg" style="height:2.18in;object-fit:cover;"/>
        <div class="cap"><strong>2. เส้นทางข้อมูล End-to-End 3 มิติ:</strong> Wi-Fi SoftAP <code>Node → Gateway MQTT + ACK</code> · แดชบอร์ด <code>:80/:3000</code> · <code>ThingSpeak TLS</code> &amp; <code>Discord HTTPS</code></div>
      </div>
      <div class="photo-tile">
        <img src="assets/3d_node_xray.jpg" style="height:2.05in;object-fit:cover;"/>
        <div class="cap"><strong>3. ภายใน Box 1 (หัวเตียง — X-ray):</strong> ไมค์ <code>INMP441</code> หันหาเตียง · ปุ่ม Mute <code>KY-004</code> เอื้อมกดได้จากเตียง · <code>MPU-6050</code> + <code>DS3231</code> + <code>RGB LED</code></div>
      </div>
      <div class="photo-tile">
        <img src="assets/3d_gateway_xray.jpg" style="height:2.05in;object-fit:cover;"/>
        <div class="cap"><strong>4. ภายใน Box 2 (โต๊ะทำงาน — X-ray):</strong> <code>ENS160+AHT21</code> ชิดช่องลมวัดอากาศจริง · ธง <strong>SG90 ยก 70° (GPIO 2)</strong> เห็นชัดจากเตียง · รางไฟ 5 V แยก</div>
      </div>
    </div>
  </div>
  <div class="footer"><span>Interactive Three.js 3D Model เสิร์ฟตรงจากแฟลช ESP32 (/3d, gzip 26.9 KB) และ Next.js (:3000)</span><span>สไลด์ 3 / 12 · 1:10–1:45</span></div>
</section>

<!-- ==================== SLIDE 4: II. ARCHITECTURE, JSON CONTRACT & PROPOSAL 4.4 ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill indigo">II. สถาปัตยกรรม Message Format &amp; Scalability (5 คะแนน) + Brief 4.4</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (1:45–2:35)</span>
  </div>
  <h2>Dual ESP32-S3 ไร้ Docker · JSON Contract · รองรับหลายโหนด &amp; การปรับปรุงจาก Proposal</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.45fr 1fr;gap:0.18in;align-items:stretch;">
      <div style="display:flex;flex-direction:column;gap:8px;">
        <div class="card" style="padding:8px;flex:1;display:flex;align-items:center;">
          <img src="assets/charts/diagram_architecture_th.png" style="width:100%;height:auto;display:block;border-radius:6px;"/>
        </div>
        <div class="code-box">
          <div style="color:#93c5fd;font-weight:700;margin-bottom:2px;">JSON Message Contract (II.1 — รองรับ Multi-Node ด้วย node_id + E4 boot_id/seq):</div>
          <div><span style="color:#34d399;">Node→GW</span> <code>sg/v1/node/&lt;id&gt;/telemetry</code>: {{"schema":"sg.telemetry.v1","node_id":"node-01","boot_id":"06e4f1c4","seq":1831,"label":"ambient","p_snore":0.04,"p_talking_alarm":0.02,"rms_dbfs":-44.2,"muted":false}}</div>
          <div><span style="color:#fbbf24;">GW→Node</span> <code>sg/v1/node/&lt;id&gt;/ack</code>: {{"boot_id":"06e4f1c4","seq":1831,"status":"committed","dup":false,"gw_ts_ms":1796559901568}}</div>
        </div>
      </div>
      <div style="display:flex;flex-direction:column;gap:9px;">
        <div class="card blue" style="padding:0.12in 0.14in;">
          <h3 style="font-size:11.5pt;">การปรับปรุงจาก Proposal สู่ระบบจริง (Brief 4.4)</h3>
          <table style="font-size:8.6pt;margin-top:4px;">
            <thead><tr><th>ส่วนประกอบ</th><th>Proposal เดิม</th><th>ระบบจริง (เหตุผล)</th></tr></thead>
            <tbody>
              <tr><td><strong>Gateway</strong></td><td>Pi 5 + Docker</td><td><strong>ESP32-S3 #2</strong> (ประหยัด ~฿3,000, บูต &lt;3 วิ)</td></tr>
              <tr><td><strong>Env Sensor</strong></td><td>BME280+SCD41</td><td><strong>ENS160+AHT21</strong> (ครบ eCO₂/TVOC/T/RH)</td></tr>
              <tr><td><strong>SG90 PWM</strong></td><td>PCA9685 I²C</td><td><strong>GPIO 2 Timer 3</strong> (PCA9685 ดึง SDA ค้าง)</td></tr>
              <tr><td><strong>Alert</strong></td><td>Telegram Bot</td><td><strong>Discord HTTPS</strong> (CA-verified, เช็กสดในทีม)</td></tr>
            </tbody>
          </table>
        </div>
        <div class="card green" style="padding:0.12in 0.14in;flex:1;">
          <h3 style="font-size:11.5pt;color:#047857;">{ICO_WIFI}Scalability (II.2 — ทดสอบจริง 3 โหนด)</h3>
          <ul style="font-size:10pt;line-height:1.38;">
            <li>Gateway รองรับได้สูงสุด <strong>6 โหนดพร้อมกัน</strong> แยกตารางสถานะและ 64-bit dedup bitmap ตาม <code>node_id</code></li>
            <li>ทดสอบจริงพร้อมกัน <strong>3 โหนด</strong> (<code>node-01</code> จริง + <code>node-sim-01</code> + <code>node-sim-02</code> ที่ 20 Hz) → <strong>60/60 ACKed (0.0% loss)</strong></li>
          </ul>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>II. Architecture, JSON Format &amp; Multi-Node Scalability (5 pts) + Proposal Changes (4.4)</span><span>สไลด์ 4 / 12 · 1:45–2:35</span></div>
</section>

<!-- ==================== SLIDE 5: III. HARDWARE VISUAL PINOUT & REAL PHOTOS ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill orange">III. ฮาร์ดแวร์จริง กล่อง 3D และความปลอดภัย (M1, M2, M7)</span></div>
    <span class="speaker">ผู้บรรยาย: นายจิรณินท์ พิริยะวัฒน์ &amp; นายศรวัสย์ ศรีสาคร (2:35–3:25)</span>
  </div>
  <h2>ฮาร์ดแวร์จริง 2 บอร์ด · Pin Map · กล่อง 3D &amp; Safety M7</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.15fr 1.15fr 0.8fr;gap:0.13in;margin-bottom:0.13in;">
      <div class="card blue" style="padding:0.1in 0.13in;">
        <h3 style="font-size:11pt;margin-bottom:6px;">{ICO_CPU}Box 1 — Sensor Node (ESP32-S3 #1)</h3>
        <div style="display:flex;flex-wrap:wrap;gap:5px;font-size:8.6pt;">
          <span class="badge edge">INMP441 I²S: 6/4/5</span>
          <span class="badge edge">I²C Bus: SDA=2 · SCL=1</span>
          <span class="badge ok">MPU-6050 0x69</span>
          <span class="badge ok">MAX30102 0x57</span>
          <span class="badge ok">DS3231 0x68</span>
          <span class="badge fail">Mute KY-004: GPIO 15</span>
          <span class="badge edge">RGB: 11/12/13</span>
        </div>
      </div>
      <div class="card green" style="padding:0.1in 0.13in;">
        <h3 style="font-size:11pt;color:#047857;margin-bottom:6px;">{ICO_ZAP}Box 2 — Gateway (ESP32-S3 #2)</h3>
        <div style="display:flex;flex-wrap:wrap;gap:5px;font-size:8.6pt;">
          <span class="badge ok">I²C Bus: SDA=8 · SCL=9</span>
          <span class="badge ok">AHT21 0x38 (25.8°C · 69%)</span>
          <span class="badge ok">ENS160 0x53 (517 ppm eCO₂)</span>
          <span class="badge fail">SG90 Flag: GPIO 2 + 5V/9V</span>
          <span class="badge edge">Buzzer: GPIO 1</span>
          <span class="badge edge">RGB: 4/5/6</span>
        </div>
      </div>
      <div class="card orange" style="padding:0.1in 0.13in;">
        <h3 style="font-size:11pt;color:#c2410c;margin-bottom:6px;">{ICO_SHIELD}Safety M7 &amp; 3D</h3>
        <div style="display:flex;flex-wrap:wrap;gap:5px;font-size:8.6pt;">
          <span class="badge ok">3.3V / 5V DC Only</span>
          <span class="badge ok">No 220V AC</span>
          <span class="badge fail">SG90 0–70° · 600ms Cut</span>
          <span class="badge edge">2 กล่อง 3D + ช่องลม</span>
        </div>
      </div>
    </div>
    <div class="grid-4">
      <div class="photo-tile"><img src="assets/mod_esp32s3.png" style="height:2.35in;object-fit:contain;background:#f8fafc;padding:8px;"/><div class="cap"><strong>Dual ESP32-S3-DevKitC-1</strong><br/>16 MB Flash · 8 MB PSRAM × 2</div></div>
      <div class="photo-tile"><img src="assets/hw_node_breadboard.jpg" style="height:2.35in;"/><div class="cap"><strong>Board 1: Sensor Node จริง</strong><br/>INMP441 + I²C Sensors + Mute</div></div>
      <div class="photo-tile"><img src="assets/hw_gateway_board.jpg" style="height:2.35in;"/><div class="cap"><strong>Board 2: Gateway จริง</strong><br/>Expansion + ENS160/AHT21 + SG90 + 9V</div></div>
      <div class="photo-tile"><img src="assets/hw_enclosure_bench.jpg" style="height:2.35in;"/><div class="cap"><strong>กล่อง 3D สีดำ &amp; โต๊ะทดสอบ</strong><br/>พร้อมมัลติมิเตอร์วัดไฟ 5V/3.3V</div></div>
    </div>
  </div>
  <div class="footer"><span>III. Implementation (Build Quality + Functionality) · M1 (6+ Sensors), M2 (SG90), M7 Verified</span><span>สไลด์ 5 / 12 · 2:35–3:25</span></div>
</section>

<!-- ==================== SLIDE 6: II'. EMBEDDED DEPTH VISUAL FLOW DIAGRAMS ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill indigo">II′. ความลึกด้านวิศวกรรมระบบฝังตัว (10 / 10 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (3:25–4:20)</span>
  </div>
  <h2>Embedded Engineering Depth ครบ 5+1 รายการ (E1, E2, E4, E5, E7 + E8)</h2>
  <div class="content">
    <div class="card" style="padding:8px;display:flex;align-items:center;justify-content:center;">
      <img src="assets/charts/diagram_embedded_depth.png" style="width:100%;height:5.15in;object-fit:contain;display:block;"/>
    </div>
  </div>
  <div class="footer"><span>II′. Embedded Engineering Depth — 5×2 = 10/10 pts (All Implemented &amp; Live-Demonstrable)</span><span>สไลด์ 6 / 12 · 3:25–4:20</span></div>
</section>

<!-- ==================== SLIDE 7: E7 AI ARCHITECTURE + BUSINESS LOGIC + MATPLOTLIB ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">II′. E7 On-MCU Audio AI Architecture &amp; M4 Closed-Loop Business Logic</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (4:20–5:05)</span>
  </div>
  <h2>โมเดล Audio AI บน ESP32-S3 · Policy State Machine &amp; ผลทดสอบจริง (Matplotlib)</h2>
  <div class="content">
    <div class="card" style="padding:6px 10px;margin-bottom:0.11in;">
      <img src="assets/charts/diagram_ai_model_arch.png" style="width:100%;height:2.42in;object-fit:contain;display:block;"/>
    </div>
    <div style="display:grid;grid-template-columns:1.05fr 1.25fr;gap:0.15in;align-items:stretch;">
      <div class="card orange" style="padding:6px 8px;display:flex;align-items:center;justify-content:center;">
        <img src="assets/charts/diagram_business_logic.png" style="width:100%;height:2.28in;object-fit:contain;display:block;"/>
      </div>
      <div class="card blue" style="padding:6px 8px;display:flex;align-items:center;justify-content:center;">
        <img src="assets/charts/mpl_ai_performance.png" style="width:100%;height:2.28in;object-fit:contain;display:block;"/>
      </div>
    </div>
  </div>
  <div class="footer"><span>E7 On-Device AI (ml/train_and_benchmark.py → firmware/include/model_weights.h) · Matplotlib 300 DPI</span><span>สไลด์ 7 / 12 · 4:20–5:05</span></div>
</section>

<!-- ==================== SLIDE 8: III. UX & LIVE DASHBOARDS (M5, M6) ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill green">III. User Experience · แดชบอร์ดและระบบแจ้งเตือน (M5, M6)</span></div>
    <span class="speaker">ผู้บรรยาย: นายศรวัสย์ ศรีสาคร (5:05–5:35)</span>
  </div>
  <h2>ภาพหน้าจอจริง: Embedded ESP32 Dashboard (:80) &amp; Hardware Healthcheck</h2>
  <div class="content">
    <div class="grid-2" style="margin-bottom:0.12in;">
      <div class="photo-tile">
        <img src="assets/dash_embedded_live.jpg" style="height:3.55in;object-fit:cover;"/>
        <div class="cap"><strong>Embedded Overview SPA (<code>http://&lt;GW_IP&gt;/</code>)</strong><br/>แสดง Data Pipeline สด, ผล Audio AI (Talking/alarm), กราฟ dBFS, ปุ่มยก/ลดธง SG90 และทำงานออฟไลน์ผ่าน SoftAP <code>192.168.4.1</code></div>
      </div>
      <div class="photo-tile">
        <img src="assets/dash_healthcheck.jpg" style="height:3.55in;object-fit:cover;object-position:top;"/>
        <div class="cap"><strong>Hardware Healthcheck (Box 1 + Box 2)</strong><br/>ตรวจสอบทุกเซ็นเซอร์, ที่อยู่ I²C/GPIO จริง, สถานะคิว E4 Store-and-Forward และสถานะ Cloud TLS (ThingSpeak + Discord)</div>
      </div>
    </div>
    <div style="display:flex;gap:12px;justify-content:center;font-size:10pt;">
      <span class="pill">Embedded SPA + /3d บน ESP32 (:80)</span>
      <span class="pill indigo">Next.js 16 + Three.js 3D (:3000)</span>
      <span class="pill green">ThingSpeak Cloud MQTT TLS (:8883)</span>
      <span class="pill orange">Discord Bot Alert HTTPS (:443)</span>
    </div>
  </div>
  <div class="footer"><span>III. User Experience (3 pts) + M5 Cloud/Dashboard + M6 Notifications</span><span>สไลด์ 8 / 12 · 5:05–5:35</span></div>
</section>

<!-- ==================== SLIDE 9: V. LIVE DEMO VISUAL 5-STEP FLOW ==================== -->
<section class="slide dark">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">V. LIVE DEMO FLOW (2 นาที 20 วินาที)</span></div>
    <span class="speaker">ผู้สาธิต: จิรณินท์ + ศรวัสย์ + ภัทรดนัย (5:35–7:55)</span>
  </div>
  <h2>Live Demo Flow 5 ขั้นตอน End-to-End</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:0.13in;margin-bottom:0.2in;">
      <div class="card" style="text-align:center;border-top:4px solid #38bdf8;padding:0.16in 0.12in;">
        <div style="font-size:22pt;font-weight:800;color:#38bdf8;">01</div>
        <div style="font-size:11.5pt;font-weight:700;margin:6px 0;">Live Sensors</div>
        <div style="font-size:9.3pt;color:#cbd5e1;line-height:1.4;"><code>AHT21 + ENS160</code><br/><code>node-01</code> 1 Hz AI</div>
        <div style="margin-top:10px;"><span class="pill">M1 · M3</span></div>
      </div>
      <div class="card" style="text-align:center;border-top:4px solid #f87171;padding:0.16in 0.12in;">
        <div style="font-size:22pt;font-weight:800;color:#f87171;">02</div>
        <div style="font-size:11.5pt;font-weight:700;margin:6px 0;">Mute ISR</div>
        <div style="font-size:9.3pt;color:#cbd5e1;line-height:1.4;">กด <code>KY-004</code><br/>LED แดง &lt;1ms · <code>MUTED</code></div>
        <div style="margin-top:10px;"><span class="pill">E2 · M7</span></div>
      </div>
      <div class="card" style="text-align:center;border-top:4px solid #fb923c;padding:0.16in 0.12in;">
        <div style="font-size:22pt;font-weight:800;color:#fb923c;">03</div>
        <div style="font-size:11.5pt;font-weight:700;margin:6px 0;">SG90 Flag</div>
        <div style="font-size:9.3pt;color:#cbd5e1;line-height:1.4;"><code>GPIO 2</code> 0°→70°<br/>Buzzer + ตัด PWM</div>
        <div style="margin-top:10px;"><span class="pill">M2 · M4</span></div>
      </div>
      <div class="card" style="text-align:center;border-top:4px solid #a78bfa;padding:0.16in 0.12in;">
        <div style="font-size:22pt;font-weight:800;color:#a78bfa;">04</div>
        <div style="font-size:11.5pt;font-weight:700;margin:6px 0;">Cloud &amp; Alert</div>
        <div style="font-size:9.3pt;color:#cbd5e1;line-height:1.4;">Discord HTTPS<br/>ThingSpeak TLS</div>
        <div style="margin-top:10px;"><span class="pill">M5 · M6 · E5</span></div>
      </div>
      <div class="card" style="text-align:center;border-top:4px solid #34d399;padding:0.16in 0.12in;">
        <div style="font-size:22pt;font-weight:800;color:#34d399;">05</div>
        <div style="font-size:11.5pt;font-weight:700;margin:6px 0;">3-Node Stress</div>
        <div style="font-size:9.3pt;color:#cbd5e1;line-height:1.4;"><code>run_benchmark.py</code><br/>0% Loss · Dedup</div>
        <div style="margin-top:10px;"><span class="pill">II · E4</span></div>
      </div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:0.14in;">
      <div class="card" style="padding:10px 14px;text-align:center;"><div style="font-size:9pt;color:#94a3b8;">ESP32 Embedded UI</div><div style="font-size:11.5pt;font-weight:700;margin-top:2px;"><code>http://&lt;GW_IP&gt;/</code> &amp; <code>/3d</code></div></div>
      <div class="card" style="padding:10px 14px;text-align:center;"><div style="font-size:9pt;color:#94a3b8;">Next.js 3D Room UI</div><div style="font-size:11.5pt;font-weight:700;margin-top:2px;"><code>localhost:3000</code> &amp; <code>/devices</code></div></div>
      <div class="card" style="padding:10px 14px;text-align:center;border-color:#059669;"><div style="font-size:9pt;color:#34d399;">Zero-Internet Fallback</div><div style="font-size:11.5pt;font-weight:700;margin-top:2px;">SoftAP → <code>192.168.4.1</code> (100% Offline)</div></div>
    </div>
  </div>
  <div class="footer"><span>V. Live Demonstration (2 pts) + Proves M1–M7 &amp; E1–E8 Live</span><span>สไลด์ 9 / 12 · 5:35–7:55</span></div>
</section>

<!-- ==================== SLIDE 10: IV.1 TEST MATRIX & VISUAL AUTO-RECOVERY FLOW ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill orange">IV.1 Test Matrix (3 คะแนน) + III.2–3 Auto-Recovery (6 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (7:55–8:40)</span>
  </div>
  <h2>Test Matrix ครบ 3 ภาวะ (Normal / Edge / Failure) &amp; Flow กู้คืนอัตโนมัติ</h2>
  <div class="content">
    <table style="font-size:9.6pt;margin-bottom:0.16in;">
      <thead>
        <tr>
          <th style="width:7%;">ID</th>
          <th style="width:14%;">Category</th>
          <th style="width:36%;">Test Trigger</th>
          <th style="width:33%;">Measured Outcome</th>
          <th style="width:10%;text-align:center;">Result</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>T1</strong></td><td><span class="badge ok">NORMAL</span></td><td><code>node-01</code> 1 Hz + <code>AHT21/ENS160</code></td><td>Live <code>:80</code>/<code>:3000</code> + ThingSpeak TLS + Discord</td><td style="text-align:center;"><span class="badge ok">PASS ✓</span></td></tr>
        <tr><td><strong>T2</strong></td><td><span class="badge ok">NORMAL</span></td><td><code>POST /api/flag</code> &amp; Policy <code>20/30s</code></td><td>SG90 <code>0°↔70°</code> + 600ms cut + Buzzer</td><td style="text-align:center;"><span class="badge ok">PASS ✓</span></td></tr>
        <tr><td><strong>T3</strong></td><td><span class="badge edge">EDGE</span></td><td>3 Nodes @ 20 Hz (<code>run_benchmark.py</code>)</td><td><strong>60/60 ACKs (0.0% loss)</strong> · p50 68.2 ms</td><td style="text-align:center;"><span class="badge ok">PASS ✓</span></td></tr>
        <tr><td><strong>T4</strong></td><td><span class="badge edge">EDGE</span></td><td>Unauthorized <code>node-sim-03</code> + <code>raw_audio</code></td><td>Allowlist &amp; Privacy Filter Rejected 100%</td><td style="text-align:center;"><span class="badge ok">PASS ✓</span></td></tr>
        <tr><td><strong>T5</strong></td><td><span class="badge fail">FAILURE</span></td><td>10× Dup + <code>seq 32→31</code> + 20× Backlog</td><td><strong>10/10</strong> dedup · OOO ok · <strong>20/20</strong> in 1.98s</td><td style="text-align:center;"><span class="badge ok">PASS ✓</span></td></tr>
        <tr><td><strong>T6</strong></td><td><span class="badge fail">FAILURE</span></td><td>Forced I²C <code>SDA=LOW</code> Stuck at Boot</td><td>9-Clock Recovery → Wi-Fi &amp; SG90 Boot OK</td><td style="text-align:center;"><span class="badge ok">PASS ✓</span></td></tr>
        <tr><td><strong>T7</strong></td><td><span class="badge fail">FAILURE</span></td><td>Press <code>KY-004 (GPIO 15)</code> Mid-Stream</td><td>ISR <code>&lt;1 ms</code> → I²S Cut · LED Red · <code>MUTED</code></td><td style="text-align:center;"><span class="badge ok">PASS ✓</span></td></tr>
      </tbody>
    </table>
    <!-- Visual Auto-Recovery Flow Diagram -->
    <div class="card green" style="padding:10px 14px;">
      <div style="font-size:10pt;font-weight:800;color:#065f46;margin-bottom:8px;">Auto-Recovery Flow เมื่อ Wi-Fi / อินเทอร์เน็ต หรือไฟดับ (III.3 Robustness)</div>
      <div style="display:grid;grid-template-columns:1fr auto 1fr auto 1fr auto 1fr;gap:8px;align-items:center;text-align:center;">
        <div style="background:#fef2f2;border:1.5px solid #fca5a5;border-radius:8px;padding:7px;"><strong style="color:#b91c1c;font-size:9.5pt;">1. Net / Power Cut</strong><div style="font-size:8.4pt;color:#475569;">Hotspot หลุด / รีบูต</div></div>
        <div style="font-size:16pt;font-weight:800;color:#64748b;">→</div>
        <div style="background:#fff7ed;border:1.5px solid #fdba74;border-radius:8px;padding:7px;"><strong style="color:#c2410c;font-size:9.5pt;">2. Local Buffer &amp; Flag</strong><div style="font-size:8.4pt;color:#475569;">PSRAM 600 + SG90 ออฟไลน์</div></div>
        <div style="font-size:16pt;font-weight:800;color:#64748b;">→</div>
        <div style="background:#eff6ff;border:1.5px solid #93c5fd;border-radius:8px;padding:7px;"><strong style="color:#1d4ed8;font-size:9.5pt;">3. Auto-Reconnect</strong><div style="font-size:8.4pt;color:#475569;">STA + SoftAP ต่อเองอัตโนมัติ</div></div>
        <div style="font-size:16pt;font-weight:800;color:#64748b;">→</div>
        <div style="background:#ecfdf5;border:1.5px solid #6ee7b7;border-radius:8px;padding:7px;"><strong style="color:#047857;font-size:9.5pt;">4. Zero-Loss Replay</strong><div style="font-size:8.4pt;color:#475569;">20/20 Backlog · 0% Loss ✓</div></div>
      </div>
    </div>
  </div>
  <div class="footer"><span>IV.1 Test Plan (Normal + Edge + Failure = 3 pts) + III.2–3 Field Testing &amp; Auto-Recovery</span><span>สไลด์ 10 / 12 · 7:55–8:40</span></div>
</section>

<!-- ==================== SLIDE 11: IV.2-3 QUANTITATIVE METRICS & COST CHARTS (MATPLOTLIB) ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">IV.2–3 ผลการวัดเชิงปริมาณจริง &amp; การวิเคราะห์เปรียบเทียบ (7 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (8:40–9:30)</span>
  </div>
  <h2>กราฟ Matplotlib จากผลทดสอบจริง (Repeated + Variation) และความคุ้มค่าเทียบคู่แข่ง</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:0.16in;margin-bottom:0.12in;">
      <div class="card blue" style="padding:0.08in 0.1in;display:flex;align-items:center;justify-content:center;">
        <img src="assets/charts/mpl_latency_distribution.png" style="width:100%;height:3.18in;object-fit:contain;display:block;"/>
      </div>
      <div class="card green" style="padding:0.08in 0.1in;display:flex;align-items:center;justify-content:center;">
        <img src="assets/charts/mpl_reliability_and_resources.png" style="width:100%;height:3.18in;object-fit:contain;display:block;"/>
      </div>
    </div>
    <div class="card orange" style="padding:0.06in 0.12in;">
      <img src="assets/charts/mpl_cost_comparison.png" style="width:100%;height:1.78in;object-fit:contain;display:block;"/>
    </div>
  </div>
  <div class="footer"><span>IV.2 Quantitative Metrics (4 pts) + IV.3 Comparison (3 pts) · Matplotlib 300 DPI จาก benchmark_results.json</span><span>สไลด์ 11 / 12 · 8:40–9:30</span></div>
</section>

<!-- ==================== SLIDE 12: VISUAL FIX FLOW, M1-M8 WALL, TEAMWORK & Q&A ==================== -->
<section class="slide dark">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">บทเรียนทางวิศวกรรม · ทีมงาน G31 &amp; สรุปความครบถ้วน</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (9:30–10:00)</span>
  </div>
  <h2>Hardware Fixes · เช็กลิสต์ M1–M8 &amp; ทีมงาน G31</h2>
  <div class="content">
    <div class="grid-2" style="margin-bottom:0.14in;">
      <div class="card" style="padding:0.11in 0.14in;display:flex;flex-direction:column;gap:7px;">
        <h3 style="margin-bottom:2px;">{ICO_WRENCH}Hardware Bugs → Engineering Fixes</h3>
        <div style="display:flex;align-items:center;gap:8px;font-size:9.5pt;background:rgba(15,23,42,0.65);padding:6px 10px;border-radius:7px;">
          <span style="color:#f87171;font-weight:700;">✗ I²C Error 263</span><span>→</span><span style="color:#34d399;font-weight:700;">✓ <code>endTransmission(true)</code> (0 errors)</span>
        </div>
        <div style="display:flex;align-items:center;gap:8px;font-size:9.5pt;background:rgba(15,23,42,0.65);padding:6px 10px;border-radius:7px;">
          <span style="color:#f87171;font-weight:700;">✗ PCA9685 SDA=0V</span><span>→</span><span style="color:#34d399;font-weight:700;">✓ 9-Clock Guard + SG90 <code>GPIO 2</code> Timer 3</span>
        </div>
        <div style="display:flex;align-items:center;gap:8px;font-size:9.5pt;background:rgba(15,23,42,0.65);padding:6px 10px;border-radius:7px;">
          <span style="color:#f87171;font-weight:700;">✗ HTTP Drops</span><span>→</span><span style="color:#34d399;font-weight:700;">✓ <code>/api/dashboard</code> Coalescing (1s cache)</span>
        </div>
      </div>
      <div class="card" style="padding:0.11in 0.14in;">
        <h3>{ICO_SHIELD}Verification Wall (M1–M8 + Depth 10/10)</h3>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 8px 0;">
          <span class="pill">M1: 6+ Sensors</span><span class="pill">M2: SG90 GPIO2</span><span class="pill">M3: SoftAP MQTT</span><span class="pill">M4: AI Closed-Loop</span>
          <span class="pill">M5: ThingSpeak+Web</span><span class="pill">M6: Discord TLS</span><span class="pill">M7: Safety+Privacy</span><span class="pill">M8: Public Git</span><span class="pill">E1,2,4,5,7+8 (10/10)</span>
        </div>
        <div style="font-size:9.8pt;color:#cbd5e1;margin-bottom:5px;"><code>https://github.com/fifaak/embed_finalproj</code> · 0 Secrets</div>
        <div style="display:flex;align-items:center;gap:10px;">
          {LOGO_SM}
          <span style="font-size:13.5pt;font-weight:700;color:#60a5fa;">ขอบคุณครับ — ทีม G31 พร้อมตอบ Q&amp;A ครับ!</span>
        </div>
      </div>
    </div>
    <div class="grid-4" style="gap:0.12in;">
      <div class="photo-tile" style="border-color:#334155;"><img src="assets/team_pm_planning.jpg" style="height:2.05in;"/><div class="cap" style="background:#0f172a;color:#e2e8f0;font-size:8.6pt;"><strong>วางแผน &amp; ทดสอบระบบ</strong></div></div>
      <div class="photo-tile" style="border-color:#334155;"><img src="assets/team_hardware_wiring.jpg" style="height:2.05in;"/><div class="cap" style="background:#0f172a;color:#e2e8f0;font-size:8.6pt;"><strong>ต่อวงจร Sensor Node</strong></div></div>
      <div class="photo-tile" style="border-color:#334155;"><img src="assets/team_firmware_session.jpg" style="height:2.05in;"/><div class="cap" style="background:#0f172a;color:#e2e8f0;font-size:8.6pt;"><strong>พัฒนาเฟิร์มแวร์ &amp; โมเดล AI</strong></div></div>
      <div class="photo-tile" style="border-color:#334155;"><img src="assets/team_bench_integration.jpg" style="height:2.05in;"/><div class="cap" style="background:#0f172a;color:#e2e8f0;font-size:8.6pt;"><strong>ทดสอบบูรณาการบอร์ดคู่ &amp; 3D</strong></div></div>
    </div>
  </div>
  <div class="footer"><span>กลุ่ม G31 (putterlovemom2) · ภาควิชาวิศวกรรมคอมพิวเตอร์ จุฬาลงกรณ์มหาวิทยาลัย</span><span>สไลด์ 12 / 12 · 9:30–10:00</span></div>
</section>

</body>
</html>
"""


def main():
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(SLIDES_HTML)
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={PDF_PATH}",
            f"file://{HTML_PATH}",
        ],
        check=True,
    )
    print(f"Generated Slides PDF: {PDF_PATH} ({os.path.getsize(PDF_PATH)} bytes)")


if __name__ == "__main__":
    main()
