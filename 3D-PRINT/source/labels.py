"""Printable labels (100 % scale): pin map for the upside-down ESP32 hold-down bar + wiring cards."""
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

MM = 1 / 25.4
J1 = ["G", "5V", "14", "13", "12", "11", "10", "9", "46", "3", "8", "18", "17", "16", "15", "7", "6", "5", "4", "RST", "3V3", "3V3"]   # front row, USB end -> antenna end
J3 = ["G", "G", "19", "20", "21", "47", "48", "45", "0", "35", "36", "37", "38", "39", "40", "41", "42", "2", "1", "RX", "TX", "G"]     # back row
USED = {"3V3": "#d62728", "5V": "#d62728", "G": "#111111", "4": "#1f77b4", "5": "#2ca02c", "6": "#2ca02c", "7": "#2ca02c",
        "8": "#9467bd", "9": "#9467bd", "10": "#ff7f0e", "11": "#ff7f0e", "12": "#ff7f0e", "13": "#ff7f0e",
        "15": "#8c564b", "17": "#8c564b", "18": "#8c564b"}
STRIP_W, STRIP_H = 56.0, 9.6
X0 = -59.6                       # strip left edge in box coordinates
PIN_X = [-4.9 - 2.54 * k for k in range(22)]   # k = 0 at the antenna end


def strip(ax, ox, oy):
    ax.add_patch(Rectangle((ox, oy), STRIP_W, STRIP_H, fill=False, lw=0.4, ec="#888"))
    for k in range(22):
        x = ox + (PIN_X[k] - X0)
        j1 = J1[21 - k]
        j3 = J3[21 - k]
        for name, yy, va in ((j1, oy + 0.35, "bottom"), (j3, oy + STRIP_H - 0.35, "top")):
            col = USED.get(name, "#9a9a9a")
            ax.text(x, yy, name, rotation=90, ha="center", va=va, fontsize=4.2, color=col,
                    fontweight="bold" if name in USED else "normal", family="DejaVu Sans")
    ax.text(ox, oy + STRIP_H + 1.0, "< USB-C wall", ha="left", va="bottom", fontsize=4.5, color="#555")
    ax.text(ox + STRIP_W, oy + STRIP_H + 1.0, "antenna end >", ha="right", va="bottom", fontsize=4.5, color="#555")


def page_labels(pdf):
    fig = plt.figure(figsize=(210 * MM, 297 * MM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off")
    ax.text(15, 280, "SleepGuardian - labels (print at 100 % / actual size, no 'fit to page')", fontsize=10, weight="bold")
    ax.text(15, 273, "Check the 50 mm bar below with a ruler before cutting.", fontsize=8)
    ax.plot([15, 65], [266, 266], lw=1.2, color="k"); ax.text(66, 265, "50 mm", fontsize=7)
    ax.text(15, 255, "1) ESP32-S3 hold-down bar (Sensor Node) - cut on the grey line, stick into the 0.3 mm recess.", fontsize=8)
    ax.text(15, 250, "   Board is UPSIDE-DOWN: bottom edge of the strip = FRONT row (J1, signals), top edge = BACK row (J3).", fontsize=7)
    ax.text(15, 245.5, "   Left end = USB-C wall.  Coloured = pins used by SleepGuardian.", fontsize=7)
    for i in range(4):
        strip(ax, 15 + (i % 2) * 70, 228 - (i // 2) * 16)
    # legend
    y = 190
    ax.text(15, y, "Colour key", fontsize=8, weight="bold")
    legend = [("#d62728", "3V3 / 5V power"), ("#111111", "GND"), ("#2ca02c", "I2S mic: 5 SCK, 6 WS, 7 SD"), ("#9467bd", "I2C: 8 SDA, 9 SCL"),
              ("#1f77b4", "4 = IMU INT"), ("#ff7f0e", "10 = mute key, 11/12/13 = LED R/G/B"), ("#8c564b", "15 = radar OUT, 17 -> radar RX, 18 <- radar TX")]
    for i, (c, t) in enumerate(legend):
        ax.add_patch(Rectangle((15, y - 7 - i * 5.5), 3, 3, color=c)); ax.text(20, y - 6.6 - i * 5.5, t, fontsize=7)
    pdf.savefig(fig); plt.close(fig)


def table_page(pdf, title, rows, note):
    fig = plt.figure(figsize=(210 * MM, 297 * MM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off")
    ax.text(15, 282, title, fontsize=13, weight="bold")
    import textwrap
    lines = textwrap.wrap(note, 110)
    for i, ln in enumerate(lines):
        ax.text(15, 274 - i * 4.2, ln, fontsize=8, color="#444")
    y = 262 - max(0, len(lines) - 2) * 4.2
    ax.text(15, y, "From", fontsize=9, weight="bold"); ax.text(75, y, "To", fontsize=9, weight="bold"); ax.text(140, y, "Wire", fontsize=9, weight="bold")
    for r in rows:
        y -= 8.2
        ax.plot([15, 195], [y + 5.6, y + 5.6], lw=0.3, color="#bbb")
        ax.text(15, y, r[0], fontsize=8.5); ax.text(75, y, r[1], fontsize=8.5); ax.text(140, y, r[2], fontsize=8.5, color="#555")
    pdf.savefig(fig); plt.close(fig)


NODE_ROWS = [
    ("ESP32 3V3 (J1 front, ANT end)", "HUB  3V3 column", "F-M"),
    ("ESP32 G (J1, USB end)", "HUB  GND column", "F-M"),
    ("ESP32 5V (J1, USB end)", "Radar VCC (5 V module)", "F-F"),
    ("ESP32 5  / 6 / 7", "INMP441 SCK / WS / SD", "F-F x3"),
    ("HUB 3V3 / GND", "INMP441 VDD / GND + L/R->GND", "M-F x3"),
    ("ESP32 8 (SDA) / 9 (SCL)", "HUB  SDA / SCL columns", "F-M x2"),
    ("HUB SDA / SCL", "IMU SDA / SCL", "M-F x2"),
    ("HUB SDA / SCL", "RTC SDA / SCL (lid)", "M-F x2"),
    ("ESP32 4", "IMU INT", "F-F"),
    ("HUB 3V3 / GND", "IMU VCC / GND (AD0 -> 3V3)", "M-F x3"),
    ("HUB 3V3 / GND", "RTC VCC / GND (lid)", "M-F x2"),
    ("ESP32 17 / 18 / 15", "Radar RX / TX / OUT", "F-F x3"),
    ("HUB GND", "Radar GND", "M-F"),
    ("ESP32 10", "KY-004 S (lid)", "F-F"),
    ("HUB 3V3 / GND", "KY-004 + / -", "M-F x2"),
    ("ESP32 11 / 12 / 13", "KY-016 R / G / B (lid)", "F-F x3"),
    ("HUB GND", "KY-016 -", "M-F"),
]
GW_ROWS = [
    ("ESP32 3V3 (J1 front, ANT end)", "HUB 3V3 column", "F-M"),
    ("ESP32 G (J1, USB end)", "HUB GND column", "F-M"),
    ("ESP32 8 (SDA) / 9 (SCL)", "HUB SDA / SCL columns", "F-M x2"),
    ("HUB 3V3/GND/SDA/SCL", "ENS160+AHT21 (sensor room)", "M-F x4, via top notch"),
    ("HUB 3V3/GND/SDA/SCL", "BH1750 (lid), ADDR -> GND", "M-F x4(+1)"),
    ("HUB 3V3/GND/SDA/SCL", "PCA9685 VCC/GND/SDA/SCL", "M-F x4"),
    ("12 V jack (back plate)", "MP1584EN IN+ / IN-", "soldered, inside shroud"),
    ("MP1584EN OUT+ (5.0-5.2 V)", "PCA9685 V+ terminal", "screw terminal"),
    ("MP1584EN OUT-", "PCA9685 GND terminal + HUB GND", "common ground"),
    ("SG90 (lid)", "PCA9685 channel 0", "through lid cable hole"),
    ("470-1000 uF", "across PCA9685 V+ / GND", "near the servo header"),
]

BAND_ROWS = [
    ("ESP32 3V3", "MAX30102 VIN + GY-521 VCC", "solder (split the wire)"),
    ("ESP32 G", "MAX30102 GND + GY-521 GND", "solder"),
    ("ESP32 8 (SDA) / 9 (SCL)", "MAX30102 SDA/SCL + GY-521 SDA/SCL", "solder, shared I2C"),
    ("ESP32 4", "MAX30102 INT (optional)", "solder"),
    ("ESP32 5", "GY-521 INT (optional), AD0 -> GND", "solder"),
    ("LiPo + / -", "TP4056 B+ / B-", "JST or solder"),
    ("TP4056 OUT+", "switch -> ESP32 5V", "solder"),
    ("TP4056 OUT-", "ESP32 G", "solder"),
]

if __name__ == "__main__":
    out = sys.argv[1]
    with PdfPages(out) as pdf:
        page_labels(pdf)
        table_page(pdf, "Sensor Node - wiring card", NODE_ROWS, "3V3, GND and I2C (SDA/SCL) go through the mini breadboard (HUB). Keep wires away from the ESP32 antenna end (marked ANT on the floor).")
        table_page(pdf, "Arm band - wiring card", BAND_ROWS, "Everything is soldered (Dupont plugs work loose on a moving arm). I2C addresses: MAX30102 0x57, MPU6050 0x68. Switch OFF before plugging the ESP32 USB-C; charge only when the band is off the arm.")
        table_page(pdf, "Gateway - wiring card", GW_ROWS, "Same ESP32 + pin label as the node, powered by its own USB-C (5 V). 12 V / 5 V stay inside the shroud zone (back-right); I2C runs from the HUB (front-left) along the floor tie points. Never power the SG90 from the ESP32.")
    print("labels ok")
