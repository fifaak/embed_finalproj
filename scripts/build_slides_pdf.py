#!/usr/bin/env python3
"""
Builds polished Thai-primary 13-slide 16:9 widescreen PDF (G31_SleepGuardian_Slides.pdf)
featuring custom SleepGuardian SVG Logo, crisp inline SVG icons, official module photos
(ESP32-S3, SG90, MPU-6050), real wired board photos, live dashboard screenshots,
visual benchmark bar charts, and Team G31 collaboration gallery.
"""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_PATH = os.path.join(ROOT, "docs", "submission", "html", "G31_SleepGuardian_Slides.html")
PDF_PATH = os.path.join(ROOT, "docs", "submission", "G31_SleepGuardian_Slides.pdf")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

LOGO_LG = """<svg viewBox="0 0 64 64" width="66" height="66" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#3b82f6"/><stop offset="55%" stop-color="#6366f1"/><stop offset="100%" stop-color="#06b6d4"/></linearGradient></defs><path d="M32 4 L56 13 V31 C56 46 45 55.5 32 60 C19 55.5 8 46 8 31 V13 Z" fill="url(#g1)"/><path d="M36 18 A12 12 0 1 0 47 35 A9.5 9.5 0 1 1 36 18 Z" fill="#fef08a"/><polyline points="16,41 23,41 27,34 31,46 35,38 39,41 48,41" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

LOGO_SM = """<svg viewBox="0 0 64 64" width="24" height="24" xmlns="http://www.w3.org/2000/svg" style="vertical-align:middle;"><path d="M32 4 L56 13 V31 C56 46 45 55.5 32 60 C19 55.5 8 46 8 31 V13 Z" fill="#2563eb"/><path d="M36 18 A12 12 0 1 0 47 35 A9.5 9.5 0 1 1 36 18 Z" fill="#fef08a"/><polyline points="16,41 23,41 27,34 31,46 35,38 39,41 48,41" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

ICO_SHIELD = """<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-4px;margin-right:6px;"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>"""
ICO_ALERT = """<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-4px;margin-right:6px;"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>"""
ICO_CPU = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>"""
ICO_ZAP = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>"""
ICO_WIFI = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>"""
ICO_LOCK = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>"""
ICO_MIC = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>"""
ICO_BOX = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>"""
ICO_BELL = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>"""
ICO_WRENCH = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px;margin-right:5px;"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>"""

SLIDES_HTML = f"""<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8"/>
<base href="../../"/>
<title>SleepGuardian G31 — สไลด์นำเสนอฉบับสมบูรณ์</title>
<style>
  @page {{ size: 13.333in 7.5in; margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: 'Sukhumvit Set', 'Thonburi', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
    color: #0f172a;
    background: #0f172a;
  }}
  .slide {{
    width: 13.333in;
    height: 7.5in;
    page-break-after: always;
    position: relative;
    overflow: hidden;
    background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
    display: flex;
    flex-direction: column;
    padding: 0.42in 0.56in 0.36in 0.56in;
  }}
  .slide.dark {{
    background: radial-gradient(circle at 85% 15%, #1e3a8a 0%, #0f172a 48%, #020617 100%);
    color: #f8fafc;
  }}
  .top-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.18in;
    border-bottom: 1.8px solid #cbd5e1;
    padding-bottom: 0.08in;
  }}
  .slide.dark .top-bar {{ border-bottom-color: #334155; }}
  .brand-left {{ display: flex; align-items: center; gap: 10px; }}
  .pill {{
    display: inline-block;
    background: #dbeafe;
    color: #1e40af;
    font-weight: 700;
    font-size: 10.5pt;
    padding: 3px 12px;
    border-radius: 999px;
  }}
  .pill.green {{ background: #dcfce7; color: #065f46; }}
  .pill.orange {{ background: #ffedd5; color: #9a3412; }}
  .pill.indigo {{ background: #e0e7ff; color: #3730a3; }}
  .slide.dark .pill {{ background: rgba(59,130,246,0.28); border: 1px solid #60a5fa; color: #dbeafe; }}
  .speaker {{ font-size: 10.5pt; color: #475569; font-weight: 600; }}
  .slide.dark .speaker {{ color: #94a3b8; }}
  h1 {{ font-size: 36pt; line-height: 1.1; margin: 0; color: #fff; }}
  h2 {{ font-size: 22pt; line-height: 1.22; margin: 0 0 0.16in 0; color: #0f172a; }}
  .slide.dark h2 {{ color: #f8fafc; }}
  h3 {{ font-size: 13.8pt; margin: 0 0 8px 0; color: #1e3a8a; }}
  .content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.24in; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.2in; }}
  .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.16in; }}
  .card {{
    background: #ffffff;
    border: 1.4px solid #cbd5e1;
    border-radius: 12px;
    padding: 0.2in;
    box-shadow: 0 3px 10px rgba(15,23,42,0.04);
  }}
  .card.blue {{ border-top: 4px solid #2563eb; }}
  .card.green {{ border-top: 4px solid #059669; }}
  .card.orange {{ border-top: 4px solid #ea580c; }}
  .card.indigo {{ border-top: 4px solid #4f46e5; }}
  .slide.dark .card {{
    background: rgba(15, 23, 42, 0.72);
    border-color: #334155;
    color: #f1f5f9;
  }}
  .slide.dark .card h3 {{ color: #93c5fd; }}
  ul, ol {{ margin: 0; padding-left: 20px; font-size: 12.2pt; line-height: 1.48; }}
  li {{ margin-bottom: 5px; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 11pt;
    background: #fff;
    border-radius: 8px;
    overflow: hidden;
  }}
  th {{ background: #1e293b; color: #fff; padding: 7px 9px; text-align: left; }}
  td {{ border: 1px solid #cbd5e1; padding: 6.5px 9px; vertical-align: top; }}
  tbody tr:nth-child(even) {{ background: #f8fafc; }}
  .kpi-num {{ font-size: 25pt; font-weight: 800; color: #2563eb; line-height: 1.05; }}
  .slide.dark .kpi-num {{ color: #60a5fa; }}
  .kpi-sub {{ font-size: 10pt; color: #475569; margin-top: 4px; }}
  .slide.dark .kpi-sub {{ color: #cbd5e1; }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    background: #e2e8f0;
    color: #0f172a;
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 10pt;
  }}
  .slide.dark code {{ background: #1e293b; color: #93c5fd; border: 1px solid #334155; }}
  .photo-tile {{
    background: #fff;
    border: 1.4px solid #cbd5e1;
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 3px 10px rgba(15,23,42,0.05);
  }}
  .photo-tile img {{ width: 100%; object-fit: cover; display: block; }}
  .photo-tile .cap {{ padding: 0.08in 0.1in; font-size: 10pt; color: #1e293b; line-height: 1.3; }}
  .bar-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 10px; font-size: 10.5pt; }}
  .bar-track {{ flex: 1; height: 14px; background: #e2e8f0; border-radius: 999px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 999px; background: linear-gradient(90deg, #2563eb, #06b6d4); }}
  .bar-fill.green {{ background: linear-gradient(90deg, #059669, #34d399); }}
  .bar-fill.orange {{ background: linear-gradient(90deg, #ea580c, #fb923c); }}
  .footer {{
    display: flex;
    justify-content: space-between;
    font-size: 9.2pt;
    color: #64748b;
    margin-top: 0.12in;
    border-top: 1px solid #cbd5e1;
    padding-top: 0.07in;
  }}
  .slide.dark .footer {{ border-top-color: #334155; color: #94a3b8; }}
</style>
</head>
<body>

<!-- SLIDE 1: COVER -->
<section class="slide dark">
  <div class="top-bar">
    <span class="pill">CEDT EMBEDDED SYSTEMS FINAL PROJECT 2026</span>
    <span class="speaker">กลุ่ม G31 (putterlovemom2) · คณะวิศวกรรมศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย</span>
  </div>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.35fr 1fr;gap:0.35in;align-items:center;margin-bottom:0.22in;">
      <div>
        <div style="display:flex;align-items:center;gap:14px;margin-bottom:10px;">
          {LOGO_LG}
          <div>
            <h1>SleepGuardian</h1>
            <div style="font-size:13pt;color:#93c5fd;font-weight:600;">Privacy-First Edge-AI Dormitory Sleep Monitor</div>
          </div>
        </div>
        <p style="font-size:15.5pt;color:#e2e8f0;margin:8px 0 14px 0;line-height:1.45;">
          ระบบติดตามสภาพแวดล้อมการนอนในหอพักแบบเน้นความเป็นส่วนตัวด้วย Edge AI<br/>
          <span style="font-size:12.5pt;color:#94a3b8;">Dual ESP32-S3 ไร้ Docker · Audio AI บน MCU · แอคชูเอเตอร์ปิดวงจรออฟไลน์ · TLS Cloud</span>
        </p>
        <div class="grid-4" style="gap:10px;">
          <div class="card" style="padding:10px;"><div class="kpi-num" style="font-size:20pt;">3.45 ms</div><div class="kpi-sub" style="font-size:8.5pt;">Commit-to-ACK p50</div></div>
          <div class="card" style="padding:10px;"><div class="kpi-num" style="font-size:20pt;color:#34d399;">0.0%</div><div class="kpi-sub" style="font-size:8.5pt;">Packet Loss (3 โหนด)</div></div>
          <div class="card" style="padding:10px;"><div class="kpi-num" style="font-size:20pt;color:#fb923c;">71.9%</div><div class="kpi-sub" style="font-size:8.5pt;">ESC-50 F1 บน MCU</div></div>
          <div class="card" style="padding:10px;"><div class="kpi-num" style="font-size:20pt;color:#a5b4fc;">10/10</div><div class="kpi-sub" style="font-size:8.5pt;">Embedded Depth</div></div>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
        <div style="background:rgba(255,255,255,0.95);border-radius:12px;padding:10px;text-align:center;">
          <img src="assets/mod_esp32s3.png" style="width:100%;height:1.45in;object-fit:contain;"/>
          <div style="color:#0f172a;font-size:9pt;font-weight:700;">Dual ESP32-S3-DevKitC-1</div>
        </div>
        <div style="background:rgba(255,255,255,0.95);border-radius:12px;padding:10px;text-align:center;">
          <img src="assets/mod_sg90.jpg" style="width:100%;height:1.45in;object-fit:contain;"/>
          <div style="color:#0f172a;font-size:9pt;font-weight:700;">SG90 Flag Actuator (GPIO 2)</div>
        </div>
        <div style="grid-column:span 2;border-radius:12px;overflow:hidden;border:1.5px solid #334155;">
          <img src="assets/dash_embedded_live.jpg" style="width:100%;height:1.65in;object-fit:cover;display:block;"/>
        </div>
      </div>
    </div>
    <div class="grid-4" style="font-size:10pt;color:#e2e8f0;background:rgba(15,23,42,0.55);border:1px solid #334155;border-radius:10px;padding:10px 14px;">
      <div><strong>6833211521</strong> · นายภัทรดนัย อัคราช<br/><span style="color:#94a3b8;">Project Manager &amp; Test Lead</span></div>
      <div><strong>6833028021</strong> · นายจิรณินท์ พิริยะวัฒน์<br/><span style="color:#94a3b8;">HW Assembly &amp; Board Wiring</span></div>
      <div><strong>6833072621</strong> · นายณภัทร ศรวิชัย<br/><span style="color:#94a3b8;">Architect, Circuit &amp; On-Device ML</span></div>
      <div><strong>6833249421</strong> · นายศรวัสย์ ศรีสาคร<br/><span style="color:#94a3b8;">Enclosure &amp; 3D Mechanical</span></div>
    </div>
  </div>
  <div class="footer">
    <span>GitHub: https://github.com/fifaak/embed_finalproj</span>
    <span>สไลด์ 1 / 14 · 0:00</span>
  </div>
</section>

<!-- SLIDE 2: PROBLEM & PRIVACY -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">I. ที่มาของปัญหาและขอบเขตระบบ</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (0:00–1:15)</span>
  </div>
  <h2>ทำไมต้อง SleepGuardian? ปัญหาการนอนในหอพักที่อุปกรณ์ทั่วไปยังตอบไม่ครบ</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card orange">
        <h3 style="color:#c2410c;">{ICO_ALERT}ปัญหาจริงของนิสิตในหอพัก</h3>
        <ul>
          <li><strong>CO₂ สะสมสูง &amp; อากาศอับ</strong> ในห้องแอร์ปิดทึบ ทำให้นอนไม่เต็มอิ่ม ตื่นมามึนหัวและอ่อนเพลีย</li>
          <li><strong>เสียงรบกวนยามวิกาล &amp; นาฬิกาปลุกค้าง</strong> (กรน, คุยเสียงดัง, นาฬิกาปลุกไม่มีคนปิด) ไม่มีไทม์ไลน์เชื่อมโยงกับสภาพห้อง</li>
          <li><strong>อุปกรณ์ในท้องตลาดแยกส่วนและราคาสูง:</strong> เครื่องวัดอากาศไม่มี Audio AI/Actuator ส่วน Sleep Tracker (฿5,000+) ต้องพึ่งคลาวด์และไม่วัด CO₂</li>
        </ul>
      </div>
      <div class="card green">
        <h3 style="color:#047857;">{ICO_SHIELD}ขอบเขตและความเป็นส่วนตัว (Privacy by Design)</h3>
        <ul>
          <li><strong>ไม่ใช่เครื่องมือแพทย์ (Non-Medical):</strong> เฝ้าระวังสภาพห้อง + จำแนกเสียง 3 คลาส (<code>snore</code>, <code>talking_alarm</code>, <code>ambient</code>) ไม่วินิจฉัยโรค</li>
          <li><strong>เสียงดิบไม่เคยออกจาก RAM (M7):</strong> รัน AI บน ESP32-S3 แล้วล้าง buffer ด้วย <code>memset()</code> ทันที และ Gateway ปฏิเสธแพ็กเก็ตเสียงดิบทุกกรณี</li>
          <li><strong>ปุ่มปิดไมค์กายภาพ (E2):</strong> กดปุ่ม <code>KY-004</code> (GPIO 15 ISR) ตัดไมค์ I²S ทันทีใน &lt;1 ms</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 2 / 14</span></div>
</section>

<!-- SLIDE 3: 3D BEDROOM USE-CASE PLACEMENT -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill green">I.2 แบบจำลอง 3 มิติ · ตำแหน่งติดตั้งจริงในห้องนอน (3D Digital Twin)</span></div>
    <span class="speaker">ผู้บรรยาย: นายศรวัสย์ ศรีสาคร · Enclosure &amp; 3D Model (0:50–1:25)</span>
  </div>
  <h2>ภาพจำลอง 3 มิติการใช้งานจริงในห้องนอนหอพัก (แบบเดียวกับบน Dashboard <code>/3d</code>)</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.16in;">
      <div class="photo-tile">
        <img src="assets/3d_dorm_overview.jpg" style="height:2.18in;object-fit:cover;"/>
        <div class="cap"><strong>1. ภาพรวมตำแหน่งในห้องนอน:</strong> <strong>Box 1 (Sensor Node)</strong> วางที่โต๊ะหัวเตียงข้างหมอน · <strong>Box 2 (Gateway)</strong> วางที่โต๊ะทำงานข้างโน้ตบุ๊กแดชบอร์ด</div>
      </div>
      <div class="photo-tile">
        <img src="assets/3d_dorm_dataflow.jpg" style="height:2.18in;object-fit:cover;"/>
        <div class="cap"><strong>2. เส้นทางข้อมูล End-to-End ในห้องนอน:</strong> Wi-Fi SoftAP <code>Node → Gateway MQTT + ACK</code> · แดชบอร์ด <code>:80/:3000</code> · <code>ThingSpeak TLS</code> &amp; <code>Discord HTTPS</code></div>
      </div>
      <div class="photo-tile">
        <img src="assets/3d_node_xray.jpg" style="height:2.05in;object-fit:cover;"/>
        <div class="cap"><strong>3. ภายในกล่อง Box 1 (หัวเตียง — X-ray):</strong> ไมค์ <code>INMP441</code> หันหาเตียง · ปุ่ม Mute <code>KY-004</code> เอื้อมกดได้ทันทีจากเตียง · <code>MPU-6050</code> + <code>DS3231</code> + <code>RGB LED</code></div>
      </div>
      <div class="photo-tile">
        <img src="assets/3d_gateway_xray.jpg" style="height:2.05in;object-fit:cover;"/>
        <div class="cap"><strong>4. ภายในกล่อง Box 2 (โต๊ะทำงาน — X-ray):</strong> <code>ENS160+AHT21</code> ชิดช่องลมวัด eCO₂ จริง · ธง <strong>SG90 ยก 70° (GPIO 2)</strong> มองเห็นชัดจากเตียง · รางไฟ 5 V แยก</div>
      </div>
    </div>
  </div>
  <div class="footer"><span>แบบจำลอง 3 มิติโต้ตอบได้จริง (Three.js) บน ESP32 Gateway (/3d) และ Next.js Dashboard (:3000)</span><span>สไลด์ 3 / 14</span></div>
</section>

<!-- SLIDE 3: ARCHITECTURE -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill indigo">II. สถาปัตยกรรมและการไหลของข้อมูล</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (1:15–2:05)</span>
  </div>
  <h2>สถาปัตยกรรม Dual ESP32-S3 ไร้ Docker (Sensor Node → Gateway → Cloud)</h2>
  <div class="content">
    <svg viewBox="0 0 920 332" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;">
      <defs>
        <marker id="a1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#334155"/></marker>
        <marker id="aB" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#1d4ed8"/></marker>
        <marker id="aG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#047857"/></marker>
        <marker id="aO" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#c2410c"/></marker>
      </defs>
      <rect x="8" y="8" width="264" height="216" rx="12" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
      <rect x="8" y="8" width="264" height="34" rx="12" fill="#1d4ed8"/><rect x="8" y="28" width="264" height="14" fill="#1d4ed8"/>
      <text x="140" y="30" text-anchor="middle" fill="#fff" font-size="12.5" font-weight="700">BOARD 1: SENSOR NODE (ESP32-S3)</text>
      <text x="22" y="62" font-size="11.2" font-weight="700" fill="#0f172a">• INMP441 I²S → โมเดลเสียง AI (E7)</text>
      <text x="22" y="82" font-size="11.2" fill="#0f172a">• MPU-6050 (0x69) + MAX30102 (0x57)</text>
      <text x="22" y="102" font-size="11.2" fill="#0f172a">• DS3231 RTC (0x68) + AT24C32 (0x56)</text>
      <text x="22" y="122" font-size="11.2" fill="#0f172a">• ปุ่ม Mute KY-004 (GPIO15 ISR) + RGB</text>
      <text x="22" y="142" font-size="11.2" fill="#0f172a">• เรดาร์ HLK-LD2410C (UART เสริม)</text>
      <rect x="20" y="158" width="240" height="52" rx="8" fill="#dbeafe" stroke="#93c5fd"/>
      <text x="140" y="179" text-anchor="middle" font-size="10.8" font-weight="700" fill="#1e3a8a">5 FreeRTOS Tasks แยก Core 0/1 [E1]</text>
      <text x="140" y="197" text-anchor="middle" font-size="10" fill="#1e40af">PSRAM Ring 600 ช่อง (สำรองออฟไลน์ 10 นาที)</text>

      <line x1="274" y1="80" x2="362" y2="80" stroke="#1d4ed8" stroke-width="2.4" marker-end="url(#aB)"/>
      <text x="318" y="64" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1d4ed8">Wi-Fi SoftAP</text>
      <text x="318" y="76" text-anchor="middle" font-size="9.5" fill="#334155">MQTT :1883 (1 Hz)</text>
      <line x1="364" y1="120" x2="276" y2="120" stroke="#047857" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#aG)"/>
      <text x="320" y="138" text-anchor="middle" font-size="10" font-weight="700" fill="#047857">Commit-before-ACK</text>
      <text x="320" y="151" text-anchor="middle" font-size="9.5" fill="#475569">p50 = 3.45 ms (E4)</text>

      <rect x="366" y="8" width="278" height="216" rx="12" fill="#f0fdf4" stroke="#047857" stroke-width="2"/>
      <rect x="366" y="8" width="278" height="34" rx="12" fill="#047857"/><rect x="366" y="28" width="278" height="14" fill="#047857"/>
      <text x="505" y="30" text-anchor="middle" fill="#fff" font-size="12.5" font-weight="700">BOARD 2: GATEWAY (ESP32-S3)</text>
      <text x="380" y="62" font-size="11.2" font-weight="700" fill="#0f172a">• WIFI_AP_STA + PicoMQTT (:1883)</text>
      <text x="380" y="82" font-size="11.2" fill="#065f46" font-weight="700">• I²C (8/9): AHT21 (0x38) + ENS160 (0x53)</text>
      <text x="380" y="102" font-size="11.2" fill="#0f172a">• 64-bit ตัดซ้ำ + Allowlist โหนด (E4/E5)</text>
      <text x="380" y="122" font-size="11.2" fill="#0f172a">• Policy Engine (เตือน 20/30 วิ → ยกธง)</text>
      <text x="380" y="142" font-size="11.2" fill="#0f172a">• LittleFS /events.json + PSRAM Store</text>
      <rect x="378" y="158" width="254" height="52" rx="8" fill="#dcfce7" stroke="#86efac"/>
      <text x="505" y="179" text-anchor="middle" font-size="10.8" font-weight="700" fill="#065f46">เว็บ Dashboard &amp; 3D ในตัว (:80)</text>
      <text x="505" y="197" text-anchor="middle" font-size="10" fill="#047857">ไร้ Docker · หน่วยความจำว่าง 8,196 KB</text>

      <line x1="646" y1="68" x2="712" y2="68" stroke="#334155" stroke-width="2" marker-end="url(#a1)"/>
      <text x="679" y="56" text-anchor="middle" font-size="9.5" font-weight="700">TLS :8883</text>
      <line x1="646" y1="158" x2="712" y2="158" stroke="#334155" stroke-width="2" marker-end="url(#a1)"/>
      <text x="679" y="146" text-anchor="middle" font-size="9.5" font-weight="700">HTTPS :443</text>

      <rect x="716" y="18" width="194" height="84" rx="10" fill="#ffffff" stroke="#475569" stroke-width="1.8"/>
      <text x="813" y="44" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">ThingSpeak Cloud (M5)</text>
      <text x="813" y="64" text-anchor="middle" font-size="10.2" fill="#475569">DigiCert Root G2 CA (E5)</text>
      <text x="813" y="82" text-anchor="middle" font-size="9.8" fill="#047857" font-weight="700">อัปโหลดทุก 20 วิ · ไม่มีเสียงดิบ</text>

      <rect x="716" y="116" width="194" height="84" rx="10" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.8"/>
      <text x="813" y="142" text-anchor="middle" font-size="12" font-weight="700" fill="#312e81">Discord Bot Alert (M6)</text>
      <text x="813" y="162" text-anchor="middle" font-size="10.2" fill="#4338ca">GlobalSign Root CA (E5)</text>
      <text x="813" y="180" text-anchor="middle" font-size="9.8" fill="#4338ca" font-weight="700">แจ้งเตือนทันที · Cooldown 600 วิ</text>

      <line x1="448" y1="226" x2="448" y2="254" stroke="#c2410c" stroke-width="2.5" marker-end="url(#aO)"/>
      <rect x="175" y="257" width="390" height="64" rx="10" fill="#fff7ed" stroke="#c2410c" stroke-width="2"/>
      <text x="370" y="280" text-anchor="middle" font-size="11.8" font-weight="700" fill="#9a3412">แอคชูเอเตอร์ปิดวงจรหน้าเครื่อง (ทำงานแม้เน็ตล่ม)</text>
      <text x="370" y="301" text-anchor="middle" font-size="10.8" fill="#0f172a">ธง SG90: GPIO 2 (0°↔70°, ตัด PWM 600 ms) · Buzzer (GPIO 1) · RGB (4/5/6)</text>

      <line x1="568" y1="226" x2="658" y2="255" stroke="#334155" stroke-width="2" marker-end="url(#a1)"/>
      <rect x="588" y="257" width="322" height="64" rx="10" fill="#ffffff" stroke="#0f172a" stroke-width="1.8"/>
      <text x="749" y="280" text-anchor="middle" font-size="11.8" font-weight="700" fill="#0f172a">แดชบอร์ดแสดงผลสด 2 รูปแบบ (M5)</text>
      <text x="749" y="301" text-anchor="middle" font-size="10.4" fill="#334155">ESP32 SPA (:80 &amp; /3d) + Next.js 16 3D (:3000)</text>
    </svg>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 4 / 14</span></div>
</section>

<!-- SLIDE 4: PROPOSAL EVOLUTION -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">การปรับปรุงจาก Proposal สู่ระบบจริง (หัวข้อ 4.4)</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (2:05–2:45)</span>
  </div>
  <h2>การปรับปรุงฮาร์ดแวร์ให้คุ้มค่า เสถียร และพร้อมใช้งานจริงยิ่งขึ้น</h2>
  <div class="content">
    <table>
      <thead>
        <tr><th style="width:18%;">ส่วนประกอบ</th><th style="width:22%;">แผนเดิมใน Proposal</th><th style="width:26%;">ระบบจริงที่ใช้งาน (Final)</th><th>เหตุผลทางวิศวกรรม</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>Gateway Compute</strong></td><td>Raspberry Pi 5 + Docker + SQLite</td><td><strong>ESP32-S3 #2 (Standalone)</strong> + PicoMQTT + LittleFS</td><td>ลดต้นทุน ~฿3,000 บูตเร็ว &lt;3 วิ ตัดความเสี่ยงจาก OS/Docker รัน SoftAP+STA+Web ในชิปเดียว</td></tr>
        <tr><td><strong>เซ็นเซอร์ห้อง (GW)</strong></td><td>BME280 + SCD41 + BH1750</td><td><strong>ENS160 (0x53) + AHT21 (0x38)</strong> (+ BH1750 ready)</td><td>ได้ครบ Temp, RH, eCO₂, TVOC, AQI ในบอร์ดกะทัดรัดพร้อม T/RH compensation อัตโนมัติ</td></tr>
        <tr><td><strong>การขับ SG90 Servo</strong></td><td>PCA9685 ผ่าน I²C (0x40)</td><td><strong>Direct LEDC PWM บน GPIO 2</strong> (Timer 3, 50 Hz) + ไฟ 5 V</td><td>PCA9685 ดึงขา SDA ลง LOW ค้าง — ย้ายขับตรงผ่าน Timer 3 ทำให้ทั้ง I²C และ SG90 นิ่ง 100%</td></tr>
        <tr><td><strong>การแจ้งเตือน (M6)</strong></td><td>Telegram Bot API</td><td><strong>Discord Bot REST API</strong> (HTTPS TLS :443)</td><td>ส่งแจ้งเตือนเข้าห้องทีมได้ทันที ตรวจเช็กหลักฐานง่าย ใช้ใบรับรอง GlobalSign Root CA</td></tr>
      </tbody>
    </table>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 5 / 14</span></div>
</section>

<!-- SLIDE 5: HARDWARE & MODULES WITH REAL PHOTOS -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill green">III. การต่อวงจรและโมดูลฮาร์ดแวร์จริง (M1, M2, M7)</span></div>
    <span class="speaker">ผู้บรรยาย: นายจิรณินท์ พิริยะวัฒน์ (2:45–4:00)</span>
  </div>
  <h2>การประกอบวงจรจริง: 6+ เซ็นเซอร์บน 2 บอร์ด + แอคชูเอเตอร์ SG90 แยกไฟ 5 V</h2>
  <div class="content">
    <div class="grid-2" style="margin-bottom:0.14in;">
      <div class="card blue" style="padding:0.15in 0.18in;">
        <h3>{ICO_CPU}Board 1 — Sensor Node (ESP32-S3 #1)</h3>
        <ul style="font-size:11.2pt;">
          <li><strong>INMP441 (I²S):</strong> <code>SCK=6, WS=4, SD=5</code> — รับเสียง 16 kHz ให้ AI</li>
          <li><strong>I²C (<code>SDA=2, SCL=1</code>):</strong> <code>MPU-6050 (0x69)</code>, <code>MAX30102 (0x57)</code>, <code>DS3231 (0x68)</code>, <code>AT24C32 (0x56)</code></li>
          <li><strong>ปุ่ม Mute ISR:</strong> <code>KY-004 (GPIO 15)</code> + <strong>RGB LED:</strong> <code>GPIO 11/12/13</code></li>
        </ul>
      </div>
      <div class="card green" style="padding:0.15in 0.18in;">
        <h3 style="color:#047857;">{ICO_ZAP}Board 2 — Standalone Gateway (ESP32-S3 #2)</h3>
        <ul style="font-size:11.2pt;">
          <li><strong>I²C (<code>SDA=8, SCL=9</code>):</strong> <code>AHT21 (0x38: 25.75°C, 68.6%)</code> + <code>ENS160 (0x53: 517 ppm eCO₂, 81 ppb TVOC)</code></li>
          <li><strong>SG90 Flag (M2):</strong> <code>GPIO 2</code> (Timer 3, 50 Hz) + <strong>ไฟ 5 V แยกจากแจ็ค DC 9 V</strong></li>
          <li><strong>เตือนหน้าเครื่อง &amp; M7:</strong> Buzzer <code>GPIO 1</code> + RGB <code>4/5/6</code> · ไร้ไฟบ้าน 220 V · ตัด PWM 600 ms</li>
        </ul>
      </div>
    </div>
    <div class="grid-4">
      <div class="photo-tile"><img src="assets/mod_esp32s3.png" style="height:1.52in;object-fit:contain;background:#fff;padding:6px;"/><div class="cap"><strong>ESP32-S3-DevKitC-1</strong><br/>16 MB Flash / 8 MB PSRAM</div></div>
      <div class="photo-tile"><img src="assets/mod_mpu6050.jpg" style="height:1.52in;object-fit:contain;background:#fff;padding:6px;"/><div class="cap"><strong>MPU-6050 (I²C 0x69)</strong><br/>ตรวจจับแรงสั่นสะเทือนเตียง</div></div>
      <div class="photo-tile"><img src="assets/hw_node_breadboard.jpg" style="height:1.52in;"/><div class="cap"><strong>บอร์ดจริง: Board 1 Node</strong><br/>ชุดเซ็นเซอร์ข้างเตียง</div></div>
      <div class="photo-tile"><img src="assets/hw_gateway_board.jpg" style="height:1.52in;"/><div class="cap"><strong>บอร์ดจริง: Board 2 GW</strong><br/>Expansion + SG90 + ถ่าน 9V</div></div>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 6 / 14</span></div>
</section>

<!-- SLIDE 6: ENCLOSURE & 3D MODEL -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill orange">การออกแบบกล่อง 3D และ Digital Twin</span></div>
    <span class="speaker">ผู้บรรยาย: นายศรวัสย์ ศรีสาคร (4:00–5:15)</span>
  </div>
  <h2>ออกแบบกล่องใช้งานจริง (2 กล่อง) และโมเดล 3 มิติซิงก์ค่าเรียลไทม์</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:0.24in;align-items:stretch;">
      <div style="display:flex;flex-direction:column;gap:0.16in;">
        <div class="card orange" style="flex:1;">
          <h3 style="color:#c2410c;">{ICO_BOX}กล่อง 3D แยก 2 บทบาท (Enclosure Design)</h3>
          <ul style="font-size:11.8pt;">
            <li><strong>Box 1 (Bedside Node):</strong> วางข้างเตียงเงียบสนิท มีช่องรับเสียงตรงไมค์ <code>INMP441</code> และปุ่ม <strong>Mute</strong> กดสะดวกใกล้มือ</li>
            <li><strong>Box 2 (Desk Gateway):</strong> มีช่องระบายอากาศให้ <code>ENS160+AHT21</code> อ่านค่าอากาศแม่นยำไม่สะสมความร้อน, เจาะพอร์ต USB-C/DC 9V ครบ และช่องฝาบนสำหรับก้านธง <strong>SG90 (0°–70°)</strong></li>
            <li><strong>บำรุงรักษาง่าย:</strong> เปิดฝาแก้สายหน้างานและเคลื่อนย้ายไปสาธิตได้ปลอดภัย</li>
          </ul>
        </div>
        <div class="card indigo">
          <h3 style="color:#4338ca;">{ICO_CPU}Interactive 3D Twin (<code>/3d</code> &amp; Next.js <code>:3000</code>)</h3>
          <ul style="font-size:11.5pt;">
            <li>โมเดล 3D บีบอัด gzip เหลือเพียง <strong>26.9 KB</strong> เสิร์ฟตรงจากแฟลช ESP32 ที่ <code>/3d</code> ซิงก์สถานะธงและค่าห้องจริงทุก 2.5 วินาที</li>
          </ul>
        </div>
      </div>
      <div class="photo-tile">
        <img src="assets/hw_enclosure_bench.jpg" style="height:3.65in;object-fit:cover;"/>
        <div class="cap"><strong>กล่อง 3D และโต๊ะทดสอบจริงของทีม G31</strong><br/>แสดงกล่องสีดำพิมพ์ 3 มิติ บอร์ด ESP32-S3 คู่ และมัลติมิเตอร์ตรวจวัดแรงดัน</div>
      </div>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 7 / 14</span></div>
</section>

<!-- SLIDE 7: EMBEDDED DEPTH -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill indigo">II′. ความลึกด้านวิศวกรรมระบบฝังตัว (10 / 10 คะแนน)</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (5:15–6:00)</span>
  </div>
  <h2>Embedded Engineering Depth ครบ 5+1 รายการ (E1, E2, E4, E5, E7 + E8)</h2>
  <div class="content">
    <div class="grid-3">
      <div class="card blue"><h3>{ICO_CPU}E1 · FreeRTOS (5+2 Tasks)</h3><p style="font-size:11.3pt;margin:0;">แยก Core 1 สำหรับ <code>audio</code> (P5) กัน Wi-Fi แทรก I²S; Core 0 รัน <code>control</code> (P6), <code>motion</code> (P4), <code>packer</code> (P3), <code>net</code> (P2) สื่อสารผ่าน Queues/Mutexes</p></div>
      <div class="card green"><h3 style="color:#047857;">{ICO_ZAP}E2 · Hardware Interrupt</h3><p style="font-size:11.3pt;margin:0;">ปุ่ม <code>KY-004</code> (GPIO 15) ใช้ <code>IRAM_ATTR muteIsr</code> (debounce 200 ms) เรียกเฉพาะ <code>vTaskNotifyGiveFromISR()</code> ไม่มี blocking I/O ใน ISR</p></div>
      <div class="card orange"><h3 style="color:#c2410c;">{ICO_WIFI}E4 · Reliable Comms</h3><p style="font-size:11.3pt;margin:0;">PSRAM Ring 600 ช่อง (10 นาที) + Commit-before-ACK + 64-bit sliding dedup bitmap + LittleFS <code>/events.json</code> + Cloud Outbox 48 ช่อง</p></div>
      <div class="card indigo"><h3 style="color:#4338ca;">{ICO_LOCK}E5 · Security &amp; TLS</h3><p style="font-size:11.3pt;margin:0;">TLS 1.2+ Root CA pinning (DigiCert G2 / GlobalSign), allowlist โหนด, ปฏิเสธเสียงดิบ และ 0 secrets ใน GitHub</p></div>
      <div class="card blue"><h3>{ICO_MIC}E7 · On-MCU Audio AI</h3><p style="font-size:11.3pt;margin:0;">โมเดล MLP <code>sg-mlp24-esc50-v1</code> รันตรงบน ESP32-S3 Core 1 ไม่พึ่ง Pi หรือ Cloud เชื่อม Closed-Loop Policy ไปยกธง SG90</p></div>
      <div class="card green"><h3 style="color:#047857;">{ICO_WRENCH}E8 · Custom I²C Drivers</h3><p style="font-size:11.3pt;margin:0;">เขียน register-level driver เองสำหรับ MPU-6050, MAX30102, DS3231, AHT21, ENS160 พร้อม pre-boot bus check + 9-clock recovery</p></div>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 8 / 14</span></div>
</section>

<!-- SLIDE 8: ON-DEVICE AI -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">E7 &amp; M4 · โมเดล AI บนไมโครคอนโทรลเลอร์และการสั่งงานปิดวงจร</span></div>
    <span class="speaker">ผู้บรรยาย: นายณภัทร ศรวิชัย (6:00–6:45)</span>
  </div>
  <h2>การจำแนกเสียง 3 คลาสบน ESP32-S3 (<code>sg-mlp24-esc50-v1</code>) + Closed-Loop Policy</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card blue">
        <h3>{ICO_MIC}สถาปัตยกรรม DSP + TinyML บน ESP32-S3</h3>
        <ul>
          <li><strong>อินพุตเสียง:</strong> เฟรมละ 1 วินาที @ 16 kHz mono PCM จาก <code>INMP441</code> I²S DMA</li>
          <li><strong>สกัดคุณลักษณะ (20 มิติ):</strong> 6 time/spectral features + 14 log-Goertzel bands (120–3600 Hz) + <code>StandardScaler</code></li>
          <li><strong>โครงข่าย MLP 2 ชั้น:</strong> <code>20 → 24 (ReLU) → 3 (Softmax)</code> ใช้พารามิเตอร์เพียง <strong>579 float32 (~2.3 KB)</strong></li>
          <li><strong>ผลประเมินจริง:</strong> เทรน 50% ESC-50 (Folds 1–3) + 50% synthetic ได้ <strong>71.9% Accuracy / 0.719 Macro-F1</strong> บน ESC-50 Fold 5</li>
        </ul>
      </div>
      <div class="card orange">
        <h3 style="color:#c2410c;">{ICO_BELL}Closed-Loop Policy Engine (M4)</h3>
        <ul>
          <li><strong><code>ambient</code> (ปกติ):</strong> ไฟเขียว ธง SG90 พักที่ <code>0°</code></li>
          <li><strong><code>snore</code> (≥0.70):</strong> บันทึกเป็น marker บนไทม์ไลน์ (cooldown 300 วิ, <em>ไม่ยกธงรบกวนคนนอน</em>)</li>
          <li><strong><code>talking_alarm</code> (≥20/30 วิ ที่ conf ≥0.80):</strong>
            <ul>
              <li>ยกธง <strong>SG90 → 70°</strong> ทันที (แม้เน็ตล่ม) + Buzzer 2× + ไฟส้มกระพริบ</li>
              <li>บันทึกเหตุการณ์ลง LittleFS + ยิงแจ้งเตือนเข้า <strong>Discord</strong> (cooldown 600 วิ)</li>
            </ul>
          </li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 9 / 14</span></div>
</section>

<!-- SLIDE 9: LIVE DEMO -->
<section class="slide dark">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">การสาธิตสด (LIVE DEMO — 2 นาที)</span></div>
    <span class="speaker">ผู้สาธิต: จิรณินท์ + ศรวัสย์ + ภัทรดนัย (6:45–8:45)</span>
  </div>
  <h2>แผนการสาธิตระบบจริงหน้าห้อง 5 ขั้นตอน</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card">
        <h3>ลำดับการสาธิตสด</h3>
        <ol style="font-size:12.5pt;line-height:1.6;">
          <li><strong>เซ็นเซอร์สด (M1/M3):</strong> โชว์ค่าจริง <code>AHT21 + ENS160</code> และสตรีม AI 1 Hz จาก <code>node-01</code></li>
          <li><strong>ปุ่ม Mute ISR (E2/M7):</strong> กด <code>KY-004</code> → ไฟแดงทันที + แดชบอร์ดขึ้น <code>MUTED</code></li>
          <li><strong>ยกธง SG90 (M2/M4):</strong> สั่งยกธงบน <code>GPIO 2</code> (<code>0°→70°</code>) + เสียง Buzzer + RGB LED</li>
          <li><strong>Cloud &amp; Discord (M5/M6):</strong> ยิงแจ้งเตือนเข้า Discord สด + โชว์กราฟ ThingSpeak TLS</li>
          <li><strong>3-Node Benchmark (II/E4):</strong> รัน <code>run_benchmark.py</code> โชว์ 3 โหนดพร้อมกัน + Dedup + Backlog Replay</li>
        </ol>
      </div>
      <div class="card">
        <h3>หน้าจอหลัก &amp; แผนสำรองออฟไลน์</h3>
        <ul>
          <li><strong>Embedded UI บน ESP32:</strong> <code>http://172.20.10.3/</code> และ <code>/3d</code></li>
          <li><strong>Next.js 3D Room UI:</strong> <code>http://localhost:3000/</code> และ <code>/devices</code></li>
          <li><strong>Zero-Internet Fallback:</strong> หากฮอตสปอตมีสัญญาณรบกวน สามารถเกาะ SoftAP <code>SleepGuardian-GW</code> → <code>http://192.168.4.1/</code> ระบบเซ็นเซอร์ 3D และ SG90 ทำงานต่อได้ 100%</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 10 / 14</span></div>
</section>

<!-- SLIDE 10: REAL DASHBOARD SCREENSHOTS -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill green">USER EXPERIENCE &amp; LIVE DASHBOARD (M5)</span></div>
    <span class="speaker">ผู้บรรยาย: นายศรวัสย์ ศรีสาคร / นายภัทรดนัย อัคราช</span>
  </div>
  <h2>ภาพหน้าจอจริง: แดชบอร์ดฝังตัวบน ESP32-S3 (:80) และ Hardware Healthcheck</h2>
  <div class="content">
    <div class="grid-2">
      <div class="photo-tile">
        <img src="assets/dash_embedded_live.jpg" style="height:3.65in;object-fit:cover;"/>
        <div class="cap"><strong>Embedded Overview SPA (<code>http://172.20.10.3/</code>)</strong><br/>แสดง Data Pipeline แบบเรียลไทม์, การจำแนกเสียง AI (Talking/alarm), กราฟ dBFS และปุ่มคุมธง SG90</div>
      </div>
      <div class="photo-tile">
        <img src="assets/dash_healthcheck.jpg" style="height:3.65in;object-fit:cover;object-position:top;"/>
        <div class="cap"><strong>Hardware Healthcheck (Box 1 + Box 2)</strong><br/>ตรวจสถานะทุกเซ็นเซอร์, ที่อยู่ I²C/GPIO จริง, คิว E4 และสถานะ ThingSpeak TLS / Discord HTTPS</div>
      </div>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · รองรับทั้ง ESP32 SPA (:80, /3d) และ Next.js 16 3D (:3000)</span><span>สไลด์ 11 / 14</span></div>
</section>

<!-- SLIDE 11: QUANTITATIVE METRICS + VISUAL CHARTS -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">IV. ผลการวัดประสิทธิภาพเชิงปริมาณ (REAL HARDWARE BENCHMARK)</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (8:45–9:40)</span>
  </div>
  <h2>กราฟผลทดสอบจริงบนบอร์ด Dual ESP32-S3: ความหน่วง ความน่าเชื่อถือ และความคุ้มค่า</h2>
  <div class="content">
    <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:0.2in;margin-bottom:0.14in;">
      <!-- Chart 1: Latency Distribution SVG -->
      <div class="card blue" style="padding:0.14in 0.16in;">
        <h3 style="font-size:12pt;margin-bottom:6px;">การกระจายตัวของค่าความหน่วงจริง (Min / p50 / p95 / Max)</h3>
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
          <!-- Row 1 -->
          <text x="160" y="28" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">GW Commit→ACK (n=71)</text>
          <rect x="168" y="16" width="5" height="16" rx="2" fill="#059669"/>
          <text x="180" y="28" font-size="9.5" font-weight="700" fill="#047857">p50 3.45 ms · p95 3.72 ms</text>
          <!-- Row 2 -->
          <text x="160" y="60" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">E4 Replay/pkt (n=20)</text>
          <rect x="168" y="48" width="12" height="16" rx="2" fill="#0284c7"/>
          <text x="187" y="60" font-size="9.5" font-weight="700" fill="#0369a1">p50 37.99 ms (20/20 ใน 1.98 วิ)</text>
          <!-- Row 3 -->
          <text x="160" y="92" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">3-Node RTT 20Hz (n=60)</text>
          <line x1="173" y1="88" x2="303" y2="88" stroke="#64748b" stroke-width="2.2"/>
          <rect x="178" y="80" width="53" height="16" rx="3" fill="#2563eb"/>
          <line x1="184" y1="80" x2="184" y2="96" stroke="#fff" stroke-width="2.2"/>
          <text x="311" y="92" font-size="9.2" font-weight="700" fill="#1e40af">p50 68.2 · p95 268.5 ms</text>
          <!-- Row 4 -->
          <text x="160" y="124" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">HTTP Dashboard (n=10)</text>
          <line x1="212" y1="120" x2="452" y2="120" stroke="#64748b" stroke-width="2.2"/>
          <rect x="226" y="112" width="76" height="16" rx="3" fill="#6366f1"/>
          <line x1="246" y1="112" x2="246" y2="128" stroke="#fff" stroke-width="2.2"/>
          <text x="310" y="110" font-size="9" font-weight="700" fill="#4338ca">p50 332.5 ms</text>
          <!-- Row 5 -->
          <text x="160" y="156" text-anchor="end" font-size="10" font-weight="700" fill="#1e293b">SG90 Cycle GPIO2 (n=4)</text>
          <rect x="328" y="144" width="128" height="16" rx="3" fill="#ea580c"/>
          <line x1="392" y1="144" x2="392" y2="160" stroke="#fff" stroke-width="2.5"/>
          <text x="174" y="156" font-size="9" font-weight="700" fill="#9a3412">mean 958.1 ms (รวม 600ms release)</text>
        </svg>
      </div>
      <!-- Chart 2: Reliability + Resource Donuts SVG -->
      <div class="card green" style="padding:0.14in 0.16in;">
        <h3 style="font-size:12pt;margin-bottom:6px;color:#047857;">อัตราความสำเร็จ E4/AI &amp; หน่วยความจำ ESP32-S3</h3>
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
          <!-- 3 Donuts -->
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
    <!-- Chart 3: Cost Comparison Horizontal Bar Strip -->
    <div class="card orange" style="padding:0.12in 0.18in;">
      <svg viewBox="0 0 920 112" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">
        <text x="0" y="14" font-size="11.5" font-weight="700" fill="#9a3412">เปรียบเทียบต้นทุนเทียบผลิตภัณฑ์เชิงพาณิชย์ (บาท)</text>
        <text x="192" y="38" text-anchor="end" font-size="10.5" font-weight="700" fill="#047857">SleepGuardian G31 (ของเรา)</text>
        <rect x="200" y="25" width="216" height="17" rx="4" fill="#059669"/>
        <text x="424" y="38" font-size="10" font-weight="700" fill="#047857">~฿2,400 — ครบทั้ง eCO₂/TVOC + On-MCU Audio AI + ธง SG90 ออฟไลน์ + Privacy</text>

        <text x="192" y="62" text-anchor="end" font-size="10" fill="#334155">Qingping / Eve Room</text>
        <rect x="200" y="50" width="288" height="15" rx="4" fill="#94a3b8"/>
        <text x="496" y="61" font-size="9.5" fill="#475569">~฿2,600–3,800 (วัดเฉพาะอากาศ ไม่มี Audio AI หรือแอคชูเอเตอร์)</text>

        <text x="192" y="86" text-anchor="end" font-size="10" fill="#334155">Amazon Halo Rise</text>
        <rect x="200" y="74" width="450" height="15" rx="4" fill="#64748b"/>
        <text x="658" y="85" font-size="9.5" fill="#475569">~฿5,000 (พึ่ง Cloud / ไม่วัด CO₂)</text>

        <text x="192" y="108" text-anchor="end" font-size="10" fill="#334155">Withings Sleep Analyzer</text>
        <rect x="200" y="96" width="495" height="15" rx="4" fill="#475569"/>
        <text x="703" y="107" font-size="9.5" fill="#475569">~฿5,500 (ระบบปิด / ไม่วัดอากาศ)</text>
      </svg>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · ข้อมูลดิบจาก docs/metrics/benchmark_results.json</span><span>สไลด์ 12 / 14</span></div>
</section>

<!-- SLIDE 12: TEAMWORK GALLERY -->
<section class="slide">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill green">การทำงานร่วมกันของทีม G31 (HARDWARE &amp; TEAMWORK)</span></div>
    <span class="speaker">ทีม G31 (putterlovemom2)</span>
  </div>
  <h2>เบื้องหลังการทำงานจริง: วางแผน ต่อวงจร พัฒนา AI และทดสอบบอร์ดคู่</h2>
  <div class="content">
    <div class="grid-4">
      <div class="photo-tile"><img src="assets/team_pm_planning.jpg" style="height:3.45in;"/><div class="cap"><strong>วางแผน &amp; บริหารโครงการ</strong><br/>จัดลำดับ priority และแผนทดสอบ</div></div>
      <div class="photo-tile"><img src="assets/team_hardware_wiring.jpg" style="height:3.45in;"/><div class="cap"><strong>ประกอบวงจร Sensor Node</strong><br/>ต่อวงจร ESP32-S3 และเซ็นเซอร์</div></div>
      <div class="photo-tile"><img src="assets/team_firmware_session.jpg" style="height:3.45in;"/><div class="cap"><strong>พัฒนาเฟิร์มแวร์ &amp; โมเดล AI</strong><br/>ดีบักโค้ดและเตรียมชุด SG90</div></div>
      <div class="photo-tile"><img src="assets/team_bench_integration.jpg" style="height:3.45in;"/><div class="cap"><strong>ทดสอบบูรณาการบอร์ดคู่</strong><br/>วัดไฟมัลติมิเตอร์และกล่อง 3D</div></div>
    </div>
  </div>
  <div class="footer"><span>SleepGuardian G31 · CEDT Embedded Systems 2026</span><span>สไลด์ 13 / 14</span></div>
</section>

<!-- SLIDE 13: CONCLUSION -->
<section class="slide dark">
  <div class="top-bar">
    <div class="brand-left">{LOGO_SM}<span class="pill">บทเรียนทางวิศวกรรมและสรุปผล</span></div>
    <span class="speaker">ผู้บรรยาย: นายภัทรดนัย อัคราช (9:40–10:00)</span>
  </div>
  <h2>ปัญหาหน้างานที่แก้สำเร็จ &amp; บทสรุปความสำเร็จของทีม G31</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card">
        <h3>{ICO_WRENCH}ปัญหาฮาร์ดแวร์จริงที่เราแก้ไขได้</h3>
        <ul>
          <li><strong>ESP32-S3 Wire Error 263:</strong> เปลี่ยน <code>endTransmission(false)</code> → <code>true</code> บน Board 1 ทำให้บัส I²C เหลือ 0 errors</li>
          <li><strong>Stuck-LOW I²C Bus:</strong> เพิ่ม GPIO idle check + 9-clock recovery และย้าย SG90 ไป <code>GPIO 2</code> (Timer 3 แยกจาก RGB LED)</li>
          <li><strong>HTTP Coalescing:</strong> รวม API เป็น <code>/api/dashboard</code> จุดเดียว ลดปัญหา ESP32 WebServer ดรอปการเชื่อมต่อ</li>
        </ul>
      </div>
      <div class="card">
        <h3>{ICO_SHIELD}สรุปความครบถ้วนตามเกณฑ์</h3>
        <ul>
          <li>ผ่านครบ <strong>M1–M8</strong> และ Embedded Depth <strong>10/10 (E1, E2, E4, E5, E7 + E8)</strong></li>
          <li>พิสูจน์แล้วว่า <strong>Dual ESP32-S3 ไร้ Docker</strong> รัน Edge AI + MQTT Broker + Web/3D UI + TLS Cloud ได้สมบูรณ์</li>
          <li><strong>GitHub:</strong> <code>github.com/fifaak/embed_finalproj</code> (ปลอดรหัสผ่าน 100%)</li>
        </ul>
        <div style="display:flex;align-items:center;gap:12px;margin-top:14px;">
          {LOGO_SM}
          <span style="font-size:16pt;font-weight:700;color:#60a5fa;">ขอบคุณครับ — พร้อมรับคำถาม Q&amp;A ครับ!</span>
        </div>
      </div>
    </div>
  </div>
  <div class="footer"><span>กลุ่ม G31 (putterlovemom2) · ภาควิชาวิศวกรรมคอมพิวเตอร์ จุฬาลงกรณ์มหาวิทยาลัย</span><span>สไลด์ 14 / 14</span></div>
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
