#!/usr/bin/env python3
"""
Builds polished Thai-primary G31_SleepGuardian_Final_Report.pdf from docs/FINAL_REPORT.md
with custom SleepGuardian SVG Logo, vector icons, Thai SVG architecture diagram,
official + real hardware photos, live dashboard screenshots, and teamwork gallery.
"""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_PATH = os.path.join(ROOT, "docs", "FINAL_REPORT.md")
HTML_PATH = os.path.join(ROOT, "docs", "G31_SleepGuardian_Final_Report.html")
PDF_PATH = os.path.join(ROOT, "docs", "G31_SleepGuardian_Final_Report.pdf")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

LOGO_SVG = """
<svg viewBox="0 0 64 64" width="54" height="54" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="sgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1d4ed8"/>
      <stop offset="55%" stop-color="#4f46e5"/>
      <stop offset="100%" stop-color="#0ea5e9"/>
    </linearGradient>
  </defs>
  <path d="M32 4 L56 13 V31 C56 46 45 55.5 32 60 C19 55.5 8 46 8 31 V13 Z" fill="url(#sgGrad)"/>
  <path d="M36 18 A12 12 0 1 0 47 35 A9.5 9.5 0 1 1 36 18 Z" fill="#fef08a"/>
  <polyline points="16,41 23,41 27,34 31,46 35,38 39,41 48,41" fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

ARCH_SVG = """
<div class="diagram-box">
<svg viewBox="0 0 880 355" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#334155"/></marker>
    <marker id="arrBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#1d4ed8"/></marker>
    <marker id="arrOrange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#c2410c"/></marker>
    <marker id="arrGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L10 5 L0 9z" fill="#047857"/></marker>
  </defs>
  <rect x="12" y="14" width="252" height="220" rx="10" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/>
  <rect x="12" y="14" width="252" height="32" rx="10" fill="#1d4ed8"/><rect x="12" y="32" width="252" height="14" fill="#1d4ed8"/>
  <text x="138" y="35" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="700">BOARD 1: SENSOR NODE (ESP32-S3)</text>
  <text x="24" y="64" fill="#0f172a" font-size="10.2" font-weight="700">• INMP441 I²S → โมเดลเสียง AI (E7)</text>
  <text x="34" y="78" fill="#475569" font-size="9.2">ล้างเสียงดิบ 16 kHz ใน RAM ทันที (M7)</text>
  <text x="24" y="96" fill="#0f172a" font-size="10.2">• MPU-6050 (0x69) + MAX30102 (0x57)</text>
  <text x="24" y="114" fill="#0f172a" font-size="10.2">• DS3231 RTC (0x68) + AT24C32 (0x56)</text>
  <text x="24" y="132" fill="#0f172a" font-size="10.2">• HLK-LD2410C mmWave (UART เสริม)</text>
  <text x="24" y="150" fill="#0f172a" font-size="10.2">• ปุ่ม Mute KY-004 (GPIO15 ISR) [E2]</text>
  <text x="24" y="168" fill="#0f172a" font-size="10.2">• ไฟสถานะ RGB LED (GPIO11–13)</text>
  <rect x="24" y="180" width="228" height="42" rx="6" fill="#dbeafe" stroke="#93c5fd"/>
  <text x="138" y="197" text-anchor="middle" fill="#1e3a8a" font-size="9.8" font-weight="700">5 FreeRTOS Tasks แยก Core 0/1 (E1)</text>
  <text x="138" y="212" text-anchor="middle" fill="#1e40af" font-size="9.2">PSRAM Ring 600 ช่อง (สำรองออฟไลน์ 10 นาที)</text>

  <line x1="266" y1="84" x2="352" y2="84" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrBlue)"/>
  <text x="309" y="68" text-anchor="middle" fill="#1e40af" font-size="9.5" font-weight="700">Wi-Fi SoftAP</text>
  <text x="309" y="79" text-anchor="middle" fill="#334155" font-size="8.8">MQTT :1883 (1 Hz)</text>
  <line x1="354" y1="120" x2="268" y2="120" stroke="#047857" stroke-width="1.8" stroke-dasharray="4 2" marker-end="url(#arrGreen)"/>
  <text x="311" y="135" text-anchor="middle" fill="#047857" font-size="9" font-weight="700">Commit-before-ACK</text>
  <text x="311" y="147" text-anchor="middle" fill="#475569" font-size="8.6">p50 = 3.45 ms (E4)</text>

  <rect x="356" y="14" width="270" height="220" rx="10" fill="#f0fdf4" stroke="#047857" stroke-width="1.8"/>
  <rect x="356" y="14" width="270" height="32" rx="10" fill="#047857"/><rect x="356" y="32" width="270" height="14" fill="#047857"/>
  <text x="491" y="35" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="700">BOARD 2: GATEWAY (ESP32-S3)</text>
  <text x="368" y="64" fill="#0f172a" font-size="10.2" font-weight="700">• WIFI_AP_STA + PicoMQTT Broker (:1883)</text>
  <text x="368" y="82" fill="#0f172a" font-size="10.2">• เซ็นเซอร์ห้อง I²C (SDA=8, SCL=9) [M1]:</text>
  <text x="378" y="97" fill="#065f46" font-size="9.6" font-weight="700">AHT21 (0x38: °C/%RH) + ENS160 (0x53: eCO₂)</text>
  <text x="368" y="115" fill="#0f172a" font-size="10.2">• 64-bit ตัดแพ็กเก็ตซ้ำ + Allowlist (E4/E5)</text>
  <text x="368" y="133" fill="#0f172a" font-size="10.2">• Policy Engine: เตือน 20/30 วิ → ยกธง (M4)</text>
  <text x="368" y="151" fill="#0f172a" font-size="10.2">• PSRAM Rings + LittleFS /events.json</text>
  <text x="368" y="169" fill="#0f172a" font-size="10.2">• เว็บ Dashboard &amp; 3D ในตัว (HTTP :80)</text>
  <rect x="368" y="180" width="246" height="42" rx="6" fill="#dcfce7" stroke="#86efac"/>
  <text x="491" y="197" text-anchor="middle" fill="#065f46" font-size="9.8" font-weight="700">สถาปัตยกรรมไร้ Docker (Zero-Docker)</text>
  <text x="491" y="212" text-anchor="middle" fill="#047857" font-size="9.2">Cloud Outbox 48 ช่อง · Free Heap 8,196 KB</text>

  <line x1="628" y1="72" x2="686" y2="72" stroke="#334155" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="657" y="59" text-anchor="middle" fill="#334155" font-size="8.5" font-weight="700">TLS :8883</text>
  <text x="657" y="68" text-anchor="middle" fill="#64748b" font-size="7.8">DigiCert G2</text>

  <line x1="628" y1="158" x2="686" y2="158" stroke="#334155" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="657" y="145" text-anchor="middle" fill="#334155" font-size="8.5" font-weight="700">HTTPS :443</text>
  <text x="657" y="154" text-anchor="middle" fill="#64748b" font-size="7.8">GlobalSign</text>

  <rect x="690" y="24" width="178" height="84" rx="8" fill="#f8fafc" stroke="#475569" stroke-width="1.5"/>
  <text x="779" y="46" text-anchor="middle" fill="#0f172a" font-size="11.2" font-weight="700">ThingSpeak Cloud (M5)</text>
  <text x="779" y="64" text-anchor="middle" fill="#475569" font-size="9.2">MQTT TLS ตรวจใบรับรอง CA (E5)</text>
  <text x="779" y="79" text-anchor="middle" fill="#475569" font-size="9.2">เก็บข้อมูลดิบสภาพห้อง + โหนด</text>
  <text x="779" y="94" text-anchor="middle" fill="#047857" font-size="8.8" font-weight="700">ส่งทุก 20 วิ · ไม่มีเสียงดิบ</text>

  <rect x="690" y="120" width="178" height="82" rx="8" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.5"/>
  <text x="779" y="142" text-anchor="middle" fill="#312e81" font-size="11.2" font-weight="700">Discord Bot Alert (M6)</text>
  <text x="779" y="160" text-anchor="middle" fill="#4338ca" font-size="9.2">HTTPS POST ตรวจ CA (E5)</text>
  <text x="779" y="175" text-anchor="middle" fill="#475569" font-size="9.2">แจ้งเตือนเหตุรบกวน + Event ID</text>
  <text x="779" y="190" text-anchor="middle" fill="#4338ca" font-size="8.8" font-weight="700">Cooldown 600 วินาที</text>

  <line x1="435" y1="236" x2="435" y2="270" stroke="#c2410c" stroke-width="2" marker-end="url(#arrOrange)"/>
  <text x="348" y="257" text-anchor="middle" fill="#c2410c" font-size="9" font-weight="700">Closed-Loop ทำงานแม้ออฟไลน์</text>
  <rect x="215" y="274" width="350" height="68" rx="9" fill="#fff7ed" stroke="#c2410c" stroke-width="1.6"/>
  <text x="390" y="294" text-anchor="middle" fill="#9a3412" font-size="10.8" font-weight="700">แอคชูเอเตอร์กายภาพและสัญญาณเตือนหน้าเครื่อง (M2)</text>
  <text x="390" y="311" text-anchor="middle" fill="#0f172a" font-size="9.6">ธงเซอร์โว SG90: GPIO 2 (LEDC Ch 6, 50 Hz, 0°↔70°, ตัด PWM 600 ms)</text>
  <text x="390" y="328" text-anchor="middle" fill="#475569" font-size="9.2">Active Buzzer (GPIO 1, 2.4 kHz) + ไฟสถานะ RGB LED (GPIO 4/5/6)</text>

  <line x1="560" y1="236" x2="660" y2="272" stroke="#334155" stroke-width="1.8" marker-end="url(#arr)"/>
  <rect x="588" y="274" width="280" height="68" rx="9" fill="#f8fafc" stroke="#0f172a" stroke-width="1.5"/>
  <text x="728" y="294" text-anchor="middle" fill="#0f172a" font-size="10.8" font-weight="700">แดชบอร์ดแสดงผลเรียลไทม์ (M5)</text>
  <text x="728" y="311" text-anchor="middle" fill="#334155" font-size="9.5">ESP32 Embedded SPA &amp; 3D (:80, / และ /3d)</text>
  <text x="728" y="328" text-anchor="middle" fill="#475569" font-size="9.2">Next.js 16 + Three.js ห้อง 3 มิติ (:3000)</text>
</svg>
<div class="diagram-caption">รูปที่ 1: สถาปัตยกรรม Dual ESP32-S3 แบบไร้ Docker การทำงานปิดวงจรแบบออฟไลน์ และการส่งข้อมูล TLS ขึ้นคลาวด์ของ SleepGuardian G31</div>
</div>
"""

HW_PHOTO_BLOCK = """
<div class="photo-grid">
  <div class="photo-card">
    <img src="assets/mod_esp32s3.png" style="object-fit:contain;background:#f8fafc;padding:4px;" alt="ESP32-S3 DevKitC-1"/>
    <div class="photo-cap"><strong>ESP32-S3-DevKitC-1</strong><br/>MCU หลักทั้ง Node &amp; Gateway</div>
  </div>
  <div class="photo-card">
    <img src="assets/mod_sg90.jpg" style="object-fit:contain;background:#fff;padding:4px;" alt="SG90 Servo"/>
    <div class="photo-cap"><strong>SG90 Micro Servo (M2)</strong><br/>ขับตรงผ่าน GPIO 2 (0°↔70°)</div>
  </div>
  <div class="photo-card">
    <img src="assets/hw_node_breadboard.jpg" alt="Sensor Node Wiring"/>
    <div class="photo-cap"><strong>Board 1: Sensor Node จริง</strong><br/>INMP441 + I²C Sensors + Mute</div>
  </div>
  <div class="photo-card">
    <img src="assets/hw_gateway_board.jpg" alt="Gateway Board Wiring"/>
    <div class="photo-cap"><strong>Board 2: Gateway จริง</strong><br/>ENS160/AHT21 + SG90 + ถ่าน 9V</div>
  </div>
</div>
<div class="diagram-caption" style="margin-top:-4px;margin-bottom:8px;">รูปที่ 2: โมดูลฮาร์ดแวร์หลัก (ESP32-S3, SG90) และชุดวงจรจริงของ Board 1 (Sensor Node) และ Board 2 (Standalone Gateway)</div>
"""

DASH_PHOTO_BLOCK = """
<div class="photo-grid-2">
  <div class="photo-card">
    <img src="assets/dash_embedded_live.jpg" style="height:155px;object-fit:cover;" alt="Embedded Dashboard"/>
    <div class="photo-cap"><strong>Embedded Gateway Dashboard (ESP32 :80)</strong> — แสดง Data Pipeline, ค่าสดจากโหนด AI, กราฟเสียง dBFS และปุ่มยกธง SG90</div>
  </div>
  <div class="photo-card">
    <img src="assets/dash_healthcheck.jpg" style="height:155px;object-fit:cover;object-position:top;" alt="Hardware Healthcheck"/>
    <div class="photo-cap"><strong>Hardware Healthcheck</strong> — ตรวจสอบสถานะโมดูลครบทั้ง Box 1 และ Box 2 พร้อมที่อยู่ I²C/GPIO และสถานะ Cloud TLS</div>
  </div>
</div>
<div class="diagram-caption" style="margin-top:-4px;margin-bottom:8px;">รูปที่ 3: ภาพหน้าจอจริงของแดชบอร์ดฝังตัวบน ESP32-S3 Gateway และตารางตรวจสอบสุขภาพฮาร์ดแวร์ทั้ง 2 กล่อง</div>
"""

TEAM_GALLERY = """
<div class="photo-grid">
  <div class="photo-card">
    <img src="assets/team_pm_planning.jpg" alt="Project Planning"/>
    <div class="photo-cap"><strong>วางแผน &amp; บริหารโครงการ</strong><br/>จัดลำดับงานและแผนทดสอบ</div>
  </div>
  <div class="photo-card">
    <img src="assets/team_hardware_wiring.jpg" alt="Hardware Wiring"/>
    <div class="photo-cap"><strong>ประกอบวงจร Sensor Node</strong><br/>เชื่อมต่อ I²C/I²S และตรวจขา</div>
  </div>
  <div class="photo-card">
    <img src="assets/team_firmware_session.jpg" alt="Firmware &amp; ML"/>
    <div class="photo-cap"><strong>พัฒนาเฟิร์มแวร์ &amp; โมเดล AI</strong><br/>ดีบักโค้ดและเตรียมชุด SG90</div>
  </div>
  <div class="photo-card">
    <img src="assets/team_bench_integration.jpg" alt="Bench Integration"/>
    <div class="photo-cap"><strong>ทดสอบบูรณาการบอร์ดคู่</strong><br/>วัดไฟมัลติมิเตอร์และกล่อง 3D</div>
  </div>
</div>
<div class="diagram-caption" style="margin-top:-4px;margin-bottom:8px;">รูปที่ 4: บรรยากาศการทำงานร่วมกันของทีม G31 ตั้งแต่การวางแผน ต่อวงจร พัฒนาเฟิร์มแวร์/AI จนถึงทดสอบบูรณาการจริง</div>
"""


def main():
    md = open(MD_PATH, "r", encoding="utf-8").read()
    parts = md.split("\n---\n", 1)
    body_md = parts[1] if len(parts) > 1 else md

    proc = subprocess.run(
        ["pandoc", "--from=gfm", "--to=html5", "--mathjax"],
        input=body_md.encode("utf-8"),
        capture_output=True,
        check=True,
    )
    body_html = proc.stdout.decode("utf-8")
    body_html = body_html.replace("<!--ARCH_SVG_PLACEHOLDER-->", ARCH_SVG)
    body_html = body_html.replace("<!--HW_PHOTO_PLACEHOLDER-->", HW_PHOTO_BLOCK)
    body_html = body_html.replace("<!--DASH_PHOTO_PLACEHOLDER-->", DASH_PHOTO_BLOCK)
    body_html = body_html.replace("<!--TEAM_GALLERY_PLACEHOLDER-->", TEAM_GALLERY)
    body_html = body_html.replace(r"\(n\)", "<em>n</em>")

    full_html = f"""<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8"/>
<title>SleepGuardian G31 — รายงานฉบับสมบูรณ์</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 14mm 14mm 15mm 14mm;
    @bottom-left {{
      content: "SleepGuardian G31 · ภาควิชาวิศวกรรมคอมพิวเตอร์ จุฬาลงกรณ์มหาวิทยาลัย";
      font-size: 8pt;
      color: #64748b;
      font-family: 'Sukhumvit Set', 'Thonburi', -apple-system, sans-serif;
    }}
    @bottom-right {{
      content: "หน้า " counter(page);
      font-size: 8pt;
      font-weight: 700;
      color: #1e3a8a;
      font-family: 'Sukhumvit Set', 'Thonburi', -apple-system, sans-serif;
    }}
  }}
  @page :first {{
    margin: 15mm 16mm 15mm 16mm;
    @bottom-left {{ content: none; }}
    @bottom-right {{ content: none; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Sukhumvit Set', 'Thonburi', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
    font-size: 9.1pt;
    line-height: 1.48;
    color: #0f172a;
    margin: 0;
  }}

  /* Dedicated Cover Page (excluded from 10-page limit) */
  .cover {{
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 263mm;
    border: 1.5px solid #cbd5e1;
    border-radius: 16px;
    padding: 18mm 16mm 14mm 16mm;
    background: linear-gradient(165deg, #0f172a 0%, #1e293b 34%, #f8fafc 34.2%, #ffffff 100%);
  }}
  .cover-top {{
    color: #f8fafc;
    margin-bottom: 14mm;
  }}
  .brand-row {{
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 10px;
  }}
  .cover-badge {{
    display: inline-block;
    background: rgba(59, 130, 246, 0.25);
    border: 1px solid #60a5fa;
    color: #bfdbfe;
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 4px 11px;
    border-radius: 999px;
    margin-bottom: 6px;
  }}
  .cover h1 {{
    font-size: 25pt;
    line-height: 1.15;
    margin: 0;
    color: #ffffff;
  }}
  .cover-sub {{
    font-size: 11.5pt;
    color: #cbd5e1;
    margin: 8px 0 0 0;
    line-height: 1.45;
  }}
  .hero-strip {{
    display: grid;
    grid-template-columns: 1.25fr 1fr;
    gap: 14px;
    align-items: center;
    margin: 12px 0 14px 0;
  }}
  .hero-img-box {{
    background: #fff;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 8px;
    text-align: center;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
  }}
  .hero-img-box img {{
    width: 100%;
    height: 138px;
    object-fit: cover;
    border-radius: 6px;
    display: block;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}
  .kpi {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 4px solid #1d4ed8;
    border-radius: 8px;
    padding: 8px 10px;
  }}
  .kpi.green {{ border-left-color: #047857; }}
  .kpi.orange {{ border-left-color: #c2410c; }}
  .kpi.indigo {{ border-left-color: #4f46e5; }}
  .kpi-val {{ font-size: 13.5pt; font-weight: 800; color: #0f172a; line-height: 1.1; }}
  .kpi-lbl {{ font-size: 7.8pt; color: #475569; margin-top: 2px; }}

  .team-card {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 12px 14px;
    margin-top: 6px;
  }}
  .team-card h3 {{
    margin: 0 0 8px 0;
    font-size: 10pt;
    color: #1e3a8a;
  }}
  .team-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.8pt;
    background: #fff;
  }}
  .team-table td {{
    padding: 5px 7px;
    border: 1px solid #e2e8f0;
  }}
  .cover-footer {{
    border-top: 1.5px solid #cbd5e1;
    padding-top: 10px;
    font-size: 8.6pt;
    color: #475569;
    display: flex;
    justify-content: space-between;
  }}

  /* Body styling */
  h2 {{
    font-size: 12.2pt;
    color: #0f172a;
    border-left: 4px solid #1d4ed8;
    background: #eff6ff;
    padding: 4px 10px;
    border-radius: 0 6px 6px 0;
    margin: 13px 0 7px 0;
    break-after: avoid;
  }}
  h3 {{
    font-size: 10.2pt;
    color: #1e3a8a;
    margin: 9px 0 4px 0;
    break-after: avoid;
  }}
  p {{ margin: 0 0 6px 0; text-align: justify; }}
  ul, ol {{ margin: 0 0 7px 0; padding-left: 18px; }}
  li {{ margin-bottom: 3px; }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 7.9pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0f172a;
    overflow-wrap: anywhere;
    word-break: break-word;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 9px 0;
    font-size: 8pt;
    line-height: 1.34;
    break-inside: avoid;
  }}
  th {{
    background: #1e293b;
    color: #fff;
    text-align: left;
    padding: 4.5px 6px;
    font-weight: 700;
  }}
  td {{
    border: 1px solid #cbd5e1;
    padding: 4px 6px;
    vertical-align: top;
  }}
  tbody tr:nth-child(even) {{ background: #f8fafc; }}
  .diagram-box {{
    margin: 6px 0 10px 0;
    padding: 7px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    background: #ffffff;
    break-inside: avoid;
  }}
  .diagram-caption {{
    text-align: center;
    font-size: 8pt;
    color: #475569;
    margin-top: 4px;
    font-style: italic;
  }}
  .photo-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 7px;
    margin: 6px 0 8px 0;
    break-inside: avoid;
  }}
  .photo-grid-2 {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 9px;
    margin: 6px 0 8px 0;
    break-inside: avoid;
  }}
  .photo-card {{
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    overflow: hidden;
    background: #fff;
  }}
  .photo-card img {{
    width: 100%;
    height: 108px;
    object-fit: cover;
    display: block;
  }}
  .photo-cap {{
    font-size: 7.3pt;
    color: #334155;
    padding: 4px 5px;
    text-align: center;
    line-height: 1.25;
  }}
  a {{ color: #1d4ed8; text-decoration: none; }}
</style>
</head>
<body>

<section class="cover">
  <div>
    <div class="cover-top">
      <div class="brand-row">
        {LOGO_SVG}
        <div>
          <div class="cover-badge">CEDT EMBEDDED SYSTEMS FINAL PROJECT 2026 · SMART DEVICES</div>
          <h1>SleepGuardian (ทีม G31)</h1>
        </div>
      </div>
      <p class="cover-sub">
        <strong>ระบบติดตามสภาพแวดล้อมการนอนในหอพักแบบเน้นความเป็นส่วนตัวด้วย Edge AI</strong><br/>
        สถาปัตยกรรม Dual ESP32-S3 ไร้ Docker · Audio AI บนไมโครคอนโทรลเลอร์ · แอคชูเอเตอร์ปิดวงจรออฟไลน์ · TLS Cloud
      </p>
    </div>

    <div class="hero-strip">
      <div class="hero-img-box">
        <img src="assets/dash_embedded_live.jpg" alt="SleepGuardian Live Dashboard"/>
        <div style="font-size:7.6pt;color:#475569;margin-top:4px;">แดชบอร์ดฝังตัวเรียลไทม์บน ESP32-S3 Gateway พร้อม Audio AI และธง SG90</div>
      </div>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-val">3.45 ms</div><div class="kpi-lbl">Gateway Commit-to-ACK p50 (E4)</div></div>
        <div class="kpi green"><div class="kpi-val">0.0% Loss</div><div class="kpi-lbl">3 โหนดพร้อมกัน · 60/60 ACKs</div></div>
        <div class="kpi orange"><div class="kpi-val">71.9% F1</div><div class="kpi-lbl">On-MCU MLP AI (579 params, E7)</div></div>
        <div class="kpi indigo"><div class="kpi-val">10 / 10</div><div class="kpi-lbl">Embedded Depth (E1,2,4,5,7+8)</div></div>
      </div>
    </div>

    <div class="team-card">
      <h3>สมาชิกกลุ่ม G31 (putterlovemom2) และบทบาทหน้าที่</h3>
      <table class="team-table">
        <tr><td style="width:18%;"><strong>6833211521</strong></td><td style="width:32%;">นายภัทรดนัย อัคราช</td><td>Project Manager &amp; Test Lead</td></tr>
        <tr><td><strong>6833028021</strong></td><td>นายจิรณินท์ พิริยะวัฒน์</td><td>Embedded Hardware Assembly &amp; Wiring</td></tr>
        <tr><td><strong>6833072621</strong></td><td>นายณภัทร ศรวิชัย</td><td>System Architect, Circuit Blueprint &amp; On-Device ML</td></tr>
        <tr><td><strong>6833249421</strong></td><td>นายศรวัสย์ ศรีสาคร</td><td>Enclosure, Mechanical Integration &amp; 3D Modeling</td></tr>
      </table>
    </div>
  </div>

  <div class="cover-footer">
    <div>
      <strong>ภาควิชาวิศวกรรมคอมพิวเตอร์ คณะวิศวกรรมศาสตร์ จุฬาลงกรณ์มหาวิทยาลัย</strong><br/>
      รายวิชา 2110366 / CEDT Embedded Systems Final Project 2026
    </div>
    <div style="text-align:right;">
      <strong>GitHub:</strong> https://github.com/fifaak/embed_finalproj<br/>
      <strong>ฉบับสมบูรณ์:</strong> ธันวาคม 2569
    </div>
  </div>
</section>

<main>
{body_html}
</main>

</body>
</html>
"""

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(full_html)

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
    print(f"Generated Report PDF: {PDF_PATH} ({os.path.getsize(PDF_PATH)} bytes)")


if __name__ == "__main__":
    main()
