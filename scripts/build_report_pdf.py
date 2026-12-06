#!/usr/bin/env python3
"""
Builds G31_SleepGuardian_Final_Report.pdf from docs/FINAL_REPORT.md
using Pandoc + Google Chrome headless with full Thai typography and SVG architecture diagram.
"""
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_PATH = os.path.join(ROOT, "docs", "FINAL_REPORT.md")
HTML_PATH = os.path.join(ROOT, "docs", "G31_SleepGuardian_Final_Report.html")
PDF_PATH = os.path.join(ROOT, "docs", "G31_SleepGuardian_Final_Report.pdf")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

ARCH_SVG = """
<div class="diagram-box">
<svg viewBox="0 0 880 355" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:auto;display:block;">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>
    </marker>
    <marker id="arrBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>
    </marker>
    <marker id="arrOrange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#c2410c"/>
    </marker>
    <marker id="arrGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#047857"/>
    </marker>
  </defs>

  <!-- Board 1: Sensor Node -->
  <rect x="12" y="16" width="250" height="218" rx="10" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/>
  <rect x="12" y="16" width="250" height="32" rx="10" fill="#1d4ed8"/>
  <rect x="12" y="34" width="250" height="14" fill="#1d4ed8"/>
  <text x="137" y="37" text-anchor="middle" fill="#fff" font-size="12" font-weight="700">BOARD 1: SENSOR NODE (ESP32-S3)</text>
  <text x="24" y="66" fill="#0f172a" font-size="10.5" font-weight="600">• INMP441 I²S Mic → MLP Audio AI (E7)</text>
  <text x="34" y="80" fill="#475569" font-size="9.5">16 kHz PCM wiped immediately in RAM (M7)</text>
  <text x="24" y="98" fill="#0f172a" font-size="10.5">• MPU-6050 IMU (0x69) + MAX30102 (0x57)</text>
  <text x="24" y="116" fill="#0f172a" font-size="10.5">• DS3231 RTC (0x68) + AT24C32 (0x56)</text>
  <text x="24" y="134" fill="#0f172a" font-size="10.5">• HLK-LD2410C mmWave (UART, opt. 5V)</text>
  <text x="24" y="152" fill="#0f172a" font-size="10.5">• KY-004 Hardware Mute ISR (GPIO15) [E2]</text>
  <text x="24" y="170" fill="#0f172a" font-size="10.5">• KY-016 Status RGB LED (GPIO11-13)</text>
  <rect x="24" y="182" width="226" height="40" rx="6" fill="#dbeafe" stroke="#93c5fd"/>
  <text x="137" y="198" text-anchor="middle" fill="#1e3a8a" font-size="10" font-weight="700">5 Pinned FreeRTOS Tasks (E1)</text>
  <text x="137" y="213" text-anchor="middle" fill="#1e40af" font-size="9.5">600-Slot PSRAM Ring (10 min offline E4)</text>

  <!-- Arrow Node <-> Gateway -->
  <line x1="264" y1="86" x2="352" y2="86" stroke="#1d4ed8" stroke-width="2" marker-end="url(#arrBlue)"/>
  <text x="308" y="70" text-anchor="middle" fill="#1e40af" font-size="9.5" font-weight="700">SoftAP Wi-Fi</text>
  <text x="308" y="81" text-anchor="middle" fill="#334155" font-size="8.8">MQTT :1883 (1 Hz)</text>
  <line x1="354" y1="120" x2="266" y2="120" stroke="#047857" stroke-width="1.8" stroke-dasharray="4 2" marker-end="url(#arrGreen)"/>
  <text x="310" y="135" text-anchor="middle" fill="#047857" font-size="9" font-weight="700">Commit-before-ACK</text>
  <text x="310" y="146" text-anchor="middle" fill="#475569" font-size="8.5">p50 = 3.45 ms (E4)</text>

  <!-- Board 2: Gateway -->
  <rect x="356" y="16" width="268" height="218" rx="10" fill="#f0fdf4" stroke="#047857" stroke-width="1.8"/>
  <rect x="356" y="16" width="268" height="32" rx="10" fill="#047857"/>
  <rect x="356" y="34" width="268" height="14" fill="#047857"/>
  <text x="490" y="37" text-anchor="middle" fill="#fff" font-size="12" font-weight="700">BOARD 2: GATEWAY (ESP32-S3)</text>
  <text x="368" y="66" fill="#0f172a" font-size="10.5" font-weight="600">• WIFI_AP_STA + PicoMQTT Broker (:1883)</text>
  <text x="368" y="84" fill="#0f172a" font-size="10.5">• Room I²C (SDA=8, SCL=9) [M1/E8]:</text>
  <text x="378" y="99" fill="#065f46" font-size="9.8" font-weight="600">AHT21 (0x38: °C/%RH) + ENS160 (0x53: eCO₂/TVOC)</text>
  <text x="368" y="117" fill="#0f172a" font-size="10.5">• 64-bit Sliding Dedup + Allowlist (E4/E5)</text>
  <text x="368" y="135" fill="#0f172a" font-size="10.5">• Policy Engine: 20/30s alarm → Actuator (M4)</text>
  <text x="368" y="153" fill="#0f172a" font-size="10.5">• PSRAM Rings + LittleFS /events.json</text>
  <text x="368" y="171" fill="#0f172a" font-size="10.5">• Embedded Web + 3D SPA (HTTP :80)</text>
  <rect x="368" y="182" width="244" height="40" rx="6" fill="#dcfce7" stroke="#86efac"/>
  <text x="490" y="198" text-anchor="middle" fill="#065f46" font-size="10" font-weight="700">Zero-Docker Standalone Edge</text>
  <text x="490" y="213" text-anchor="middle" fill="#047857" font-size="9.5">48-Slot Cloud Outbox · 8,196 KB Free Heap</text>

  <!-- Arrows to Cloud & Alerts -->
  <line x1="626" y1="74" x2="686" y2="74" stroke="#334155" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="656" y="61" text-anchor="middle" fill="#334155" font-size="8.5" font-weight="700">TLS :8883</text>
  <text x="656" y="70" text-anchor="middle" fill="#64748b" font-size="8">DigiCert G2</text>

  <line x1="626" y1="158" x2="686" y2="158" stroke="#334155" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="656" y="145" text-anchor="middle" fill="#334155" font-size="8.5" font-weight="700">HTTPS :443</text>
  <text x="656" y="154" text-anchor="middle" fill="#64748b" font-size="8">GlobalSign</text>

  <!-- ThingSpeak -->
  <rect x="690" y="26" width="178" height="84" rx="8" fill="#f8fafc" stroke="#475569" stroke-width="1.5"/>
  <text x="779" y="48" text-anchor="middle" fill="#0f172a" font-size="11.5" font-weight="700">ThingSpeak Cloud (M5)</text>
  <text x="779" y="66" text-anchor="middle" fill="#475569" font-size="9.5">CA-Verified MQTT TLS (E5)</text>
  <text x="779" y="81" text-anchor="middle" fill="#475569" font-size="9.5">Raw Room + Node Telemetry</text>
  <text x="779" y="96" text-anchor="middle" fill="#047857" font-size="9" font-weight="600">20 s Cadence · No Raw Audio</text>

  <!-- Discord -->
  <rect x="690" y="122" width="178" height="80" rx="8" fill="#eef2ff" stroke="#4f46e5" stroke-width="1.5"/>
  <text x="779" y="144" text-anchor="middle" fill="#312e81" font-size="11.5" font-weight="700">Discord Bot Alerts (M6)</text>
  <text x="779" y="162" text-anchor="middle" fill="#4338ca" font-size="9.5">CA-Verified HTTPS POST (E5)</text>
  <text x="779" y="177" text-anchor="middle" fill="#475569" font-size="9.5">Sustained Alarm + Event ID</text>
  <text x="779" y="192" text-anchor="middle" fill="#4338ca" font-size="9" font-weight="600">600 s Cooldown Guard</text>

  <!-- Local Actuator Box (Bottom Left/Center) -->
  <line x1="435" y1="236" x2="435" y2="270" stroke="#c2410c" stroke-width="2" marker-end="url(#arrOrange)"/>
  <text x="355" y="258" text-anchor="middle" fill="#c2410c" font-size="9.2" font-weight="700">Offline Closed Loop (M2/M4)</text>

  <rect x="245" y="274" width="320" height="68" rx="9" fill="#fff7ed" stroke="#c2410c" stroke-width="1.6"/>
  <text x="405" y="294" text-anchor="middle" fill="#9a3412" font-size="11" font-weight="700">LOCAL PHYSICAL ACTUATOR &amp; FEEDBACK</text>
  <text x="405" y="311" text-anchor="middle" fill="#0f172a" font-size="10">SG90 Alert Flag: GPIO 2 (LEDC Ch 6, 50 Hz, 0°↔70°, 600 ms release)</text>
  <text x="405" y="328" text-anchor="middle" fill="#475569" font-size="9.5">Active Buzzer (GPIO 1, 2.4 kHz) + Status RGB LED (GPIO 4/5/6)</text>

  <!-- Dashboards Box (Bottom Right) -->
  <line x1="560" y1="236" x2="660" y2="272" stroke="#334155" stroke-width="1.8" marker-end="url(#arr)"/>
  <rect x="588" y="274" width="280" height="68" rx="9" fill="#f8fafc" stroke="#0f172a" stroke-width="1.5"/>
  <text x="728" y="294" text-anchor="middle" fill="#0f172a" font-size="11" font-weight="700">INTERACTIVE DASHBOARDS (M5)</text>
  <text x="728" y="311" text-anchor="middle" fill="#334155" font-size="9.8">Built-in ESP32 SPA &amp; 3D Explorer (:80, / &amp; /3d)</text>
  <text x="728" y="328" text-anchor="middle" fill="#475569" font-size="9.5">Next.js 16 + Three.js Thai Room UI (:3000 via /api/dashboard)</text>
</svg>
<div class="diagram-caption">Figure 1: SleepGuardian G31 Dual ESP32-S3 Zero-Docker Architecture, Closed-Loop Local Actuation, and CA-Verified Cloud Data Flow.</div>
</div>
"""


def main():
    md = open(MD_PATH, "r", encoding="utf-8").read()

    # Strip cover header lines (everything up to the first ---) since we render a dedicated Cover Page
    parts = md.split("\n---\n", 1)
    body_md = parts[1] if len(parts) > 1 else md

    # Replace the ASCII block diagram code fence with a placeholder
    body_md = re.sub(r"```text\n.*?```", "<!--ARCH_SVG_PLACEHOLDER-->", body_md, count=1, flags=re.S)

    # Convert body markdown to HTML with Pandoc
    proc = subprocess.run(
        ["pandoc", "--from=gfm", "--to=html5", "--mathjax"],
        input=body_md.encode("utf-8"),
        capture_output=True,
        check=True,
    )
    body_html = proc.stdout.decode("utf-8")
    TEAM_GALLERY = """
<div class="photo-grid">
  <div class="photo-card">
    <img src="assets/team_pm_planning.jpg" alt="Project Planning"/>
    <div class="photo-cap"><strong>PM &amp; Milestone Tracking</strong><br/>Task prioritization &amp; test plan</div>
  </div>
  <div class="photo-card">
    <img src="assets/team_hardware_wiring.jpg" alt="Hardware Wiring"/>
    <div class="photo-cap"><strong>Sensor Node Wiring</strong><br/>ESP32-S3 I²C/I²S breadboard build</div>
  </div>
  <div class="photo-card">
    <img src="assets/team_firmware_session.jpg" alt="Firmware &amp; ML Session"/>
    <div class="photo-cap"><strong>Firmware &amp; ML Integration</strong><br/>Code debugging &amp; SG90 bench prep</div>
  </div>
  <div class="photo-card">
    <img src="assets/team_bench_integration.jpg" alt="Dual ESP32-S3 Bench Test"/>
    <div class="photo-cap"><strong>Live Dual-Board Bench Test</strong><br/>3D enclosure, multimeter &amp; verify</div>
  </div>
</div>
<div class="diagram-caption" style="margin-top:-4px;margin-bottom:8px;">Figure 2: Team G31 collaborative workflow across project planning, circuit wiring, firmware/ML integration, and dual ESP32-S3 bench verification.</div>
"""
    body_html = body_html.replace("<!--ARCH_SVG_PLACEHOLDER-->", ARCH_SVG)
    body_html = body_html.replace('<h3 id="62-ai-tool-declaration-brief-section-46">', TEAM_GALLERY + '\n<h3 id="62-ai-tool-declaration-brief-section-46">')
    # Clean inline LaTeX ($n$) that pandoc wraps as \(n\)
    body_html = body_html.replace(r"\(n\)", "<em>n</em>")

    full_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>SleepGuardian G31 — Final Report</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 15mm 15mm 16mm 15mm;
    @bottom-right {{
      content: "SleepGuardian G31 · CEDT Embedded Systems 2026  |  Page " counter(page);
      font-size: 8.5pt;
      color: #64748b;
      font-family: 'Sukhumvit Set', 'Thonburi', -apple-system, sans-serif;
    }}
  }}
  @page :first {{
    margin: 18mm 18mm 18mm 18mm;
    @bottom-right {{ content: none; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Sukhumvit Set', 'Thonburi', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif;
    font-size: 9.4pt;
    line-height: 1.46;
    color: #0f172a;
    margin: 0;
  }}

  /* Dedicated Cover Page (excluded from 10-page limit per Section 4.5 #2) */
  .cover {{
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 256mm;
    border: 1.5px solid #e2e8f0;
    border-radius: 14px;
    padding: 26mm 18mm 18mm 18mm;
    background: linear-gradient(180deg, #f8fafc 0%, #ffffff 35%, #f8fafc 100%);
  }}
  .cover-badge {{
    display: inline-block;
    background: #1d4ed8;
    color: #fff;
    font-size: 9pt;
    font-weight: 700;
    letter-spacing: 0.05em;
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 14px;
  }}
  .cover h1 {{
    font-size: 25pt;
    line-height: 1.18;
    margin: 0 0 10px 0;
    color: #0f172a;
    border: none;
  }}
  .cover-sub {{
    font-size: 12.5pt;
    color: #334155;
    margin: 0 0 22px 0;
    line-height: 1.45;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin: 18px 0 24px 0;
  }}
  .kpi {{
    background: #fff;
    border: 1px solid #cbd5e1;
    border-top: 3px solid #1d4ed8;
    border-radius: 8px;
    padding: 10px 10px;
  }}
  .kpi.green {{ border-top-color: #047857; }}
  .kpi.orange {{ border-top-color: #c2410c; }}
  .kpi.indigo {{ border-top-color: #4f46e5; }}
  .kpi-val {{ font-size: 14pt; font-weight: 800; color: #0f172a; }}
  .kpi-lbl {{ font-size: 8pt; color: #475569; margin-top: 2px; }}

  .team-card {{
    background: #fff;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 14px 16px;
    margin-top: 10px;
  }}
  .team-card h3 {{
    margin: 0 0 8px 0;
    font-size: 10.5pt;
    color: #1e3a8a;
  }}
  .team-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9.2pt;
  }}
  .team-table td {{
    padding: 5px 6px;
    border-bottom: 1px solid #e2e8f0;
  }}
  .team-table tr:last-child td {{ border-bottom: none; }}
  .cover-footer {{
    border-top: 1px solid #cbd5e1;
    padding-top: 12px;
    font-size: 9pt;
    color: #475569;
    display: flex;
    justify-content: space-between;
  }}

  /* Body typography */
  h2 {{
    font-size: 13pt;
    color: #0f172a;
    border-bottom: 1.8px solid #1d4ed8;
    padding-bottom: 3px;
    margin: 16px 0 8px 0;
    break-after: avoid;
  }}
  h3 {{
    font-size: 10.6pt;
    color: #1e3a8a;
    margin: 11px 0 5px 0;
    break-after: avoid;
  }}
  p {{ margin: 0 0 7px 0; text-align: justify; }}
  ul, ol {{ margin: 0 0 8px 0; padding-left: 18px; }}
  li {{ margin-bottom: 3.5px; }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 8.2pt;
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
    margin: 8px 0 11px 0;
    font-size: 8.3pt;
    line-height: 1.35;
    break-inside: avoid;
  }}
  th {{
    background: #1e293b;
    color: #fff;
    text-align: left;
    padding: 5px 6px;
    font-weight: 700;
  }}
  td {{
    border: 1px solid #cbd5e1;
    padding: 4.5px 6px;
    vertical-align: top;
  }}
  tbody tr:nth-child(even) {{ background: #f8fafc; }}
  .diagram-box {{
    margin: 8px 0 12px 0;
    padding: 8px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    background: #ffffff;
    break-inside: avoid;
  }}
  .diagram-caption {{
    text-align: center;
    font-size: 8.3pt;
    color: #475569;
    margin-top: 5px;
    font-style: italic;
  }}
  .photo-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
    margin: 8px 0 10px 0;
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
    height: 118px;
    object-fit: cover;
    display: block;
  }}
  .photo-cap {{
    font-size: 7.4pt;
    color: #475569;
    padding: 4px 5px;
    text-align: center;
    line-height: 1.25;
  }}
  hr {{
    border: none;
    border-top: 1px solid #e2e8f0;
    margin: 10px 0;
  }}
  a {{ color: #1d4ed8; text-decoration: none; }}
</style>
</head>
<body>

<section class="cover">
  <div>
    <div class="cover-badge">CEDT EMBEDDED SYSTEMS FINAL PROJECT 2026 · SMART DEVICES</div>
    <h1>SleepGuardian (Team G31)</h1>
    <p class="cover-sub">
      Privacy-First Edge-AI Dormitory Sleep Environment Monitor<br/>
      Dual ESP32-S3 Zero-Docker Architecture with On-MCU Audio Classification, Offline Closed-Loop Actuation, and CA-Verified TLS Cloud Telemetry
    </p>

    <div class="kpi-grid">
      <div class="kpi">
        <div class="kpi-val">3.45 ms</div>
        <div class="kpi-lbl">Gateway Commit-to-ACK p50 Latency (E4)</div>
      </div>
      <div class="kpi green">
        <div class="kpi-val">0.0% Loss</div>
        <div class="kpi-lbl">3 Concurrent Nodes · 60/60 Stress ACKs</div>
      </div>
      <div class="kpi orange">
        <div class="kpi-val">71.9% F1</div>
        <div class="kpi-lbl">On-MCU MLP Audio AI (579 params, E7)</div>
      </div>
      <div class="kpi indigo">
        <div class="kpi-val">10 / 10</div>
        <div class="kpi-lbl">Embedded Depth (E1, E2, E4, E5, E7 + E8)</div>
      </div>
    </div>

    <div class="team-card">
      <h3>Team G31 (putterlovemom2) — Members &amp; Roles</h3>
      <table class="team-table">
        <tr><td><strong>6833211521</strong></td><td>นายภัทรดนัย อัคราช</td><td>Project Manager &amp; Test Lead</td></tr>
        <tr><td><strong>6833028021</strong></td><td>นายจิรณินท์ พิริยะวัฒน์</td><td>Embedded Hardware Assembly &amp; Wiring</td></tr>
        <tr><td><strong>6833072621</strong></td><td>นายณภัทร ศรวิชัย</td><td>System Architect, Circuit Blueprint &amp; On-Device ML</td></tr>
        <tr><td><strong>6833249421</strong></td><td>นายศรวัสย์ ศรีสาคร</td><td>Enclosure, Mechanical Integration &amp; 3D Modeling</td></tr>
      </table>
    </div>
  </div>

  <div class="cover-footer">
    <div>
      <strong>Department of Computer Engineering, Faculty of Engineering</strong><br/>
      Chulalongkorn University · Course 2110366 / CEDT Embedded Systems
    </div>
    <div style="text-align:right;">
      <strong>GitHub:</strong> https://github.com/fifaak/embed_finalproj<br/>
      <strong>Submission:</strong> December 2026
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
    print(f"Generated: {PDF_PATH} ({os.path.getsize(PDF_PATH)} bytes)")


if __name__ == "__main__":
    main()
