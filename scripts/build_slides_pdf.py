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

<!-- ==================== SLIDE 2: I. PROBLEM, EVIDENCE & PRIVACY SCOPE ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">I. นิยามปัญหา หลักฐาน และขอบเขต (5 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (0:25–1:10)</span>
  </div>
  <h2>ปัญหาการนอนของนิสิตหอพัก &amp; ช่องว่างของอุปกรณ์เชิงพาณิชย์</h2>
  <div class="content">
    <div class="grid-2" style="margin-bottom:0.15in;">
      <div class="card orange">
        <h3 style="color:#c2410c;">{ICO_ALERT}ปัญหาและหลักฐานจริงในหอพักนิสิต</h3>
        <ul>
          <li><strong>CO₂ สะสมสูง (&gt;1,200 ppm) ในห้องแอร์ปิดทึบ:</strong> ทำให้ง่วงซึม พักผ่อนไม่เต็มอิ่ม ตื่นมาปวดหัวโดยไม่รู้สาเหตุ</li>
          <li><strong>เสียงรบกวนยามวิกาล &amp; นาฬิกาปลุกค้าง:</strong> เสียงกรน/เสียงคุยโถงทางเดิน/นาฬิกาปลุกไม่มีคนปิด ไม่มีไทม์ไลน์เชื่อมโยงกับสภาพห้อง</li>
          <li><strong>Target Users:</strong> นิสิตหอพัก เริ่มติดตั้งจริง 1 ห้องและรองรับขยายหลายโหนด/หลายห้องได้ทันที (Multi-Node)</li>
        </ul>
      </div>
      <div class="card green">
        <h3 style="color:#047857;">{ICO_SHIELD}ขอบเขตและความเป็นส่วนตัว (Privacy by Design)</h3>
        <ul>
          <li><strong>Non-Medical Scope:</strong> วัดคุณภาพอากาศ + จำแนกเสียง 3 คลาส (<code>ambient</code>, <code>snore</code>, <code>talking_alarm</code>) ไม่วินิจฉัยโรค</li>
          <li><strong>เสียงดิบไม่เคยออกจาก RAM (M7):</strong> รัน AI บน ESP32-S3 เสร็จแล้วล้าง buffer ด้วย <code>memset()</code> ทันที และ Gateway ปฏิเสธแพ็กเก็ต <code>raw_audio</code></li>
          <li><strong>ปุ่มปิดไมค์กายภาพ (E2):</strong> กด <code>KY-004</code> (<code>GPIO 15</code> ISR) ตัดไมค์ I²S ทันทีใน &lt;1 ms</li>
        </ul>
      </div>
    </div>
    <table>
      <thead>
        <tr>
          <th style="width:22%;">ผลิตภัณฑ์เทียบเคียง</th>
          <th style="width:26%;">เซ็นเซอร์หลัก</th>
          <th style="width:14%;text-align:center;">On-Device AI</th>
          <th style="width:14%;text-align:center;">Actuator ออฟไลน์</th>
          <th style="width:13%;text-align:center;">ความเป็นส่วนตัว</th>
          <th style="width:11%;text-align:center;">ราคา</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>Withings Sleep / Amazon Halo Rise</td><td>แรงดัน / mmWave (ไม่วัด CO₂)</td><td style="text-align:center;">พึ่ง Cloud</td><td style="text-align:center;">ไม่มี / ต้องต่อเน็ต</td><td style="text-align:center;">ระบบปิด / Cloud</td><td style="text-align:center;"><strong>~฿5,000–5,500</strong></td></tr>
        <tr><td>Qingping Air / Eve Room</td><td>CO₂ / VOC, Temp, RH</td><td style="text-align:center;">ไม่มี</td><td style="text-align:center;">ไม่มี (จออย่างเดียว)</td><td style="text-align:center;">—</td><td style="text-align:center;">~฿2,600–3,800</td></tr>
        <tr style="background:#ecfdf5;"><td><strong style="color:#065f46;">SleepGuardian G31 (ของเรา)</strong></td><td><strong>6+ ชนิด (ไมค์ AI, IMU, PPG, eCO₂/TVOC, T/RH)</strong></td><td style="text-align:center;"><strong style="color:#047857;">MLP บน MCU</strong></td><td style="text-align:center;"><strong style="color:#047857;">ธง SG90 + Buzzer</strong></td><td style="text-align:center;"><strong style="color:#047857;">ล้าง RAM + Mute</strong></td><td style="text-align:center;"><strong style="color:#047857;">~฿2,400</strong></td></tr>
      </tbody>
    </table>
  </div>
  <div class="footer"><span>I. Problem Definition (Relevance 3 + Evidence 2)</span><span>สไลด์ 2 / 12 · 0:25–1:10</span></div>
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

<!-- ==================== SLIDE 5: III. HARDWARE, ENCLOSURES & SAFETY ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill orange">III. ฮาร์ดแวร์จริง กล่อง 3D และความปลอดภัย (M1, M2, M7)</span></div>
    <span class="speaker">ผู้บรรยาย: นายจิรณินท์ พิริยะวัฒน์ &amp; นายศรวัสย์ ศรีสาคร (2:35–3:25)</span>
  </div>
  <h2>การประกอบจริง: 6+ เซ็นเซอร์บน 2 บอร์ด · SG90 แยกไฟ 5V · กล่อง 3D ใช้งานจริง</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.1fr 1.1fr 0.95fr;gap:0.14in;margin-bottom:0.14in;">
      <div class="card blue" style="padding:0.11in 0.14in;">
        <h3 style="font-size:11.5pt;">{ICO_CPU}Board 1 — Sensor Node (M1)</h3>
        <ul style="font-size:9.8pt;line-height:1.38;">
          <li><strong>INMP441 (I²S):</strong> <code>SCK=6, WS=4, SD=5</code> รับเสียง 16 kHz</li>
          <li><strong>I²C (<code>SDA=2, SCL=1</code>):</strong> <code>MPU-6050 (0x69)</code>, <code>MAX30102 (0x57)</code>, <code>DS3231 (0x68)</code>, <code>AT24C32 (0x56)</code></li>
          <li><strong>Mute ISR &amp; RGB:</strong> <code>KY-004 (GPIO 15)</code> · <code>KY-016 (11/12/13)</code></li>
        </ul>
      </div>
      <div class="card green" style="padding:0.11in 0.14in;">
        <h3 style="font-size:11.5pt;color:#047857;">{ICO_ZAP}Board 2 — Standalone Gateway (M1, M2)</h3>
        <ul style="font-size:9.8pt;line-height:1.38;">
          <li><strong>I²C (<code>SDA=8, SCL=9</code>):</strong> <code>AHT21 (0x38: 25.8°C, 68.6%)</code> + <code>ENS160 (0x53: 517 ppm eCO₂, 81 ppb TVOC)</code></li>
          <li><strong>SG90 Flag (M2):</strong> ขับตรง <code>GPIO 2</code> (LEDC Timer 3, 50 Hz) + <strong>รางไฟ 5V แยกจากแจ็ค 9V DC</strong></li>
          <li><strong>แจ้งเตือนหน้ากล่อง:</strong> Buzzer <code>GPIO 1</code> + RGB <code>4/5/6</code></li>
        </ul>
      </div>
      <div class="card orange" style="padding:0.11in 0.14in;">
        <h3 style="font-size:11.5pt;color:#c2410c;">{ICO_BOX}กล่อง 3D &amp; ความปลอดภัย (M7)</h3>
        <ul style="font-size:9.8pt;line-height:1.38;">
          <li><strong>2 กล่องพิมพ์ 3 มิติ:</strong> ช่องลม <code>ENS160</code> แยกความร้อน, ช่องธง <code>SG90 (0°–70°)</code>, เปิดแก้สายง่าย</li>
          <li><strong>Safety M7 ผ่าน 100%:</strong> ไฟ DC 3.3V/5V ล้วน ไร้ไฟบ้าน 220V · SG90 <strong>จำกัดมุม 0–70° + ตัด PWM หลัง 600 ms</strong></li>
        </ul>
      </div>
    </div>
    <div class="grid-4">
      <div class="photo-tile"><img src="assets/mod_esp32s3.png" style="height:1.85in;object-fit:contain;background:#f8fafc;padding:6px;"/><div class="cap"><strong>ESP32-S3 DevKitC-1 N16R8</strong><br/>16 MB Flash / 8 MB PSRAM × 2 บอร์ด</div></div>
      <div class="photo-tile"><img src="assets/hw_node_breadboard.jpg" style="height:1.85in;"/><div class="cap"><strong>Board 1: Sensor Node จริง</strong><br/>INMP441 + I²C Sensors + ปุ่ม Mute</div></div>
      <div class="photo-tile"><img src="assets/hw_gateway_board.jpg" style="height:1.85in;"/><div class="cap"><strong>Board 2: Gateway จริง</strong><br/>Expansion + ENS160/AHT21 + SG90 + 9V</div></div>
      <div class="photo-tile"><img src="assets/hw_enclosure_bench.jpg" style="height:1.85in;"/><div class="cap"><strong>กล่อง 3D สีดำ &amp; โต๊ะทดสอบ</strong><br/>ประกอบตรวจไฟมัลติมิเตอร์พร้อมสาธิต</div></div>
    </div>
  </div>
  <div class="footer"><span>III. Implementation (Build Quality + Functionality) · M1, M2, M7 Verified</span><span>สไลด์ 5 / 12 · 2:35–3:25</span></div>
</section>

<!-- ==================== SLIDE 6: II'. EMBEDDED ENGINEERING DEPTH (10/10) ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill indigo">II′. ความลึกด้านวิศวกรรมระบบฝังตัว (10 / 10 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (3:25–4:20)</span>
  </div>
  <h2>Embedded Engineering Depth ครบ 5+1 รายการ — อธิบายกลไกจริงในเฟิร์มแวร์</h2>
  <div class="content">
    <div class="grid-3">
      <div class="card blue">
        <h3>{ICO_CPU}E1 · FreeRTOS (5+2 Tasks)</h3>
        <p style="font-size:10.5pt;margin:0;line-height:1.45;">
          <strong>Node (5 tasks แยก 2 Core):</strong> แยก <code>audio</code> (Core 1, P5) กัน Wi-Fi แทรก I²S DMA; Core 0 รัน <code>control</code> (P6), <code>motion</code> (P4), <code>packer</code> (P3), <code>net</code> (P2) สื่อสารผ่าน Queues (<code>qAudio/qMotion</code>) &amp; Mutexes (<code>mI2c/mRing</code>)
        </p>
      </div>
      <div class="card green">
        <h3>{ICO_ZAP}E2 · Interrupt-Driven I/O</h3>
        <p style="font-size:10.5pt;margin:0;line-height:1.45;">
          ปุ่มปิดไมค์ <code>KY-004</code> (<code>GPIO 15</code>) ผูกฮาร์ดแวร์ ISR <code>IRAM_ATTR muteIsr</code> แบบ <code>FALLING</code> (debounce 200 ms) <strong>ไม่มี blocking I/O ใน ISR</strong> เรียกเฉพาะ <code>vTaskNotifyGiveFromISR()</code> ปลุก <code>control_task</code> ใน &lt;1 ms
        </p>
      </div>
      <div class="card orange">
        <h3>{ICO_WIFI}E4 · Reliable Comms</h3>
        <p style="font-size:10.5pt;margin:0;line-height:1.45;">
          PSRAM Ring <strong>600 ช่อง (10 นาที)</strong> + <strong>Commit-before-ACK</strong> (<code>p50 3.45 ms</code>) + <strong>64-bit sliding bitmap</strong> ตัดแพ็กเก็ตซ้ำ &amp; กู้ลำดับสลับ + เก็บเหตุการณ์ใน LittleFS <code>/events.json</code> + Cloud Outbox 48 ช่อง
        </p>
      </div>
      <div class="card indigo">
        <h3>{ICO_LOCK}E5 · Security &amp; TLS</h3>
        <p style="font-size:10.5pt;margin:0;line-height:1.45;">
          <strong>TLS 1.2+ Root CA Pinning</strong> ใน <code>tls_roots.h</code> (<code>DigiCert G2</code> สำหรับ ThingSpeak :8883 · <code>GlobalSign</code> สำหรับ Discord :443 — ไม่ใช้ <code>setInsecure()</code>) + allowlist โหนด + ปฏิเสธ <code>raw_audio</code> + 0 secrets บน Git
        </p>
      </div>
      <div class="card blue">
        <h3>{ICO_MIC}E7 · On-Device AI (MCU)</h3>
        <p style="font-size:10.5pt;margin:0;line-height:1.45;">
          โมเดล <code>sg-mlp24-esc50-v1</code> (<strong>579 float32 ≈ 2.3 KB</strong>) รันตรงบน <strong>ESP32-S3 Core 1</strong> ไม่พึ่ง Pi/Cloud ล้างเสียงดิบใน RAM ด้วย <code>memset()</code> ทันที และเชื่อม Closed-Loop Policy ยกธง SG90
        </p>
      </div>
      <div class="card green">
        <h3>{ICO_WRENCH}E8 · Custom I²C Drivers (แถม)</h3>
        <p style="font-size:10.5pt;margin:0;line-height:1.45;">
          เขียน register-level I²C driver เองสำหรับ <code>MPU-6050</code>, <code>MAX30102</code>, <code>DS3231</code>, <code>AHT21</code>, <code>ENS160</code> พร้อม <strong>pre-boot GPIO idle check + 9-clock bus recovery</strong> กันบอร์ดค้างเมื่อบัส Stuck-LOW
        </p>
      </div>
    </div>
  </div>
  <div class="footer"><span>II′. Embedded Engineering Depth — 5×2 = 10/10 pts (E1, E2, E4, E5, E7 + E8 Backup)</span><span>สไลด์ 6 / 12 · 3:25–4:20</span></div>
</section>

<!-- ==================== SLIDE 7: E7 ON-MCU AUDIO AI + ARCHITECTURE + CONFUSION MATRIX ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">II′. E7 On-MCU Audio AI Architecture &amp; M4 Closed-Loop Policy</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (4:20–5:05)</span>
  </div>
  <h2>สถาปัตยกรรมโมเดล Audio AI บน ESP32-S3 (<code>sg-mlp24-esc50-v1</code>) &amp; ผลทดสอบจริง</h2>
  <div class="content">
    <div class="card" style="padding:7px 10px;margin-bottom:0.12in;">
      <img src="assets/charts/diagram_ai_model_arch.png" style="width:100%;height:2.42in;object-fit:contain;display:block;"/>
    </div>
    <div style="display:grid;grid-template-columns:1.35fr 0.95fr;gap:0.16in;align-items:stretch;">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.12in;">
        <div class="card blue" style="padding:0.1in 0.13in;">
          <h3 style="font-size:10.8pt;">{ICO_MIC}Dataset &amp; Zero Data Leakage</h3>
          <ul style="font-size:9.3pt;line-height:1.38;">
            <li><strong>Train (666 เฟรม):</strong> 50% เสียงจริง ESC-50 (Folds 1–3) + 50% เสียงสังเคราะห์ (1 วิ @ 16 kHz)</li>
            <li><strong>Val (Fold 4 จริง 100%, 116 เฟรม):</strong> Macro-F1 = <strong>0.776</strong></li>
            <li><strong>Test (Fold 5 จริง 100%, 114 เฟรม):</strong> <strong>71.9% Acc / 0.719 F1</strong> (เทียบเดาสุ่ม 33.3%)</li>
          </ul>
        </div>
        <div class="card orange" style="padding:0.1in 0.13in;">
          <h3 style="font-size:10.8pt;color:#c2410c;">{ICO_BELL}Closed-Loop Policy (M4)</h3>
          <ul style="font-size:9.3pt;line-height:1.38;">
            <li><strong><code>ambient</code>:</strong> ไฟเขียว · ธง SG90 พักที่ <code>0°</code></li>
            <li><strong><code>snore</code> (≥0.70):</strong> บันทึก marker ไทม์ไลน์ (cooldown 300 วิ · <strong>ไม่ยกธง</strong>)</li>
            <li><strong><code>talking_alarm</code> (≥20/30 วิ, conf ≥0.80):</strong> Temporal Voting ลด False Alarm ≈ 0% → <strong>ยกธง 70° + Buzzer + Discord</strong></li>
          </ul>
        </div>
      </div>
      <div class="photo-tile" style="padding:6px 8px;flex-direction:row;align-items:center;gap:10px;">
        <img src="assets/charts/confusion_matrix_real_benchmark.png" style="width:2.35in;height:2.02in;object-fit:contain;background:#fff;flex-shrink:0;"/>
        <div style="font-size:8.8pt;color:#334155;line-height:1.38;">
          <strong style="color:#0f172a;font-size:9.3pt;">Confusion Matrix (ESC-50 Fold 5):</strong><br/>
          • <code>snore</code> Recall <strong>85.7%</strong> (30/35) — พลาดเป็น <code>talking_alarm</code> แค่ <strong>1 เฟรม</strong>!<br/>
          • <code>talking_alarm</code> Precision <strong>77.1%</strong> · F1 <strong>0.730</strong><br/>
          • ขนาดเพียง <strong>2.3 KB</strong> รันสดบน ESP32-S3
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>E7 On-Device AI (ml/train_and_benchmark.py → firmware/include/model_weights.h)</span><span>สไลด์ 7 / 12 · 4:20–5:05</span></div>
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

<!-- ==================== SLIDE 9: V. LIVE DEMO RUNBOOK (2 MIN 20 SEC) ==================== -->
<section class="slide dark">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">V. การสาธิตสดหน้าห้อง (LIVE DEMO — 2 นาที 20 วินาที)</span></div>
    <span class="speaker">ผู้สาธิต: จิรณินท์ + ศรวัสย์ + ภัทรดนัย (5:35–7:55)</span>
  </div>
  <h2>แผนการสาธิตระบบจริง End-to-End 5 ขั้นตอน</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card">
        <h3>ลำดับการสาธิตสด</h3>
        <ol style="font-size:12pt;line-height:1.58;">
          <li><strong>เซ็นเซอร์สด 2 บอร์ด (M1/M3):</strong> โชว์ค่าจริง <code>AHT21 + ENS160</code> และสตรีม AI 1 Hz จาก <code>node-01</code></li>
          <li><strong>ปุ่ม Mute ISR (E2/M7):</strong> กด <code>KY-004</code> บน Box 1 → ไฟแดงทันที (&lt;1 ms) + หน้าเว็บขึ้น <code>MUTED</code></li>
          <li><strong>ยกธง SG90 (M2/M4):</strong> สั่งยกธงบน <code>GPIO 2</code> (<code>0°→70°</code>, ตัด PWM 600 ms) + Buzzer + RGB LED</li>
          <li><strong>Cloud &amp; Discord (M5/M6/E5):</strong> ยิงแจ้งเตือนเข้า Discord สด (HTTPS) + โชว์กราฟ ThingSpeak TLS</li>
          <li><strong>3-Node Scalability &amp; E4 (II/E4):</strong> รัน <code>run_benchmark.py</code> โชว์ 3 โหนด 0% loss + Dedup + Replay</li>
        </ol>
      </div>
      <div class="card">
        <h3>หน้าจอหลัก &amp; แผนสำรองออฟไลน์</h3>
        <ul style="font-size:11.5pt;line-height:1.55;">
          <li><strong>Embedded UI บน ESP32:</strong> <code>http://&lt;GW_IP&gt;/</code> และ <code>/3d</code></li>
          <li><strong>Next.js 3D Room UI:</strong> <code>http://localhost:3000/</code> และ <code>/devices</code></li>
          <li><strong>Cloud &amp; Alerts:</strong> ThingSpeak Channel <code>3599802</code> + ห้อง Discord ทีม</li>
          <li><strong>Zero-Internet Fallback:</strong> หากฮอตสปอตมีสัญญาณรบกวน เกาะ SoftAP <code>SleepGuardian-GW</code> → <code>http://192.168.4.1/</code> ระบบเซ็นเซอร์ 3D และ SG90 ทำงานต่อได้ <strong>100% ออฟไลน์</strong></li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer"><span>V. Live Demonstration (2 pts) + Proves M1–M7 &amp; E1–E8 Live</span><span>สไลด์ 9 / 12 · 5:35–7:55</span></div>
</section>

<!-- ==================== SLIDE 10: IV.1 TEST PLAN (NORMAL/EDGE/FAILURE) & ROBUSTNESS ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill orange">IV.1 แผนการทดสอบ (3 คะแนน) + III.2–3 ความทนทาน (6 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (7:55–8:40)</span>
  </div>
  <h2>แผนการทดสอบครบ 3 ภาวะ (Normal / Edge / Failure) &amp; การกู้คืนอัตโนมัติ</h2>
  <div class="content">
    <table style="font-size:9.5pt;margin-bottom:0.14in;">
      <thead>
        <tr>
          <th style="width:7%;">รหัส</th>
          <th style="width:15%;">ประเภท</th>
          <th style="width:36%;">ขั้นตอนการทดสอบจริงบนฮาร์ดแวร์</th>
          <th style="width:33%;">ผลที่วัดได้จริง</th>
          <th style="width:9%;text-align:center;">สถานะ</th>
        </tr>
      </thead>
      <tbody>
        <tr><td><strong>T1</strong></td><td><span class="badge ok">ภาวะปกติ</span></td><td>สตรีมเสียง/IMU บน <code>node-01</code> + อ่าน <code>AHT21/ENS160</code> บน Board 2</td><td>อัปเดตทุก 1–5 วิ; ThingSpeak TLS &amp; Discord HTTPS ส่งสำเร็จ</td><td style="text-align:center;"><strong style="color:#047857;">ผ่าน</strong></td></tr>
        <tr><td><strong>T2</strong></td><td><span class="badge ok">ภาวะปกติ</span></td><td>สั่งยก/ลดธง (<code>POST /api/flag</code>) และเงื่อนไข Policy <code>20/30 วิ</code></td><td>SG90 หมุน <code>0°↔70°</code> ตัด PWM 600 ms + Buzzer 2.4 kHz + RGB</td><td style="text-align:center;"><strong style="color:#047857;">ผ่าน</strong></td></tr>
        <tr><td><strong>T3</strong></td><td><span class="badge edge">กรณีขอบ</span></td><td>รัน 3 โหนดพร้อมกัน (<code>node-01</code> จริง + 2 sim @ 20 Hz) ด้วย <code>run_benchmark.py</code></td><td>รับครบ <strong>60/60 ACKs (0.0% loss)</strong> แยกเก็บตาม <code>node_id</code> ถูกต้อง</td><td style="text-align:center;"><strong style="color:#047857;">ผ่าน</strong></td></tr>
        <tr><td><strong>T4</strong></td><td><span class="badge edge">กรณีขอบ</span></td><td>ยิงแพ็กเก็ตจากโหนดนอกสิทธิ์ (<code>node-sim-03</code>) และแทรกคีย์ <code>raw_audio</code></td><td>Gateway ปฏิเสธทั้งโหนดแปลกปลอมและแพ็กเก็ตเสียงดิบทันที (E5/M7)</td><td style="text-align:center;"><strong style="color:#047857;">ผ่าน</strong></td></tr>
        <tr><td><strong>T5</strong></td><td><span class="badge fail">ภาวะขัดข้อง</span></td><td>ยิงซ้ำ 10 ชุด, ส่งข้ามลำดับ <code>seq=32→31</code>, ระบายคิว <code>replay</code> 20 แพ็กเก็ต</td><td>ตัดซ้ำ <strong>10/10</strong> (<code>dup=true</code>), กู้ <code>seq=31</code>, commit replay <strong>20/20</strong> ใน 1.98 วิ</td><td style="text-align:center;"><strong style="color:#047857;">ผ่าน</strong></td></tr>
        <tr><td><strong>T6</strong></td><td><span class="badge fail">ภาวะขัดข้อง</span></td><td>จำลองโมดูลเสียดึงขา <code>SDA (GPIO 8)</code> ลง <code>LOW</code> ค้างตอนบูต</td><td>ตรวจเจอ <code>SDA=LOW!</code> รัน 9-clock recovery ข้าม I²C ให้ Wi-Fi/SG90 บูตต่อได้</td><td style="text-align:center;"><strong style="color:#047857;">ผ่าน</strong></td></tr>
        <tr><td><strong>T7</strong></td><td><span class="badge fail">ภาวะขัดข้อง</span></td><td>กดปุ่ม <code>KY-004 (GPIO 15)</code> ระหว่างสตรีมเสียงสด</td><td>ISR ทำงาน <code>&lt;1 ms</code> ตัด I²S ไฟแดงค้าง แดชบอร์ดขึ้น <code>MUTED</code> ทันที</td><td style="text-align:center;"><strong style="color:#047857;">ผ่าน</strong></td></tr>
      </tbody>
    </table>
    <div class="grid-3">
      <div class="card green" style="padding:0.1in 0.14in;"><h3 style="font-size:10.8pt;color:#047857;">{ICO_CHECK}Auto-Recovery (III.3)</h3><p style="font-size:9.5pt;margin:0;line-height:1.35;">Wi-Fi/อินเทอร์เน็ตหลุดหรือไฟดับแล้วติดใหม่ ทั้ง Node และ Gateway เชื่อมต่อเองอัตโนมัติและระบายคิว PSRAM 600 ช่องโดยไม่เสียข้อมูล</p></div>
      <div class="card blue" style="padding:0.1in 0.14in;"><h3 style="font-size:10.8pt;">{ICO_BOX}Bench &amp; Room Testing (III.2)</h3><p style="font-size:9.5pt;margin:0;line-height:1.35;">ทดสอบบูรณาการจริงบนฮาร์ดแวร์คู่ในสภาพแวดล้อมห้องพักจริง ตรวจแรงดันไฟ 5V/3.3V และวัดค่าอากาศ/เสียงต่อเนื่อง</p></div>
      <div class="card orange" style="padding:0.1in 0.14in;"><h3 style="font-size:10.8pt;color:#c2410c;">{ICO_SHIELD}Reproducible Harness</h3><p style="font-size:9.5pt;margin:0;line-height:1.35;">ทุกเคสทดสอบบันทึกผลอัตโนมัติลง <code>docs/metrics/benchmark_results.json</code> ตรวจสอบย้อนหลังและรันซ้ำโชว์สดได้ใน 15 วินาที</p></div>
    </div>
  </div>
  <div class="footer"><span>IV.1 Test Plan (Normal + Edge + Failure = 3 pts) + III.2–3 Field Testing &amp; Robustness</span><span>สไลด์ 10 / 12 · 7:55–8:40</span></div>
</section>

<!-- ==================== SLIDE 11: IV.2-3 QUANTITATIVE METRICS & COST CHARTS ==================== -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">IV.2–3 ผลการวัดเชิงปริมาณจริง &amp; การวิเคราะห์เปรียบเทียบ (7 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (8:40–9:30)</span>
  </div>
  <h2>กราฟผลทดสอบจริง (Repeated + Variation) และความคุ้มค่าเทียบคู่แข่ง</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:0.18in;margin-bottom:0.13in;">
      <div class="card blue" style="padding:0.12in 0.15in;">
        <h3 style="font-size:11.5pt;margin-bottom:4px;">การกระจายตัวของความหน่วงจริง (Min / p50 / p95 / Max)</h3>
        <svg viewBox="0 0 520 198" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">
          <line x1="168" y1="8" x2="168" y2="168" stroke="#94a3b8" stroke-width="1"/>
          <line x1="238" y1="8" x2="238" y2="168" stroke="#e2e8f0" stroke-dasharray="3 3"/>
          <line x1="308" y1="8" x2="308" y2="168" stroke="#e2e8f0" stroke-dasharray="3 3"/>
          <line x1="378" y1="8" x2="378" y2="168" stroke="#e2e8f0" stroke-dasharray="3 3"/>
          <line x1="448" y1="8" x2="448" y2="168" stroke="#e2e8f0" stroke-dasharray="3 3"/>
          <text x="168" y="182" text-anchor="middle" font-size="9" fill="#64748b">0</text>
          <text x="238" y="182" text-anchor="middle" font-size="9" fill="#64748b">300</text>
          <text x="308" y="182" text-anchor="middle" font-size="9" fill="#64748b">600</text>
          <text x="378" y="182" text-anchor="middle" font-size="9" fill="#64748b">900</text>
          <text x="448" y="182" text-anchor="middle" font-size="9" fill="#64748b">1200 ms</text>
          <text x="160" y="28" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">GW Commit→ACK (n=71)</text>
          <rect x="168" y="16" width="5" height="16" rx="2" fill="#059669"/>
          <text x="180" y="28" font-size="9.5" font-weight="700" fill="#047857">p50 3.45 ms · p95 3.72 ms (เป้า &lt;50ms)</text>
          <text x="160" y="60" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">E4 Replay/pkt (n=20)</text>
          <rect x="168" y="48" width="12" height="16" rx="2" fill="#0284c7"/>
          <text x="187" y="60" font-size="9.5" font-weight="700" fill="#0369a1">p50 37.99 ms (20/20 ใน 1.98 วิ)</text>
          <text x="160" y="92" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">3-Node RTT 20Hz (n=60)</text>
          <line x1="173" y1="88" x2="303" y2="88" stroke="#64748b" stroke-width="2.2"/>
          <rect x="178" y="80" width="53" height="16" rx="3" fill="#2563eb"/>
          <line x1="184" y1="80" x2="184" y2="96" stroke="#fff" stroke-width="2.2"/>
          <text x="311" y="92" font-size="9.2" font-weight="700" fill="#1e40af">p50 68.2 · p95 268.5 ms</text>
          <text x="160" y="124" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">HTTP Dashboard (n=10)</text>
          <line x1="212" y1="120" x2="452" y2="120" stroke="#64748b" stroke-width="2.2"/>
          <rect x="226" y="112" width="76" height="16" rx="3" fill="#6366f1"/>
          <line x1="246" y1="112" x2="246" y2="128" stroke="#fff" stroke-width="2.2"/>
          <text x="310" y="110" font-size="9" font-weight="700" fill="#4338ca">p50 332.5 ms (max 1,217)</text>
          <text x="160" y="156" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">SG90 Cycle GPIO2 (n=4)</text>
          <rect x="328" y="144" width="128" height="16" rx="3" fill="#ea580c"/>
          <line x1="392" y1="144" x2="392" y2="160" stroke="#fff" stroke-width="2.5"/>
          <text x="172" y="156" font-size="8.7" font-weight="700" fill="#9a3412">958±269 ms (รวม 600ms release)</text>
        </svg>
      </div>
      <div class="card green" style="padding:0.12in 0.15in;">
        <h3 style="font-size:11.5pt;margin-bottom:4px;color:#047857;">อัตราความสำเร็จ E4/AI &amp; ทรัพยากร ESP32-S3</h3>
        <svg viewBox="0 0 410 198" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">
          <text x="4" y="18" font-size="9.5" fill="#1e293b">3-Node Delivery (60/60)</text>
          <rect x="148" y="7" width="205" height="13" rx="6" fill="#e2e8f0"/><rect x="148" y="7" width="205" height="13" rx="6" fill="#059669"/>
          <text x="360" y="18" font-size="9.5" font-weight="700" fill="#047857">100%</text>
          <text x="4" y="40" font-size="9.5" fill="#1e293b">E4 Duplicate Drop (10/10)</text>
          <rect x="148" y="29" width="205" height="13" rx="6" fill="#e2e8f0"/><rect x="148" y="29" width="205" height="13" rx="6" fill="#059669"/>
          <text x="360" y="40" font-size="9.5" font-weight="700" fill="#047857">100%</text>
          <text x="4" y="62" font-size="9.5" fill="#1e293b">E4 Backlog Replay (20/20)</text>
          <rect x="148" y="51" width="205" height="13" rx="6" fill="#e2e8f0"/><rect x="148" y="51" width="205" height="13" rx="6" fill="#0284c7"/>
          <text x="360" y="62" font-size="9.5" font-weight="700" fill="#0369a1">100%</text>
          <text x="4" y="84" font-size="9.5" fill="#1e293b">AI ESC-50 Fold 5 F1</text>
          <rect x="148" y="73" width="205" height="13" rx="6" fill="#e2e8f0"/><rect x="148" y="73" width="147" height="13" rx="6" fill="#ea580c"/>
          <text x="360" y="84" font-size="9.5" font-weight="700" fill="#c2410c">71.9%</text>
          <line x1="4" y1="98" x2="404" y2="98" stroke="#cbd5e1"/>
          <circle cx="68" cy="144" r="28" fill="none" stroke="#e2e8f0" stroke-width="9"/>
          <circle cx="68" cy="144" r="28" fill="none" stroke="#2563eb" stroke-width="9" stroke-dasharray="25.2 176" transform="rotate(-90 68 144)"/>
          <text x="68" y="148" text-anchor="middle" font-size="11" font-weight="800" fill="#1e3a8a">14.3%</text>
          <text x="68" y="188" text-anchor="middle" font-size="9" fill="#475569">GW RAM Used</text>
          <circle cx="205" cy="144" r="28" fill="none" stroke="#e2e8f0" stroke-width="9"/>
          <circle cx="205" cy="144" r="28" fill="none" stroke="#4f46e5" stroke-width="9" stroke-dasharray="59 176" transform="rotate(-90 205 144)"/>
          <text x="205" y="148" text-anchor="middle" font-size="11" font-weight="800" fill="#3730a3">33.5%</text>
          <text x="205" y="188" text-anchor="middle" font-size="9" fill="#475569">GW Flash Used</text>
          <circle cx="342" cy="144" r="28" fill="none" stroke="#e2e8f0" stroke-width="9"/>
          <circle cx="342" cy="144" r="28" fill="none" stroke="#059669" stroke-width="9" stroke-dasharray="167 176" transform="rotate(-90 342 144)"/>
          <text x="342" y="148" text-anchor="middle" font-size="10.5" font-weight="800" fill="#065f46">8.2 MB</text>
          <text x="342" y="188" text-anchor="middle" font-size="9" fill="#475569">PSRAM Heap ว่าง</text>
        </svg>
      </div>
    </div>
    <div class="card orange" style="padding:0.11in 0.16in;">
      <svg viewBox="0 0 920 110" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">
        <text x="0" y="14" font-size="11" font-weight="700" fill="#9a3412">เปรียบเทียบต้นทุน (บาท) &amp; วิเคราะห์ Variance: ค่า max RTT/HTTP เกิดช่วง TLS handshake แต่ PSRAM Ring กันข้อมูลหายได้ 100%</text>
        <text x="192" y="38" text-anchor="end" font-size="10.5" font-weight="700" fill="#047857">SleepGuardian G31 (ของเรา)</text>
        <rect x="200" y="25" width="216" height="17" rx="4" fill="#059669"/>
        <text x="424" y="38" font-size="10" font-weight="700" fill="#047857">~฿2,400 — ครบทั้ง eCO₂/TVOC + On-MCU Audio AI + ธง SG90 ออฟไลน์ + Privacy</text>
        <text x="192" y="61" text-anchor="end" font-size="10" fill="#334155">Qingping / Eve Room</text>
        <rect x="200" y="49" width="288" height="15" rx="4" fill="#94a3b8"/>
        <text x="496" y="60" font-size="9.5" fill="#475569">~฿2,600–3,800 (วัดเฉพาะอากาศ ไม่มี Audio AI หรือแอคชูเอเตอร์)</text>
        <text x="192" y="84" text-anchor="end" font-size="10" fill="#334155">Amazon Halo Rise</text>
        <rect x="200" y="72" width="450" height="15" rx="4" fill="#64748b"/>
        <text x="658" y="83" font-size="9.5" fill="#475569">~฿5,000 (พึ่ง Cloud / ไม่วัด CO₂)</text>
        <text x="192" y="106" text-anchor="end" font-size="10" fill="#334155">Withings Sleep Analyzer</text>
        <rect x="200" y="94" width="495" height="15" rx="4" fill="#475569"/>
        <text x="703" y="105" font-size="9.5" fill="#475569">~฿5,500 (ระบบปิด / ไม่วัดอากาศ)</text>
      </svg>
    </div>
  </div>
  <div class="footer"><span>IV.2 Quantitative Metrics (4 pts) + IV.3 Analysis &amp; Comparison (3 pts) · docs/metrics/benchmark_results.json</span><span>สไลด์ 11 / 12 · 8:40–9:30</span></div>
</section>

<!-- ==================== SLIDE 12: LESSONS, M1-M8 SUMMARY, TEAMWORK & Q&A ==================== -->
<section class="slide dark">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">บทเรียนทางวิศวกรรม · ทีมงาน G31 &amp; สรุปความครบถ้วน</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (9:30–10:00)</span>
  </div>
  <h2>ปัญหาหน้างานที่แก้สำเร็จ · เบื้องหลังทีม G31 &amp; พร้อมรับคำถาม Q&amp;A</h2>
  <div class="content">
    <div class="grid-2" style="margin-bottom:0.14in;">
      <div class="card" style="padding:0.12in 0.16in;">
        <h3>{ICO_WRENCH}ปัญหาฮาร์ดแวร์จริงที่เราแก้ไขจบ</h3>
        <ul style="font-size:10.3pt;line-height:1.42;">
          <li><strong>ESP32-S3 Wire Error 263:</strong> เปลี่ยน <code>endTransmission(false)</code> → <code>true</code> บน Board 1 ทำให้บัส I²C เหลือ 0 errors</li>
          <li><strong>Stuck-LOW I²C Bus:</strong> เพิ่ม GPIO idle check + 9-clock recovery และย้าย SG90 ไป <code>GPIO 2</code> (Timer 3 แยกจาก RGB)</li>
          <li><strong>HTTP Coalescing:</strong> รวม API เป็น <code>/api/dashboard</code> จุดเดียว ลดภาระ WebServer บน ESP32 ลื่นไหล 100%</li>
        </ul>
      </div>
      <div class="card" style="padding:0.12in 0.16in;">
        <h3>{ICO_SHIELD}เช็กลิสต์ความครบถ้วน (M1–M8 + Depth 10/10)</h3>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 8px 0;">
          <span class="pill">M1: 6+ Sensors</span><span class="pill">M2: SG90 GPIO2</span><span class="pill">M3: SoftAP MQTT</span><span class="pill">M4: AI Closed-Loop</span>
          <span class="pill">M5: ThingSpeak+Web</span><span class="pill">M6: Discord TLS</span><span class="pill">M7: Safety+Privacy</span><span class="pill">M8: Public Git</span><span class="pill">E1,2,4,5,7+8 (10/10)</span>
        </div>
        <div style="font-size:10pt;color:#cbd5e1;margin-bottom:6px;"><strong>GitHub:</strong> <code>https://github.com/fifaak/embed_finalproj</code> (0 secrets committed)</div>
        <div style="display:flex;align-items:center;gap:10px;">
          {LOGO_SM}
          <span style="font-size:14pt;font-weight:700;color:#60a5fa;">ขอบคุณครับ — ทีม G31 พร้อมรับคำถาม Q&amp;A ครับ!</span>
        </div>
      </div>
    </div>
    <div class="grid-4" style="gap:0.12in;">
      <div class="photo-tile" style="border-color:#334155;"><img src="assets/team_pm_planning.jpg" style="height:1.85in;"/><div class="cap" style="background:#0f172a;color:#e2e8f0;font-size:8.5pt;"><strong>วางแผน &amp; ทดสอบระบบ</strong></div></div>
      <div class="photo-tile" style="border-color:#334155;"><img src="assets/team_hardware_wiring.jpg" style="height:1.85in;"/><div class="cap" style="background:#0f172a;color:#e2e8f0;font-size:8.5pt;"><strong>ต่อวงจร Sensor Node</strong></div></div>
      <div class="photo-tile" style="border-color:#334155;"><img src="assets/team_firmware_session.jpg" style="height:1.85in;"/><div class="cap" style="background:#0f172a;color:#e2e8f0;font-size:8.5pt;"><strong>พัฒนาเฟิร์มแวร์ &amp; โมเดล AI</strong></div></div>
      <div class="photo-tile" style="border-color:#334155;"><img src="assets/team_bench_integration.jpg" style="height:1.85in;"/><div class="cap" style="background:#0f172a;color:#e2e8f0;font-size:8.5pt;"><strong>ทดสอบบูรณาการบอร์ดคู่ &amp; 3D</strong></div></div>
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
