#!/usr/bin/env python3
"""
Builds 12-slide 16:9 widescreen presentation PDF (G31_SleepGuardian_Slides.pdf)
with full Thai + English typography and embedded architecture diagram.
"""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_PATH = os.path.join(ROOT, "docs", "G31_SleepGuardian_Slides.html")
PDF_PATH = os.path.join(ROOT, "docs", "G31_SleepGuardian_Slides.pdf")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

SLIDES_HTML = """<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8"/>
<title>SleepGuardian G31 — Final Presentation</title>
<style>
  @page {
    size: 13.333in 7.5in;
    margin: 0;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: 'Sukhumvit Set', 'Thonburi', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
    color: #0f172a;
    background: #0f172a;
  }
  .slide {
    width: 13.333in;
    height: 7.5in;
    page-break-after: always;
    position: relative;
    overflow: hidden;
    background: #f8fafc;
    display: flex;
    flex-direction: column;
    padding: 0.48in 0.6in 0.42in 0.6in;
  }
  .slide.dark {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #0f172a 100%);
    color: #f8fafc;
  }
  .top-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.22in;
    border-bottom: 2px solid #e2e8f0;
    padding-bottom: 0.1in;
  }
  .slide.dark .top-bar { border-bottom-color: #334155; }
  .pill {
    display: inline-block;
    background: #dbeafe;
    color: #1e40af;
    font-weight: 700;
    font-size: 11pt;
    padding: 4px 12px;
    border-radius: 999px;
  }
  .pill.green { background: #dcfce7; color: #065f46; }
  .pill.orange { background: #ffedd5; color: #9a3412; }
  .pill.indigo { background: #e0e7ff; color: #3730a3; }
  .slide.dark .pill { background: #1d4ed8; color: #fff; }
  .speaker {
    font-size: 11pt;
    color: #475569;
    font-weight: 600;
  }
  .slide.dark .speaker { color: #94a3b8; }
  h1 {
    font-size: 36pt;
    line-height: 1.15;
    margin: 0.12in 0 0.16in 0;
  }
  h2 {
    font-size: 24pt;
    line-height: 1.2;
    margin: 0 0 0.18in 0;
    color: #0f172a;
  }
  .slide.dark h2 { color: #f8fafc; }
  h3 {
    font-size: 14.5pt;
    margin: 0 0 8px 0;
    color: #1e3a8a;
  }
  .content { flex: 1; display: flex; flex-direction: column; justify-content: center; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 0.28in; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.22in; }
  .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.18in; }
  .card {
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 12px;
    padding: 0.22in;
  }
  .card.blue { border-top: 4px solid #1d4ed8; }
  .card.green { border-top: 4px solid #047857; }
  .card.orange { border-top: 4px solid #c2410c; }
  .card.indigo { border-top: 4px solid #4f46e5; }
  .slide.dark .card {
    background: rgba(30, 41, 59, 0.85);
    border-color: #334155;
    color: #f1f5f9;
  }
  .slide.dark .card h3 { color: #93c5fd; }
  ul { margin: 0; padding-left: 20px; font-size: 13pt; line-height: 1.5; }
  li { margin-bottom: 6px; }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 11.5pt;
    background: #fff;
    border-radius: 8px;
    overflow: hidden;
  }
  th { background: #1e293b; color: #fff; padding: 8px 10px; text-align: left; }
  td { border: 1px solid #cbd5e1; padding: 7px 10px; vertical-align: top; }
  tbody tr:nth-child(even) { background: #f1f5f9; }
  .kpi-num { font-size: 28pt; font-weight: 800; color: #1d4ed8; line-height: 1.1; }
  .kpi-num.green { color: #047857; }
  .kpi-num.orange { color: #c2410c; }
  .kpi-num.indigo { color: #4f46e5; }
  .slide.dark .kpi-num { color: #60a5fa; }
  .kpi-sub { font-size: 10.5pt; color: #475569; margin-top: 5px; }
  .slide.dark .kpi-sub { color: #cbd5e1; }
  code {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    background: #e2e8f0;
    color: #0f172a;
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 10.5pt;
  }
  .slide.dark code { background: #334155; color: #e2e8f0; }
  .photo-tile {
    background: #fff;
    border: 1.5px solid #cbd5e1;
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }
  .photo-tile img {
    width: 100%;
    height: 3.45in;
    object-fit: cover;
    display: block;
  }
  .photo-tile .cap {
    padding: 0.1in 0.12in;
    font-size: 10.5pt;
    color: #1e293b;
    line-height: 1.35;
  }
  .footer {
    display: flex;
    justify-content: space-between;
    font-size: 9.5pt;
    color: #64748b;
    margin-top: 0.14in;
    border-top: 1px solid #e2e8f0;
    padding-top: 0.08in;
  }
  .slide.dark .footer { border-top-color: #334155; color: #94a3b8; }
</style>
</head>
<body>

<!-- SLIDE 1: COVER -->
<section class="slide dark">
  <div class="top-bar">
    <span class="pill">CEDT EMBEDDED SYSTEMS FINAL PROJECT 2026</span>
    <span class="speaker">Team G31 (putterlovemom2) · Chulalongkorn University</span>
  </div>
  <div class="content">
    <h1>SleepGuardian</h1>
    <p style="font-size:18pt;color:#cbd5e1;margin:0 0 0.28in 0;max-width:10.5in;">
      ระบบติดตามสภาพแวดล้อมการนอนในหอพักแบบเน้นความเป็นส่วนตัวด้วย Edge AI<br/>
      <span style="color:#93c5fd;font-size:15pt;">Dual ESP32-S3 Zero-Docker Architecture · On-MCU Audio AI · Offline Closed-Loop Actuation</span>
    </p>
    <div class="grid-4" style="margin-bottom:0.25in;">
      <div class="card"><div class="kpi-num">3.45 ms</div><div class="kpi-sub">Gateway Commit-to-ACK p50 (E4)</div></div>
      <div class="card"><div class="kpi-num" style="color:#34d399;">0.0% Loss</div><div class="kpi-sub">3 Concurrent Nodes (60/60 ACKs)</div></div>
      <div class="card"><div class="kpi-num" style="color:#fb923c;">71.9% F1</div><div class="kpi-sub">On-MCU MLP AI (579 params, E7)</div></div>
      <div class="card"><div class="kpi-num" style="color:#a5b4fc;">10 / 10</div><div class="kpi-sub">Embedded Depth (E1, E2, E4, E5, E7+E8)</div></div>
    </div>
    <div class="grid-4" style="font-size:10.5pt;color:#e2e8f0;">
      <div><strong>6833211521</strong><br/>นายภัทรดนัย อัคราช<br/><span style="color:#94a3b8;">PM &amp; Test Lead</span></div>
      <div><strong>6833028021</strong><br/>นายจิรณินท์ พิริยะวัฒน์<br/><span style="color:#94a3b8;">HW Assembly &amp; Wiring</span></div>
      <div><strong>6833072621</strong><br/>นายณภัทร ศรวิชัย<br/><span style="color:#94a3b8;">Architect, Circuit &amp; ML</span></div>
      <div><strong>6833249421</strong><br/>นายศรวัสย์ ศรีสาคร<br/><span style="color:#94a3b8;">Enclosure &amp; 3D Model</span></div>
    </div>
  </div>
  <div class="footer">
    <span>GitHub: https://github.com/fifaak/embed_finalproj</span>
    <span>Slide 1 / 13 · 0:00</span>
  </div>
</section>

<!-- SLIDE 2: PROBLEM & PRIVACY SCOPE -->
<section class="slide">
  <div class="top-bar">
    <span class="pill">I. PROBLEM DEFINITION &amp; SCOPE</span>
    <span class="speaker">Speaker: นายภัทรดนัย อัคราช (0:00–1:15)</span>
  </div>
  <h2>ทำไมต้อง SleepGuardian? ปัญหาหอพักที่อุปกรณ์ทั่วไปยังตอบไม่ครบ</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card blue">
        <h3>Pain Points ของนิสิตในหอพัก</h3>
        <ul>
          <li><strong>อากาศอับ / CO₂ สูง</strong> ในห้องแอร์ปิดทึบ ทำให้นอนไม่เต็มอิ่ม ตื่นมามึนหัว</li>
          <li><strong>เสียงรบกวน &amp; นาฬิกาปลุกค้าง</strong> (กรน, คุยเสียงดัง, นาฬิกาปลุกไม่มีคนปิด) ไม่มีไทม์ไลน์ย้อนดูร่วมกับสภาพห้อง</li>
          <li><strong>อุปกรณ์ในตลาดแยกส่วนและแพง:</strong> Air Monitor ไม่มี Audio AI/Actuator ส่วน Sleep Tracker (฿5,000+) ต้องพึ่ง Cloud และไม่วัด CO₂</li>
        </ul>
      </div>
      <div class="card green">
        <h3>ขอบเขต &amp; Privacy-by-Design (M7)</h3>
        <ul>
          <li><strong>Non-Medical Scope:</strong> เฝ้าระวังสภาพห้อง + แยกเสียงรบกวน 3 คลาส (<code>snore</code>, <code>talking_alarm</code>, <code>ambient</code>) ไม่วินิจฉัยโรค</li>
          <li><strong>Raw Audio Never Leaves RAM:</strong> ประมวลผลบน ESP32-S3 เสร็จแล้วล้าง buffer ด้วย <code>memset</code> ทันที และ Gateway ปฏิเสธ payload ที่มีเสียงดิบ</li>
          <li><strong>Physical Hardware Mute (E2):</strong> ปุ่ม <code>KY-004</code> (GPIO 15 ISR) ตัดไมค์ I²S ทันทีใน &lt;1 ms</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 2 / 13</span>
  </div>
</section>

<!-- SLIDE 3: ARCHITECTURE & DATA FLOW -->
<section class="slide">
  <div class="top-bar">
    <span class="pill indigo">II. SYSTEM ARCHITECTURE &amp; DATA FLOW</span>
    <span class="speaker">Speaker: นายณภัทร ศรวิชัย (1:15–2:05)</span>
  </div>
  <h2>Dual ESP32-S3 Zero-Docker Architecture (Node → Gateway → Cloud)</h2>
  <div class="content">
    <svg viewBox="0 0 920 330" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;">
      <defs>
        <marker id="sArr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#334155"/></marker>
        <marker id="sBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#1d4ed8"/></marker>
        <marker id="sGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#047857"/></marker>
        <marker id="sOrange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#c2410c"/></marker>
      </defs>
      <rect x="10" y="10" width="260" height="215" rx="12" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
      <rect x="10" y="10" width="260" height="34" rx="12" fill="#1d4ed8"/><rect x="10" y="30" width="260" height="14" fill="#1d4ed8"/>
      <text x="140" y="32" text-anchor="middle" fill="#fff" font-size="13" font-weight="700">BOARD 1: SENSOR NODE (ESP32-S3)</text>
      <text x="24" y="64" font-size="11.5" font-weight="700" fill="#0f172a">• INMP441 I²S → MLP Audio AI (E7)</text>
      <text x="24" y="84" font-size="11.5" fill="#0f172a">• MPU-6050 (0x69) + MAX30102 (0x57)</text>
      <text x="24" y="104" font-size="11.5" fill="#0f172a">• DS3231 RTC (0x68) + AT24C32 (0x56)</text>
      <text x="24" y="124" font-size="11.5" fill="#0f172a">• KY-004 Mute ISR (GPIO15) + RGB LED</text>
      <text x="24" y="144" font-size="11.5" fill="#0f172a">• HLK-LD2410C mmWave (UART opt.)</text>
      <rect x="22" y="160" width="236" height="50" rx="8" fill="#dbeafe" stroke="#93c5fd"/>
      <text x="140" y="180" text-anchor="middle" font-size="11" font-weight="700" fill="#1e3a8a">5 FreeRTOS Tasks (Core 0/1) [E1]</text>
      <text x="140" y="198" text-anchor="middle" font-size="10.5" fill="#1e40af">600-Slot PSRAM Ring (10 min offline)</text>

      <line x1="272" y1="82" x2="364" y2="82" stroke="#1d4ed8" stroke-width="2.5" marker-end="url(#sBlue)"/>
      <text x="318" y="66" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1d4ed8">SoftAP Wi-Fi</text>
      <text x="318" y="78" text-anchor="middle" font-size="9.5" fill="#334155">MQTT :1883 (1 Hz)</text>
      <line x1="366" y1="122" x2="274" y2="122" stroke="#047857" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#sGreen)"/>
      <text x="320" y="140" text-anchor="middle" font-size="10" font-weight="700" fill="#047857">Commit-before-ACK</text>
      <text x="320" y="153" text-anchor="middle" font-size="9.5" fill="#475569">p50 = 3.45 ms (E4)</text>

      <rect x="368" y="10" width="276" height="215" rx="12" fill="#f0fdf4" stroke="#047857" stroke-width="2"/>
      <rect x="368" y="10" width="276" height="34" rx="12" fill="#047857"/><rect x="368" y="30" width="276" height="14" fill="#047857"/>
      <text x="506" y="32" text-anchor="middle" fill="#fff" font-size="13" font-weight="700">BOARD 2: GATEWAY (ESP32-S3)</text>
      <text x="382" y="64" font-size="11.5" font-weight="700" fill="#0f172a">• WIFI_AP_STA + PicoMQTT (:1883)</text>
      <text x="382" y="84" font-size="11.5" fill="#065f46" font-weight="700">• I²C (8/9): AHT21 (0x38) + ENS160 (0x53)</text>
      <text x="382" y="104" font-size="11.5" fill="#0f172a">• 64-bit Dedup Bitmap + Node Allowlist</text>
      <text x="382" y="124" font-size="11.5" fill="#0f172a">• Policy Engine (20/30s alarm → Flag)</text>
      <text x="382" y="144" font-size="11.5" fill="#0f172a">• LittleFS /events.json + PSRAM Store</text>
      <rect x="380" y="160" width="252" height="50" rx="8" fill="#dcfce7" stroke="#86efac"/>
      <text x="506" y="180" text-anchor="middle" font-size="11" font-weight="700" fill="#065f46">Embedded Web + 3D SPA (:80)</text>
      <text x="506" y="198" text-anchor="middle" font-size="10.5" fill="#047857">Zero Docker · 8,196 KB Free Heap</text>

      <line x1="646" y1="68" x2="714" y2="68" stroke="#334155" stroke-width="2" marker-end="url(#sArr)"/>
      <text x="680" y="56" text-anchor="middle" font-size="9.5" font-weight="700">TLS :8883</text>
      <line x1="646" y1="158" x2="714" y2="158" stroke="#334155" stroke-width="2" marker-end="url(#sArr)"/>
      <text x="680" y="146" text-anchor="middle" font-size="9.5" font-weight="700">HTTPS :443</text>

      <rect x="718" y="20" width="190" height="84" rx="10" fill="#ffffff" stroke="#475569" stroke-width="1.8"/>
      <text x="813" y="46" text-anchor="middle" font-size="12.5" font-weight="700" fill="#0f172a">ThingSpeak Cloud (M5)</text>
      <text x="813" y="66" text-anchor="middle" font-size="10.5" fill="#475569">DigiCert Root G2 CA (E5)</text>
      <text x="813" y="84" text-anchor="middle" font-size="10" fill="#047857" font-weight="700">20 s Cadence · Raw Telemetry</text>

      <rect x="718" y="118" width="190" height="84" rx="10" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.8"/>
      <text x="813" y="144" text-anchor="middle" font-size="12.5" font-weight="700" fill="#312e81">Discord Bot API (M6)</text>
      <text x="813" y="164" text-anchor="middle" font-size="10.5" fill="#4338ca">GlobalSign Root CA (E5)</text>
      <text x="813" y="182" text-anchor="middle" font-size="10" fill="#4338ca" font-weight="700">Instant Alert + 600s Cooldown</text>

      <line x1="450" y1="227" x2="450" y2="255" stroke="#c2410c" stroke-width="2.5" marker-end="url(#sOrange)"/>
      <rect x="190" y="258" width="375" height="62" rx="10" fill="#fff7ed" stroke="#c2410c" stroke-width="2"/>
      <text x="377" y="281" text-anchor="middle" font-size="12" font-weight="700" fill="#9a3412">LOCAL CLOSED-LOOP ACTUATOR (WORKS OFFLINE)</text>
      <text x="377" y="302" text-anchor="middle" font-size="11" fill="#0f172a">SG90 Flag: GPIO 2 (0°↔70°, 600ms release) · Buzzer (GPIO 1) · RGB (4/5/6)</text>

      <line x1="570" y1="227" x2="660" y2="256" stroke="#334155" stroke-width="2" marker-end="url(#sArr)"/>
      <rect x="588" y="258" width="320" height="62" rx="10" fill="#ffffff" stroke="#0f172a" stroke-width="1.8"/>
      <text x="748" y="281" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">DUAL LIVE DASHBOARDS (M5)</text>
      <text x="748" y="302" text-anchor="middle" font-size="10.5" fill="#334155">ESP32 SPA (:80 &amp; /3d) + Next.js 16 3D UI (:3000)</text>
    </svg>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 3 / 13</span>
  </div>
</section>

<!-- SLIDE 4: PROPOSAL TO FINAL EVOLUTION -->
<section class="slide">
  <div class="top-bar">
    <span class="pill">ENGINEERING EVOLUTION (SECTION 4.4)</span>
    <span class="speaker">Speaker: นายณภัทร ศรวิชัย (2:05–2:45)</span>
  </div>
  <h2>การปรับปรุงฮาร์ดแวร์จาก Proposal สู่ระบบจริง (ลดต้นทุน &amp; เพิ่มความเสถียร)</h2>
  <div class="content">
    <table>
      <thead>
        <tr><th>ส่วนประกอบ</th><th>Proposal เดิม</th><th>ระบบจริงที่ใช้งาน (Final)</th><th>เหตุผลทางวิศวกรรม</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>Gateway Compute</strong></td><td>Raspberry Pi 5 + Docker + SQLite</td><td><strong>ESP32-S3 #2 (Standalone)</strong> + PicoMQTT + LittleFS</td><td>ลดต้นทุน ~฿3,000, บูตเร็ว &lt;3 วิ, ไร้ปัญหา Docker/OS, รัน SoftAP+STA+Web ในชิปเดียว</td></tr>
        <tr><td><strong>Gateway Sensors</strong></td><td>BME280 + SCD41 + BH1750</td><td><strong>ENS160 (0x53) + AHT21 (0x38)</strong> (+ BH1750 ready)</td><td>ได้ครบ Temp, RH, eCO₂, TVOC, AQI ในโมดูลกะทัดรัดพร้อม T/RH compensation ในตัว</td></tr>
        <tr><td><strong>SG90 Servo Drive</strong></td><td>PCA9685 I²C (0x40)</td><td><strong>Direct LEDC PWM บน GPIO 2</strong> (Timer 3, 50 Hz) + 5 V rail</td><td>PCA9685 ดึง SDA ลง LOW ค้าง — ย้ายขับตรงผ่าน Timer 3 ทำให้ I²C + Servo นิ่ง 100%</td></tr>
        <tr><td><strong>Notification (M6)</strong></td><td>Telegram Bot API</td><td><strong>Discord Bot REST API</strong> (CA-verified HTTPS :443)</td><td>แจ้งเตือนเข้าห้องทีมได้ทันที ตรวจเช็กหลักฐานง่าย ใช้ GlobalSign Root CA</td></tr>
      </tbody>
    </table>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 4 / 13</span>
  </div>
</section>

<!-- SLIDE 5: HARDWARE & PINOUT -->
<section class="slide">
  <div class="top-bar">
    <span class="pill green">III. HARDWARE INTEGRATION (M1, M2, M7)</span>
    <span class="speaker">Speaker: นายจิรณินท์ พิริยะวัฒน์ (2:45–4:00)</span>
  </div>
  <h2>การต่อวงจรจริง: 6+ เซ็นเซอร์บน 2 บอร์ด + แอคชูเอเตอร์ SG90 แยกไฟ 5 V</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card blue">
        <h3>Board 1 — Sensor Node (ESP32-S3 #1)</h3>
        <ul>
          <li><strong>INMP441 (I²S):</strong> <code>SCK=6, WS=4, SD=5</code> — ไมค์ 16 kHz สำหรับ AI</li>
          <li><strong>I²C Bus (<code>SDA=2, SCL=1</code>):</strong>
            <ul>
              <li><code>MPU-6050</code> (<code>0x69</code>, AD0→3.3V) — การขยับตัวบนเตียง</li>
              <li><code>MAX30102</code> (<code>0x57</code>, PartID <code>0x15</code>) — PPG</li>
              <li><code>DS3231</code> (<code>0x68</code>) + <code>AT24C32</code> (<code>0x56</code>) — นาฬิกา RTC</li>
            </ul>
          </li>
          <li><strong>KY-004 Mute ISR:</strong> <code>GPIO 15</code> (FALLING) + <strong>KY-016 RGB:</strong> <code>11/12/13</code></li>
          <li><strong>HLK-LD2410C (Optional):</strong> UART <code>RX=18, TX=21, OUT=10</code></li>
        </ul>
      </div>
      <div class="card green">
        <h3>Board 2 — Standalone Gateway (ESP32-S3 #2)</h3>
        <ul>
          <li><strong>I²C Bus (<code>SDA=8, SCL=9</code>):</strong>
            <ul>
              <li><code>AHT21</code> (<code>0x38</code>) — อ่านจริง <strong>25.75 °C · 68.6% RH</strong></li>
              <li><code>ENS160</code> (<code>0x53</code>) — อ่านจริง <strong>517 ppm eCO₂ · 81 ppb TVOC · AQI 2</strong></li>
            </ul>
          </li>
          <li><strong>SG90 Alert Flag (M2):</strong> <code>GPIO 2</code> (LEDC Ch 6, Timer 3, 50 Hz) + ไฟ <strong>5 V แยก</strong> จากแจ็ค DC 9 V กันไฟตก</li>
          <li><strong>Local Alerts:</strong> Active Buzzer <code>GPIO 1</code> (2.4 kHz) + RGB LED <code>GPIO 4/5/6</code></li>
          <li><strong>Safety (M7):</strong> 3.3 V / 5 V DC ล้วน (ไร้ไฟบ้าน 220 V) + จำกัดมุม <code>0°–70°</code> + ตัด PWM หลัง 600 ms</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 5 / 13</span>
  </div>
</section>

<!-- SLIDE 6: ENCLOSURE & 3D MODEL -->
<section class="slide">
  <div class="top-bar">
    <span class="pill orange">MECHANICAL DESIGN &amp; 3D VISUALIZATION</span>
    <span class="speaker">Speaker: นายศรวัสย์ ศรีสาคร (4:00–5:15)</span>
  </div>
  <h2>การออกแบบกล่อง 3D (Enclosure) และ Digital Twin แบบเรียลไทม์</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card orange">
        <h3>การออกแบบกล่องใช้งานจริง (2 กล่องแยกบทบาท)</h3>
        <ul>
          <li><strong>Box 1 (Bedside Node):</strong> วางข้างเตียงเงียบสนิท มีช่องรับเสียงตรงไมค์ <code>INMP441</code> และช่องกดปุ่ม <strong>Hardware Mute</strong> ใกล้มือ</li>
          <li><strong>Box 2 (Desk Gateway):</strong> มีช่องระบายอากาศให้ <code>ENS160+AHT21</code> อ่านค่าอากาศจริงไม่สะสมความร้อน, ช่องเสียบ USB-C / 9V DC ครบ และช่องฝาบนสำหรับก้านธง <strong>SG90 (0°–70°)</strong></li>
          <li><strong>Maintainability:</strong> ออกแบบให้เปิดฝาตรวจเช็ก/ซ่อมสายหน้างานและเคลื่อนย้ายไปพรีเซนต์ได้ปลอดภัย</li>
        </ul>
      </div>
      <div class="card indigo">
        <h3>Interactive 3D Model &amp; Dual Dashboard (M5)</h3>
        <ul>
          <li><strong>Built-in 3D Explorer (<code>/3d</code>):</strong> บีบอัด gzip เหลือ <strong>26.9 KB</strong> เสิร์ฟตรงจากแฟลชของ ESP32-S3! รองรับ Exploded View, อนิเมชัน Data Flow และธง SG90 ซิงก์ค่าจริงทุก 2.5 วิ</li>
          <li><strong>Next.js 16 + Three.js Room UI (<code>:3000</code>):</strong> แสดงห้องจำลอง 3 มิติพร้อมสี CO₂/อุณหภูมิตามค่าจริง, การ์ด Healthcheck ครบทั้ง Box 1 &amp; Box 2 และควบคุมธง SG90/Buzzer ได้ทันที</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 6 / 13</span>
  </div>
</section>

<!-- SLIDE 7: EMBEDDED ENGINEERING DEPTH (E1-E8) -->
<section class="slide">
  <div class="top-bar">
    <span class="pill indigo">II′. EMBEDDED ENGINEERING DEPTH (10 / 10 PTS)</span>
    <span class="speaker">Speaker: นายณภัทร ศรวิชัย (5:15–6:00)</span>
  </div>
  <h2>Embedded Depth ครบ 5+1 รายการ (E1, E2, E4, E5, E7 + E8 Backup)</h2>
  <div class="content">
    <div class="grid-3">
      <div class="card blue">
        <h3>E1 · FreeRTOS (5+2 Tasks)</h3>
        <p style="font-size:11.5pt;margin:0;">แยก Core 1 สำหรับ <code>audio</code> (P5) เพื่อไม่ให้ Wi-Fi กระตุก I²S; Core 0 รัน <code>control</code> (P6), <code>motion</code> (P4), <code>packer</code> (P3), <code>net</code> (P2) สื่อสารผ่าน Queues/Mutexes</p>
      </div>
      <div class="card green">
        <h3>E2 · Interrupt-Driven I/O</h3>
        <p style="font-size:11.5pt;margin:0;"><code>KY-004</code> บน <code>GPIO 15</code> ใช้ <code>IRAM_ATTR muteIsr</code> (debounce 200 ms) เรียกเฉพาะ <code>vTaskNotifyGiveFromISR()</code> ไม่มี blocking I/O ใน ISR</p>
      </div>
      <div class="card orange">
        <h3>E4 · Reliable Comms</h3>
        <p style="font-size:11.5pt;margin:0;">PSRAM Ring 600 ช่อง (10 นาที) + Commit-before-ACK + 64-bit sliding dedup bitmap + LittleFS <code>/events.json</code> + 48-slot cloud outbox</p>
      </div>
      <div class="card indigo">
        <h3>E5 · Security &amp; TLS</h3>
        <p style="font-size:11.5pt;margin:0;">TLS 1.2+ Root CA pinning (DigiCert G2 / GlobalSign), node allowlist, ปฏิเสธ raw audio payload, และ 0 secrets ใน Git</p>
      </div>
      <div class="card blue">
        <h3>E7 · On-Device MCU AI</h3>
        <p style="font-size:11.5pt;margin:0;">โมเดล MLP <code>sg-mlp24-esc50-v1</code> รันบน ESP32-S3 Core 1 โดยตรง ไม่พึ่ง Pi หรือ Cloud เชื่อม Closed-Loop Policy ไปยกธง SG90</p>
      </div>
      <div class="card green">
        <h3>E8 · Bare-Wire I²C Drivers</h3>
        <p style="font-size:11.5pt;margin:0;">เขียน register-level driver เองสำหรับ MPU-6050, MAX30102, DS3231, AHT21, ENS160 พร้อม pre-boot bus idle check + 9-clock recovery</p>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 7 / 13</span>
  </div>
</section>

<!-- SLIDE 8: ON-DEVICE AI PIPELINE -->
<section class="slide">
  <div class="top-bar">
    <span class="pill blue">E7 &amp; M4 · ON-MCU AUDIO AI &amp; CLOSED-LOOP POLICY</span>
    <span class="speaker">Speaker: นายณภัทร ศรวิชัย (6:00–6:45)</span>
  </div>
  <h2>On-Device 3-Class Audio Classifier (<code>sg-mlp24-esc50-v1</code>)</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card blue">
        <h3>DSP + TinyML Architecture บน ESP32-S3</h3>
        <ul>
          <li><strong>Input:</strong> 1 วินาที @ 16 kHz mono PCM (<code>INMP441</code> I²S DMA)</li>
          <li><strong>Feature Extraction (20-D):</strong> 6 time/spectral features + 14 log-Goertzel filterbank bands (120–3600 Hz) + <code>StandardScaler</code></li>
          <li><strong>Neural Network:</strong> Dense <code>20 → 24 (ReLU) → 3 (Softmax)</code> = เพียง <strong>579 float32 parameters (~2.3 KB)</strong></li>
          <li><strong>Dataset &amp; Accuracy:</strong> เทรน 50% Real ESC-50 (Folds 1–3) + 50% synthetic → <strong>71.9% Accuracy / 0.719 Macro-F1</strong> บน ESC-50 Fold 5</li>
        </ul>
      </div>
      <div class="card orange">
        <h3>Closed-Loop Policy Engine (M4)</h3>
        <ul>
          <li><strong><code>ambient</code>:</strong> สถานะปกติ ไฟเขียว ธงพักที่ <code>0°</code></li>
          <li><strong><code>snore</code> (≥0.70):</strong> บันทึกเป็น marker บนไทม์ไลน์เท่านั้น (cooldown 300 s, <em>ไม่ยกธงรบกวน</em>)</li>
          <li><strong><code>talking_alarm</code> (≥20/30 วิ @ conf ≥0.80):</strong>
            <ul>
              <li>ยกธง <strong>SG90 → 70°</strong> ทันที (แม้เน็ตล่ม) + Buzzer 2× + ไฟส้มกระพริบ</li>
              <li>บันทึก event ลง LittleFS + ส่งแจ้งเตือนเข้า <strong>Discord</strong> (cooldown 600 s)</li>
            </ul>
          </li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 8 / 13</span>
  </div>
</section>

<!-- SLIDE 9: LIVE DEMO PLAN -->
<section class="slide dark">
  <div class="top-bar">
    <span class="pill">LIVE DEMONSTRATION (2 MINUTES)</span>
    <span class="speaker">Speakers: จิรณินท์ + ศรวัสย์ + ภัทรดนัย (6:45–8:45)</span>
  </div>
  <h2>แผนการสาธิตสด (Live Demo Sequence)</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card">
        <h3>ขั้นตอนสาธิต 5 จุดหลัก</h3>
        <ol style="font-size:13pt;line-height:1.65;margin:0;padding-left:22px;">
          <li><strong>Live Telemetry (M1/M3):</strong> โชว์ค่าจริง <code>AHT21 + ENS160</code> และสตรีม AI 1 Hz จาก <code>node-01</code> บน Dashboard</li>
          <li><strong>Hardware Mute ISR (E2/M7):</strong> กดปุ่ม <code>KY-004</code> → LED แดงทันที + Dashboard ขึ้น <code>MUTED</code></li>
          <li><strong>Physical Actuator (M2/M4):</strong> สั่งยกธง <strong>SG90 บน GPIO 2</strong> (<code>0°→70°</code>) + Buzzer + RGB LED</li>
          <li><strong>Cloud &amp; Discord (M5/M6/E5):</strong> ยิงแจ้งเตือนเข้า Discord สด + โชว์กราฟ ThingSpeak TLS</li>
          <li><strong>3-Node Scalability (II/E4):</strong> รัน <code>run_benchmark.py</code> โชว์ 3 Nodes พร้อมกัน + Dedup + Backlog Replay</li>
        </ol>
      </div>
      <div class="card">
        <h3>จุดสังเกตบนหน้าจอ &amp; แผนสำรอง</h3>
        <ul>
          <li><strong>Embedded UI:</strong> <code>http://172.20.10.3/</code> และ <code>/3d</code></li>
          <li><strong>Next.js 3D UI:</strong> <code>http://localhost:3000/</code> และ <code>/devices</code></li>
          <li><strong>Zero-Internet Fallback:</strong> หากฮอตสปอตมีสัญญาณรบกวน สามารถเชื่อม SoftAP <code>SleepGuardian-GW</code> → <code>http://192.168.4.1/</code> ระบบ local sensing, 3D UI และ SG90 ทำงานต่อได้ 100%</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 9 / 13</span>
  </div>
</section>

<!-- SLIDE 10: SYSTEM SCREENSHOTS / DASHBOARD FEATURES -->
<section class="slide">
  <div class="top-bar">
    <span class="pill green">USER EXPERIENCE &amp; HEALTHCHECK</span>
    <span class="speaker">Speaker: นายศรวัสย์ / นายภัทรดนัย</span>
  </div>
  <h2>Dual Dashboard: ครบทั้งหน้างานไร้คอม (ESP32 :80) และ 3D Room (Next.js :3000)</h2>
  <div class="content">
    <div class="grid-3">
      <div class="card blue">
        <h3>Overview &amp; Live Room</h3>
        <ul>
          <li>แสดงค่า <code>Temp / RH / eCO₂ / TVOC / AQI</code> แบบเรียลไทม์</li>
          <li>ควบคุม <strong>Raise/Lower Flag (SG90)</strong>, <strong>Test Buzzer</strong> และ <strong>Test Discord</strong> ได้ในคลิกเดียว</li>
        </ul>
      </div>
      <div class="card green">
        <h3>Hardware Healthcheck</h3>
        <ul>
          <li>ตรวจสถานะครบทุกโมดูลของ <strong>Box 1</strong> และ <strong>Box 2</strong> พร้อมที่อยู่ I²C/GPIO จริง</li>
          <li>แสดง <code>p50/p95 ACK latency</code>, duplicate drops, PSRAM heap และสถานะ Cloud TLS</li>
        </ul>
      </div>
      <div class="card orange">
        <h3>3D Room &amp; Timeline</h3>
        <ul>
          <li>3D Digital Twin เสิร์ฟตรงจากแฟลช ESP32 (<code>/3d</code>) และ Three.js Room (<code>:3000</code>)</li>
          <li>ไทม์ไลน์เหตุการณ์เชื่อมเสียงรบกวนกับสภาพอากาศ พร้อมปุ่ม Acknowledge ลดธง</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 10 / 13</span>
  </div>
</section>

<!-- SLIDE 11: QUANTITATIVE METRICS & COMPARISON -->
<section class="slide">
  <div class="top-bar">
    <span class="pill">IV. QUANTITATIVE EVALUATION &amp; COMPARISON</span>
    <span class="speaker">Speaker: นายภัทรดนัย อัคราช (8:45–9:40)</span>
  </div>
  <h2>ผลวัดประสิทธิภาพจริงบนฮาร์ดแวร์ (Repeated Trials + Mean/SD/Min/Max)</h2>
  <div class="content">
    <table style="margin-bottom:0.18in;">
      <thead>
        <tr><th>Metric</th><th>Trials (n)</th><th>Measured Result (Mean ± SD / Percentiles)</th><th>Status</th></tr>
      </thead>
      <tbody>
        <tr><td><strong>Gateway Commit-to-ACK (<code>node-01</code>)</strong></td><td>71</td><td>p50 <strong>3.45 ms</strong> · p95 <strong>3.72 ms</strong> (เป้า &lt;50 ms)</td><td><strong>PASS</strong></td></tr>
        <tr><td><strong>3-Node Stress Ingestion (20 Hz × 2 sim + 1 real)</strong></td><td>60</td><td><strong>60/60 ACKed (0.0% loss)</strong> · RTT 112.69 ± 114.31 ms (p50 68.23 ms)</td><td><strong>PASS</strong></td></tr>
        <tr><td><strong>E4 Fault Tolerance (Dedup / OOO / Replay)</strong></td><td>10 / 2 / 20</td><td>Dup <strong>10/10</strong> dropped · OOO <strong>PASS</strong> · 20-pkt replay in <strong>1.98 s</strong> (p50 38 ms)</td><td><strong>PASS</strong></td></tr>
        <tr><td><strong>SG90 Actuator Cycle (<code>GPIO 2</code> + 600ms release)</strong></td><td>4</td><td><strong>958.13 ± 269.10 ms</strong> (min 684.9 ms · max 1,234.2 ms)</td><td><strong>PASS</strong></td></tr>
        <tr><td><strong>HTTP <code>/api/dashboard</code> (13 KB JSON)</strong></td><td>10</td><td><strong>430.43 ± 285.93 ms</strong> (min 189.9 · p50 332.5 · max 1,217.1 ms)</td><td><strong>PASS</strong></td></tr>
        <tr><td><strong>Security &amp; Privacy Boundary (E5 / M7)</strong></td><td>Live</td><td>Unknown node rejected · <code>raw_audio</code> rejected · <strong>8,196 KB free heap</strong></td><td><strong>PASS</strong></td></tr>
      </tbody>
    </table>
    <p style="font-size:11.5pt;margin:0;color:#334155;">
      <strong>เทียบผลิตภัณฑ์ในตลาด:</strong> ถูกกว่า Withings Sleep / Amazon Halo Rise กว่า 50% (<strong>~฿2,400</strong> vs ~฿5,000+), รวมทั้ง <strong>eCO₂/TVOC + On-MCU Audio AI + Physical Actuator</strong> ในชุดเดียว และทำงาน Offline ได้เต็มรูปแบบ
    </p>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · Source: docs/metrics/benchmark_results.json</span>
    <span>Slide 11 / 13</span>
  </div>
</section>

<!-- SLIDE 12: TEAMWORK & BUILD GALLERY -->
<section class="slide">
  <div class="top-bar">
    <span class="pill green">TEAM G31 IN ACTION · HARDWARE &amp; COLLABORATION</span>
    <span class="speaker">Team G31 (putterlovemom2)</span>
  </div>
  <h2>เบื้องหลังการทำงานจริง: ประกอบวงจร ทดสอบบอร์ดคู่ และกล่อง 3D</h2>
  <div class="content">
    <div class="grid-4">
      <div class="photo-tile">
        <img src="assets/team_pm_planning.jpg" alt="Project Management"/>
        <div class="cap"><strong>Planning &amp; Tracking</strong><br/>วางแผน timeline และจัดลำดับงาน</div>
      </div>
      <div class="photo-tile">
        <img src="assets/team_hardware_wiring.jpg" alt="Hardware Wiring"/>
        <div class="cap"><strong>Sensor Node Assembly</strong><br/>ต่อวงจร ESP32-S3 และเซ็นเซอร์ I²C/I²S</div>
      </div>
      <div class="photo-tile">
        <img src="assets/team_firmware_session.jpg" alt="Firmware &amp; ML"/>
        <div class="cap"><strong>Firmware &amp; ML Session</strong><br/>พัฒนาโค้ด โมเดล AI และเตรียม SG90</div>
      </div>
      <div class="photo-tile">
        <img src="assets/team_bench_integration.jpg" alt="Live Integration"/>
        <div class="cap"><strong>Dual-Board Bench Test</strong><br/>ทดสอบบอร์ดคู่ มัลติมิเตอร์ และกล่อง 3D</div>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>SleepGuardian G31 · CEDT Embedded Systems 2026</span>
    <span>Slide 12 / 13</span>
  </div>
</section>

<!-- SLIDE 13: LESSONS LEARNED & CONCLUSION -->
<section class="slide dark">
  <div class="top-bar">
    <span class="pill">DISCUSSION, LESSONS LEARNED &amp; CONCLUSION</span>
    <span class="speaker">Speaker: นายภัทรดนัย อัคราช (9:40–10:00)</span>
  </div>
  <h2>บทเรียนทางวิศวกรรม &amp; สรุปผล</h2>
  <div class="content">
    <div class="grid-2">
      <div class="card">
        <h3>ปัญหาหน้างานจริงที่เราแก้สำเร็จ</h3>
        <ul>
          <li><strong>ESP32-S3 Wire Error 263:</strong> เปลี่ยน <code>endTransmission(false)</code> → <code>true</code> บน Board 1 ทำให้ I²C เหลือ 0 errors</li>
          <li><strong>Stuck-LOW I²C Bus:</strong> เพิ่ม GPIO idle check + 9-clock recovery และย้าย SG90 ไป <code>GPIO 2</code> (LEDC Timer 3 แยกจาก RGB LED)</li>
          <li><strong>Single-Socket HTTP Coalescing:</strong> รวม API เป็น <code>/api/dashboard</code> จุดเดียว ลดการหลุดของ ESP32 WebServer</li>
        </ul>
      </div>
      <div class="card">
        <h3>สรุปความสำเร็จของทีม G31</h3>
        <ul>
          <li>ผ่านครบ <strong>M1–M8</strong> และ Embedded Depth <strong>10/10 (E1, E2, E4, E5, E7 + E8)</strong></li>
          <li>พิสูจน์แล้วว่า <strong>Dual ESP32-S3 ไร้ Docker</strong> สามารถรัน Edge AI + MQTT Broker + Web/3D UI + TLS Cloud ได้ครบถ้วน</li>
          <li><strong>GitHub:</strong> <code>github.com/fifaak/embed_finalproj</code> (0 secrets committed)</li>
        </ul>
        <p style="font-size:16pt;font-weight:700;color:#60a5fa;margin:14px 0 0 0;">ขอบคุณครับ — พร้อมรับคำถาม Q&amp;A ครับ!</p>
      </div>
    </div>
  </div>
  <div class="footer">
    <span>Team G31 (putterlovemom2) · Chulalongkorn University CEDT 2026</span>
    <span>Slide 13 / 13</span>
  </div>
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
    print(f"Generated: {PDF_PATH} ({os.path.getsize(PDF_PATH)} bytes)")


if __name__ == "__main__":
    main()
