#!/usr/bin/env python3
"""
Generates Swiss-minimalist, borderless icon-flow SVG & PNG diagrams
matching an ultra-clean editorial slide aesthetic (single signature accent
#2563eb, charcoal ink #18181b, muted zinc #71717a, delicate curved Bezier
connectors #cbd5e1, zero heavy boxes).
"""
import html
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "docs", "assets", "charts")
os.makedirs(OUT_DIR, exist_ok=True)

ACCENT = "#2563eb"
INK = "#18181b"
MUTED = "#71717a"
LINE = "#cbd5e1"
HAIR = "#e4e4e7"
FONT = "'Sukhumvit Set', 'Thonburi', 'Noto Sans Thai', -apple-system, sans-serif"

# Clean Lucide-style 24x24 thin-stroke icon paths (rendered scaled around center)
ICONS = {
    "mic": (
        '<rect x="9" y="2" width="6" height="11" rx="3"/>'
        '<path d="M5 10v2a7 7 0 0 0 14 0v-2"/>'
        '<line x1="12" y1="19" x2="12" y2="22"/>'
        '<line x1="8" y1="22" x2="16" y2="22"/>'
    ),
    "brain": (
        '<path d="M9.5 3a3.5 3.5 0 0 0-3.5 3.5c0 .7.2 1.3.5 1.8A3.5 3.5 0 0 0 4 11.5a3.5 3.5 0 0 0 2.2 3.2A3.5 3.5 0 0 0 9.5 21H12V3H9.5z"/>'
        '<path d="M14.5 3A3.5 3.5 0 0 1 18 6.5c0 .7-.2 1.3-.5 1.8A3.5 3.5 0 0 1 20 11.5a3.5 3.5 0 0 1-2.2 3.2A3.5 3.5 0 0 1 14.5 21H12V3h2.5z"/>'
    ),
    "activity": (
        '<polyline points="2 12 6 12 9 4 15 20 18 12 22 12"/>'
    ),
    "wifi": (
        '<path d="M5 12.55a11 11 0 0 1 14.08 0"/>'
        '<path d="M8.53 16.11a6 6 0 0 1 6.95 0"/>'
        '<line x1="12" y1="20" x2="12.01" y2="20"/>'
        '<path d="M1.42 9a16 16 0 0 1 21.16 0"/>'
    ),
    "wind": (
        '<path d="M17.7 7.7A2.5 2.5 0 1 1 19 12H2"/>'
        '<path d="M9.6 4.6A2 2 0 1 1 11 8H2"/>'
        '<path d="M12.6 19.4A2 2 0 1 0 14 16H2"/>'
    ),
    "cpu": (
        '<rect x="6" y="6" width="12" height="12" rx="2"/>'
        '<rect x="9" y="9" width="6" height="6"/>'
        '<line x1="9" y1="1" x2="9" y2="6"/><line x1="15" y1="1" x2="15" y2="6"/>'
        '<line x1="9" y1="18" x2="9" y2="23"/><line x1="15" y1="18" x2="15" y2="23"/>'
        '<line x1="1" y1="9" x2="6" y2="9"/><line x1="1" y1="15" x2="6" y2="15"/>'
        '<line x1="18" y1="9" x2="23" y2="9"/><line x1="18" y1="15" x2="23" y2="15"/>'
    ),
    "flag": (
        '<path d="M4 22V4"/>'
        '<path d="M4 4h13l-2.5 4.5L17 13H4"/>'
    ),
    "layout": (
        '<rect x="3" y="3" width="18" height="18" rx="2"/>'
        '<line x1="3" y1="9" x2="21" y2="9"/>'
        '<line x1="9" y1="21" x2="9" y2="9"/>'
    ),
    "cloud": (
        '<path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/>'
    ),
    "shield": (
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
        '<polyline points="9 12 11 14 15 10"/>'
    ),
    "zap": (
        '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'
    ),
    "refresh": (
        '<polyline points="23 4 23 10 17 10"/>'
        '<path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>'
    ),
    "database": (
        '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
        '<path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/>'
        '<path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>'
    ),
    "lock": (
        '<rect x="3" y="11" width="18" height="11" rx="2"/>'
        '<path d="M7 11V7a5 5 0 0 1 10 0v4"/>'
    ),
    "sliders": (
        '<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/>'
        '<line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/>'
        '<line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/>'
        '<line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/>'
        '<line x1="17" y1="16" x2="23" y2="16"/>'
    ),
    "layers": (
        '<polygon points="12 2 2 7 12 12 22 7 12 2"/>'
        '<polyline points="2 12 12 17 22 12"/>'
        '<polyline points="2 17 12 22 22 17"/>'
    ),
    "trash": (
        '<polyline points="3 6 5 6 21 6"/>'
        '<path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/>'
        '<path d="M10 11v6"/><path d="M14 11v6"/>'
        '<path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>'
    ),
    "clock": (
        '<circle cx="12" cy="12" r="9"/>'
        '<polyline points="12 7 12 12 15.5 14"/>'
    ),
    "bell": (
        '<path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>'
        '<path d="M13.73 21a2 2 0 0 1-3.46 0"/>'
    ),
    "eye": (
        '<path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7-11-7-11-7z"/>'
        '<circle cx="12" cy="12" r="3"/>'
    ),
    "radio": (
        '<circle cx="12" cy="12" r="2"/>'
        '<path d="M16.24 7.76a6 6 0 0 1 0 8.49"/>'
        '<path d="M7.76 16.24a6 6 0 0 1 0-8.49"/>'
        '<path d="M19.07 4.93a10 10 0 0 1 0 14.14"/>'
        '<path d="M4.93 19.07a10 10 0 0 1 0-14.14"/>'
    ),
    "gitbranch": (
        '<line x1="6" y1="3" x2="6" y2="15"/>'
        '<circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/>'
        '<path d="M18 9a9 9 0 0 1-9 9"/>'
    ),
}


def icon_el(name, cx, cy, scale=1.45, color=ACCENT, sw=1.7):
    tx = cx - 12 * scale
    ty = cy - 12 * scale
    return (
        f'<g transform="translate({tx:.1f},{ty:.1f}) scale({scale:.2f})" '
        f'fill="none" stroke="{color}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>'
    )


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def node_el(icon, cx, cy, title, sub, scale=1.45, title_size=13.5, sub_size=11.5, color=ACCENT):
    iy = cy - 22
    return (
        icon_el(icon, cx, iy, scale=scale, color=color)
        + f'<text x="{cx}" y="{cy + 14}" text-anchor="middle" font-family="{FONT}" '
          f'font-size="{title_size}" font-weight="700" fill="{INK}">{esc(title)}</text>'
        + f'<text x="{cx}" y="{cy + 32}" text-anchor="middle" font-family="{FONT}" '
          f'font-size="{sub_size}" font-weight="400" fill="{MUTED}">{esc(sub)}</text>'
    )


def curve_arrow(x1, y1, x2, y2, bend=0.0):
    mx = (x1 + x2) / 2
    cx1 = x1 + (x2 - x1) * 0.48
    cy1 = y1 + bend
    cx2 = x1 + (x2 - x1) * 0.52
    cy2 = y2 - bend
    return (
        f'<path d="M {x1:.1f} {y1:.1f} C {cx1:.1f} {cy1:.1f}, {cx2:.1f} {cy2:.1f}, {x2:.1f} {y2:.1f}" '
        f'fill="none" stroke="{LINE}" stroke-width="1.5" marker-end="url(#arr)"/>'
    )


def svg_wrap(w, h, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1.5 1.8 L 8.2 5 L 1.5 8.2" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
    <marker id="arrBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 1.5 1.8 L 8.2 5 L 1.5 8.2" fill="none" stroke="{ACCENT}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
    </marker>
  </defs>
  <rect width="{w}" height="{h}" fill="#ffffff"/>
  {body}
</svg>'''


def render_png(svg_path):
    png_path = svg_path.replace(".svg", ".png")
    try:
        subprocess.run(
            ["rsvg-convert", "-w", "2200", svg_path, "-o", png_path],
            check=True,
            capture_output=True,
        )
        print(f"Rendered {png_path} ({os.path.getsize(png_path)} bytes)")
    except Exception:
        print(f"Saved SVG only: {svg_path}")


# ---------------------------------------------------------------------------
# 1. Slide 3: System Architecture (Exact Swiss-Minimalist Flow of Reference)
# ---------------------------------------------------------------------------
def build_arch_editorial():
    w, h = 1120, 340
    parts = []

    # Subtle vertical phase whisper labels at very top
    phases = [
        (175, "BOARD 1 · SENSOR NODE"),
        (450, "EDGE MQTT"),
        (670, "BOARD 2 · GATEWAY"),
        (955, "ACTUATION · UI · CLOUD"),
    ]
    for px, lbl in phases:
        parts.append(
            f'<text x="{px}" y="20" text-anchor="middle" font-family="{FONT}" '
            f'font-size="10" font-weight="600" letter-spacing="1.2" fill="#a1a1aa">{lbl}</text>'
        )

    # Nodes (x, y) — generous spacing, zero boxes
    parts.append(node_el("mic", 95, 95, "INMP441 I²S", "16 kHz · 0 B Raw", scale=1.52))
    parts.append(node_el("brain", 275, 95, "On-MCU TinyML", "20→24→3 · 2.3 KB", scale=1.52))
    parts.append(node_el("activity", 275, 245, "I²C Sensors", "MPU · MAX · RTC", scale=1.52))

    parts.append(node_el("wifi", 455, 170, "Local MQTT :1883", "QoS 1 · p50 3.45 ms", scale=1.52))

    parts.append(node_el("gitbranch", 670, 145, "GW Fusion & Policy", "20/30s · Dedup · PSRAM", scale=1.52))
    parts.append(node_el("wind", 670, 275, "AHT21 + ENS160", "eCO₂ · TVOC · T/RH", scale=1.52))

    parts.append(node_el("flag", 885, 80, "SG90 + Buzzer", "0°↔70° · 600ms cut", scale=1.52))
    parts.append(node_el("layout", 885, 195, "Web SPA & 3D", ":80 gzip · :3000", scale=1.52))
    parts.append(node_el("cloud", 885, 300, "Cloud & Alert", "ThingSpeak TLS · Discord", scale=1.52))

    parts.append(node_el("shield", 1045, 170, "Closed-Loop", "100% Offline Ready", scale=1.52))

    # Curved connectors
    parts.append(curve_arrow(140, 74, 225, 74))
    parts.append(curve_arrow(330, 82, 412, 138))
    parts.append(curve_arrow(330, 226, 412, 156))
    parts.append(curve_arrow(512, 148, 610, 128))
    parts.append(curve_arrow(670, 232, 670, 192))  # AHT21/ENS160 up into Fusion

    # Fusion -> 3 outputs
    parts.append(curve_arrow(732, 118, 830, 62))
    parts.append(curve_arrow(732, 136, 830, 174))
    parts.append(curve_arrow(732, 150, 830, 276))

    # Outputs -> Closed-Loop summary
    parts.append(curve_arrow(945, 64, 1012, 134))
    parts.append(curve_arrow(945, 174, 1006, 148))
    parts.append(curve_arrow(945, 276, 1012, 160))

    svg = svg_wrap(w, h, "\n  ".join(parts))
    out = os.path.join(OUT_DIR, "diagram_arch_editorial.svg")
    open(out, "w", encoding="utf-8").write(svg)
    render_png(out)


# ---------------------------------------------------------------------------
# 2. Slide 6: Embedded Depth (E1, E2, E4, E5, E7, E8) — Borderless Hairline Grid
# ---------------------------------------------------------------------------
def build_embedded_editorial():
    w, h = 1120, 440
    parts = []

    # Subtle 3x2 hairline dividers ONLY (no outer box, no filled cards)
    parts.append(f'<line x1="373" y1="14" x2="373" y2="426" stroke="{HAIR}" stroke-width="1.2"/>')
    parts.append(f'<line x1="746" y1="14" x2="746" y2="426" stroke="{HAIR}" stroke-width="1.2"/>')
    parts.append(f'<line x1="12" y1="220" x2="1108" y2="220" stroke="{HAIR}" stroke-width="1.2"/>')

    cells = [
        # (col, row, tag, title, steps[(icon, label)], metric)
        (0, 0, "E1 · HARDWARE ISR", "Hardware Mute Interrupt",
         [("zap", "KY-004"), ("cpu", "ISR <1ms"), ("mic", "Cut I²S")],
         "ตัดไมค์จริง · LED แดง · สถานะ MUTED"),
        (1, 0, "E2 · I²C RECOVERY", "Pre-Boot Stuck-LOW Fix",
         [("wind", "SDA=LOW"), ("refresh", "9-Clock"), ("shield", "Bus Ready")],
         "ปลดค้างก่อน init AHT21 / ENS160 ทุกบูต"),
        (2, 0, "E4 · STORE & REPLAY", "PSRAM Backlog & Dedup",
         [("database", "PSRAM 600"), ("wifi", "Auto-Sync"), ("shield", "0% Loss")],
         "ซ้ำ 10/10 · Replay 20/20 ใน 1.98 วิ"),
        (0, 1, "E5 · PRIVACY & TLS", "Zero-Trust Security",
         [("trash", "0 B Audio"), ("lock", "Allowlist"), ("cloud", "CA-TLS")],
         "ตัด raw_audio 100% · ไม่มี Secret ใน Git"),
        (1, 1, "E7 · DIRECT PWM", "SG90 Anti-Jitter Cut",
         [("cpu", "LEDC 50Hz"), ("flag", "0°↔70°"), ("clock", "600ms Cut")],
         "ตัด PWM หลัง 600ms · ไฟแยก 5V ไร้สั่น"),
        (2, 1, "E8 · HYBRID STACK", "Dual-Core FreeRTOS",
         [("radio", "Core 0 Net"), ("brain", "Core 1 AI"), ("layout", "14.3% RAM")],
         "PSRAM ว่าง 8.2 MB · Flash 33.5%"),
    ]

    for col, row, tag, title, steps, metric in cells:
        x0 = col * 373 + 22
        y0 = row * 220 + 24

        # Kicker & title
        parts.append(
            f'<text x="{x0}" y="{y0 + 10}" font-family="{FONT}" font-size="10.5" '
            f'font-weight="700" letter-spacing="0.6" fill="{ACCENT}">{esc(tag)}</text>'
        )
        parts.append(
            f'<text x="{x0}" y="{y0 + 34}" font-family="{FONT}" font-size="15" '
            f'font-weight="700" fill="{INK}">{esc(title)}</text>'
        )

        # 3-icon horizontal mini-flow
        xs = [x0 + 44, x0 + 162, x0 + 280]
        fy = y0 + 100
        for i, (ico, lbl) in enumerate(steps):
            parts.append(icon_el(ico, xs[i], fy - 12, scale=1.34, color=ACCENT, sw=1.75))
            parts.append(
                f'<text x="{xs[i]}" y="{fy + 26}" text-anchor="middle" font-family="{FONT}" '
                f'font-size="11.8" font-weight="600" fill="{INK}">{esc(lbl)}</text>'
            )
            if i < 2:
                parts.append(curve_arrow(xs[i] + 30, fy - 12, xs[i + 1] - 30, fy - 12))

        # Bottom crisp metric line
        parts.append(
            f'<text x="{x0}" y="{y0 + 166}" font-family="{FONT}" font-size="11.8" '
            f'font-weight="500" fill="{MUTED}">{esc(metric)}</text>'
        )

    svg = svg_wrap(w, h, "\n  ".join(parts))
    out = os.path.join(OUT_DIR, "diagram_embedded_editorial.svg")
    open(out, "w", encoding="utf-8").write(svg)
    render_png(out)


# ---------------------------------------------------------------------------
# 3. Slide 7: TinyML Pipeline + Closed-Loop Business Logic State Machine
# ---------------------------------------------------------------------------
def build_ml_logic_editorial():
    w, h = 1120, 290
    parts = []

    # Row 1 Label
    parts.append(
        f'<text x="8" y="18" font-family="{FONT}" font-size="10.5" font-weight="700" '
        f'letter-spacing="0.8" fill="{ACCENT}">ON-MCU AUDIO AI PIPELINE  ·  579 PARAMS  ·  2.3 KB FLASH</text>'
    )
    ml_nodes = [
        ("mic", 90, 74, "16 kHz PCM", "160ms Buffer"),
        ("sliders", 315, 74, "20-D Features", "14 Goertzel + 6 DSP"),
        ("cpu", 545, 74, "Dense 24 ReLU", "504 params · float32"),
        ("layers", 775, 74, "Softmax 3-Class", "snore / talk / ambient"),
        ("trash", 1010, 74, "memset(0) Wipe", "0 B Audio Saved"),
    ]
    for i, (ico, x, y, t, s) in enumerate(ml_nodes):
        parts.append(node_el(ico, x, y, t, s, scale=1.28, title_size=12.8, sub_size=10.8))
        if i < len(ml_nodes) - 1:
            parts.append(curve_arrow(x + 56, y - 22, ml_nodes[i + 1][1] - 56, y - 22))

    # Hairline divider between TinyML & Business Logic
    parts.append(f'<line x1="8" y1="138" x2="1112" y2="138" stroke="{HAIR}" stroke-width="1.2"/>')

    # Row 2 Label
    parts.append(
        f'<text x="8" y="162" font-family="{FONT}" font-size="10.5" font-weight="700" '
        f'letter-spacing="0.8" fill="{ACCENT}">CLOSED-LOOP BUSINESS LOGIC  ·  GATEWAY POLICY STATE MACHINE</text>'
    )
    bl_nodes = [
        ("eye", 110, 222, "1. Monitor", "Audio 1Hz + eCO₂"),
        ("clock", 370, 222, "2. Confirm Rule", "≥20/30s หรือ >1200 ppm"),
        ("bell", 665, 222, "3. Actuate & Alert", "SG90 70° · Buzzer · Discord"),
        ("shield", 970, 222, "4. Cooldown / Mute", "60s Hold · KY-004 Override"),
    ]
    for i, (ico, x, y, t, s) in enumerate(bl_nodes):
        parts.append(node_el(ico, x, y, t, s, scale=1.28, title_size=12.8, sub_size=10.8))
        if i < len(bl_nodes) - 1:
            parts.append(curve_arrow(x + 70, y - 22, bl_nodes[i + 1][1] - 70, y - 22))

    # Subtle feedback loop dashed curve from Cooldown back to Monitor
    parts.append(
        f'<path d="M 970 264 C 970 282, 110 282, 110 264" fill="none" '
        f'stroke="{LINE}" stroke-width="1.3" stroke-dasharray="4 4" marker-end="url(#arr)"/>'
    )
    parts.append('<rect x="345" y="268" width="390" height="18" fill="#ffffff"/>')
    parts.append(
        f'<text x="540" y="281" text-anchor="middle" font-family="{FONT}" font-size="10.2" '
        f'fill="{MUTED}">กลับสู่โหมดเฝ้าระวังอัตโนมัติ (Non-Blocking · Zero Cloud Required)</text>'
    )

    svg = svg_wrap(w, h, "\n  ".join(parts))
    out = os.path.join(OUT_DIR, "diagram_ml_logic_editorial.svg")
    open(out, "w", encoding="utf-8").write(svg)
    render_png(out)


# ---------------------------------------------------------------------------
# 4. Slide 2: Problem -> Edge Solution Visual (Replaces repetitive 3D photo)
# ---------------------------------------------------------------------------
def build_problem_editorial():
    w, h = 500, 320
    parts = []
    parts.append(
        f'<text x="12" y="18" font-family="{FONT}" font-size="10.5" font-weight="700" '
        f'letter-spacing="0.8" fill="{ACCENT}">HOW SLEEPGUARDIAN SOLVES IT</text>'
    )
    # Left inputs (2 invisible sleep killers)
    parts.append(node_el("mic", 78, 92, "เสียงรบกวน", "กรน · คุย · นาฬิกา", scale=1.35, title_size=12.8, sub_size=10.8, color="#dc2626"))
    parts.append(node_el("wind", 78, 240, "อากาศอับในห้อง", "eCO₂ >1,000 ppm", scale=1.35, title_size=12.8, sub_size=10.8, color="#dc2626"))

    # Center: Edge MCU Fusion
    parts.append(node_el("cpu", 252, 166, "Dual ESP32-S3", "TinyML · 0 B Raw", scale=1.48, title_size=13.2, sub_size=11.0))

    # Right outputs (Closed-loop responses)
    parts.append(node_el("flag", 422, 92, "เตือนกายภาพ", "ธง SG90 + Buzzer", scale=1.35, title_size=12.8, sub_size=10.8))
    parts.append(node_el("layout", 422, 240, "3D & Discord", "ดูสด :80/:3000", scale=1.35, title_size=12.8, sub_size=10.8))

    # Curved connectors
    parts.append(curve_arrow(124, 78, 204, 138))
    parts.append(curve_arrow(124, 224, 204, 158))
    parts.append(curve_arrow(300, 138, 376, 78))
    parts.append(curve_arrow(300, 158, 376, 224))

    svg = svg_wrap(w, h, "\n  ".join(parts))
    out = os.path.join(OUT_DIR, "diagram_problem_editorial.svg")
    open(out, "w", encoding="utf-8").write(svg)
    render_png(out)


if __name__ == "__main__":
    build_arch_editorial()
    build_embedded_editorial()
    build_ml_logic_editorial()
    build_problem_editorial()
    print("All 4 editorial SVG/PNG diagrams generated!")
