"""SleepGuardian - Sensor Node enclosure (bedside).  build123d, mm.

Layout (top view, front = -Y faces the bed):
  back-left  : ESP32-S3 (YD clone) mounted UPSIDE-DOWN (pins up) on a cradle, USB-C out the LEFT wall
  back-right : power hub = mini breadboard 170 (47 x 35)
  front wall : INMP441 mic cassette (left)  +  LD2410C radar cassette behind a 1.2 mm window (centre-right)
  floor      : IMU plate (GY-521, flipped, pins up)
  under lid  : KY-004 mute key, KY-016 RGB LED, DS3231 RTC (all slide into rails)
"""
import math
from build123d import *
from common import *

# ------------------------------------------------------------------ main sizes
L, D, H = 128.0, 88.0, 61.0          # base outside (H = rim height)
WALL, FLOOR, R_OUT = 2.2, 2.4, 8.0
XI, YI = L / 2 - WALL, D / 2 - WALL  # inner half sizes 61.8 x 41.8
LID_T = 3.0
FIT = 0.4                            # lid lip / sliding fits
SKIRT_T, SKIRT_H = 1.6, 4.0
PIL = (XI - 4.8, YI - 4.8)           # corner pillar centres (57.0, 37.0)
PIL_R = 4.8
Z_LID = H                            # lid underside
Z_TOP = H + LID_T                    # 64

# ------------------------------------------------------------------ ESP32-S3 (measured from photo, flipped)
E_LEN, E_W, E_T = 57.0, 28.0, 1.6
E_ANT = 7.0                           # module antenna overhang past PCB end
E_USB_PROT = 0.7
E_USB_DY = 5.9                        # USB-C ports at +-5.9 from board centreline
E_USB_W, E_USB_H, E_USB_L = 8.94, 3.26, 7.3
E_MOD_W, E_MOD_H, E_MOD_L = 18.0, 3.1, 18.5   # module part that sits on the PCB
E_ROW = 12.7                          # pin rows at +-12.7
Y_E = 17.0                            # board centreline (Y)
X_E0 = -XI + 1.0 + E_USB_PROT         # PCB left end (USB end)  -60.1
X_E1 = X_E0 + E_LEN                   # PCB right end (antenna end) -3.1
Z_EP = 6.5                            # platform top (USB shells rest here)
Z_EPCB0 = Z_EP + E_USB_H              # PCB lower face 9.76
Z_EPCB1 = Z_EPCB0 + E_T               # PCB upper face 11.36
USB_OV_W, USB_OV_H = 12.0, 7.0        # cable plug overmold (spec ~12 x 7)

# ------------------------------------------------------------------ hub / IMU / front modules
HUB = dict(x0=11.5, x1=58.5, y0=-3.0, y1=32.0, h=9.5)
IMU_C = (-26.0, -13.0)                # GY-521 centre
IMU_W, IMU_D = 20.3, 15.6
MIC = dict(x=-32.0, z=34.0, d=14.0)
RAD = dict(x=16.0, z=34.0, w=22.0, h=16.0)
CAS_T = 6.0                           # cassette thickness (Y)
CAS_TOP = 46.0
YF = -YI                              # inner face of front wall


def corner_pillars():
    inner = rr(0, 0, 2 * XI, 2 * YI, R_OUT - WALL, FLOOR - 0.01, H)
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * PIL[0], sy * PIL[1]
            p = cyl(cx, cy, FLOOR - 0.01, H, 2 * PIL_R)
            p = p + bx(cx, sx * (XI + 1), cy - sy * 0.0, sy * (YI + 1), FLOOR - 0.01, H)
            p = p + bx(cx - sx * PIL_R, sx * (XI + 1), cy, sy * (YI + 1), FLOOR - 0.01, H)
            p = p + bx(cx, sx * (XI + 1), cy - sy * PIL_R, sy * (YI + 1), FLOOR - 0.01, H)
            out.append(p & inner)
    return out


def pillar_cuts():
    cuts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * PIL[0], sy * PIL[1]
            ang = math.degrees(math.atan2(-cy, -cx))
            cuts.append(hybrid_screw_cut(cx, cy, H, ang))
    return cuts


def cassette_rails(xc, wc):
    """Two C-rails on the front wall inner face holding a cassette of body width wc."""
    parts = []
    y0 = YF
    for s in (-1, 1):
        fin = bx(xc + s * (wc / 2 + 2.4), xc + s * (wc / 2 + 4.0), y0 - 0.5, y0 + 3.6, FLOOR - 0.01, CAS_TOP + 2)
        lip = bx(xc + s * (wc / 2 + 0.4), xc + s * (wc / 2 + 4.0), y0 + 2.0, y0 + 3.6, FLOOR - 0.01, CAS_TOP + 2)
        parts += [fin, lip]
    return parts


def esp32_cradle():
    """Pads + fences + posts for the flipped ESP32 and the USB-end hook."""
    s, c = [], []
    # pad under the two USB-C shells, pad under the module shield
    s.append(bx(-60.0, -54.2, Y_E - 10.5, Y_E + 10.5, FLOOR - 0.01, Z_EP))
    s.append(bx(-20.5, -5.0, Y_E - 7.5, Y_E + 7.5, FLOOR - 0.01, Z_EPCB0 - E_MOD_H - 0.05))
    # low fences (stop below PCB upper face) - front & back
    s.append(bx(-58.0, -24.0, Y_E - 14 - 2.8, Y_E - 14 - 0.8, FLOOR - 0.01, Z_EPCB1 - 0.4))
    s.append(bx(-58.0, -8.0, Y_E + 14 + 0.8, Y_E + 14 + 2.8, FLOOR - 0.01, Z_EPCB1 - 0.4))
    # antenna-end corner posts (locate PCB end + take the hold-down bar screws)
    for sy in (-1, 1):
        y_lo, y_hi = (Y_E + sy * 10.0, Y_E + sy * 14.8)
        s.append(bx(X_E1 + 0.6, X_E1 + 3.6, y_lo, y_hi, FLOOR - 0.01, Z_EPCB1))
        c.append(cyl(X_E1 + 2.1, Y_E + sy * 12.4, Z_EPCB1 - 7, Z_EPCB1 + 1, M25_PILOT))
    # slot in the LEFT wall that takes the tongue of the hold-down bar (USB end)
    c.append(bx(-XI - 1.5, -XI + 0.5, Y_E - 3.3, Y_E + 3.3, 12.25, 14.2))
    return s, c


def usb_opening():
    """Opening in the LEFT wall for both USB-C ports + plug overmold."""
    zc = Z_EPCB0 - E_USB_H / 2
    y_lo = Y_E - E_USB_DY - USB_OV_W / 2 - 1.0
    y_hi = Y_E + E_USB_DY + USB_OV_W / 2 + 1.0
    h = USB_OV_H + 2.0
    return slot_x(-XI - WALL - 1, -XI + 0.6, (y_lo + y_hi) / 2, zc, y_hi - y_lo, h, r=2.0), zc


def hub_guides():
    s = []
    x0, x1, y0, y1 = HUB['x0'] - 0.8, HUB['x1'] + 0.8, HUB['y0'] - 0.8, HUB['y1'] + 0.8
    t, leg, z1 = 1.2, 7.0, FLOOR + 4.0
    for (cx, sx) in ((x0, 1), (x1, -1)):
        for (cy, sy) in ((y0, 1), (y1, -1)):
            s.append(bx(cx - sx * t, cx + sx * leg, cy - sy * t, cy, FLOOR - 0.01, z1))
            s.append(bx(cx - sx * t, cx, cy - sy * t, cy + sy * leg, FLOOR - 0.01, z1))
    return s


def imu_bosses():
    s, c = [], []
    for x in (IMU_C[0] - 11.5, IMU_C[0] + 11.5):
        y = IMU_C[1] - 11.5
        s.append(cyl(x, y, FLOOR - 0.01, FLOOR + 3.0, 8.0))
        c.append(cyl(x, y, 0.6, FLOOR + 3.2, M3_PILOT))
    return s, c


def wall_clip(kind, a0, a1, z0=18.0, z1=44.0, depth=5.0, gap=3.4):
    """Vertical C-channel cable clip on an inner wall. kind in {'L','R','F'};
    a0..a1 = span along the wall (Y for side walls, X for front)."""
    t = 1.4
    parts = []
    if kind in ('L', 'R'):
        sx = -1 if kind == 'L' else 1
        xw = sx * XI
        for yy in (a0, a1 - t):
            parts.append(bx(xw + sx * 0.5, xw - sx * depth, yy, yy + t, z0, z1))
        # lips leaving a 'gap' opening in the middle
        lip_len = ((a1 - a0) - 2 * t - gap) / 2
        parts.append(bx(xw - sx * (depth - t), xw - sx * depth, a0, a0 + t + lip_len, z0, z1))
        parts.append(bx(xw - sx * (depth - t), xw - sx * depth, a1 - t - lip_len, a1, z0, z1))
    else:
        yw = YF
        for xx in (a0, a1 - t):
            parts.append(bx(xx, xx + t, yw - 0.5, yw + depth, z0, z1))
        lip_len = ((a1 - a0) - 2 * t - gap) / 2
        parts.append(bx(a0, a0 + t + lip_len, yw + depth - t, yw + depth, z0, z1))
        parts.append(bx(a1 - t - lip_len, a1, yw + depth - t, yw + depth, z0, z1))
    return parts


def build_base():
    base = shell_box(L, D, H, WALL, FLOOR, R_OUT, chamfer_bottom=0.8)
    add = corner_pillars()
    add += cassette_rails(MIC['x'], 22.0)
    add += cassette_rails(RAD['x'], 30.0)
    cr_s, cr_c = esp32_cradle()
    add += cr_s
    add += hub_guides()
    ib_s, ib_c = imu_bosses()
    add += ib_s
    # mic gasket ring on the wall (the mic PCB presses on it)
    ring = (Pos(MIC['x'], YF + 0.25, MIC['z']) * Rot(90, 0, 0) * Cylinder(4.0, 0.5)) - \
           (Pos(MIC['x'], YF + 0.25, MIC['z']) * Rot(90, 0, 0) * Cylinder(2.5, 0.6))
    add.append(ring)
    # cable clips
    add += wall_clip('L', -32.0, -22.0)
    add += wall_clip('R', -32.0, -22.0)
    add += wall_clip('F', -13.6, -4.0)
    # zip-tie anchors on the floor
    tie_cuts = []
    for (x, y, a) in ((-52.0, -14.0, 0), (-5.0, -4.0, 0), (34.0, -14.0, 0), (34.0, -28.0, 0), (2.0, -26.0, 90)):
        s_, c_ = tie_loop(x, y, FLOOR, a)
        add.append(s_)
        tie_cuts.append(c_)
    for a in add:
        base = base + a
    # ---------------- cuts
    cuts = pillar_cuts() + cr_c + ib_c + tie_cuts
    usb, zc = usb_opening()
    cuts.append(usb)
    # mic hole (3.0) + outside chamfer
    cuts.append(cyl_y(MIC['x'], -D / 2 - 1, YF + 1, MIC['z'], 3.0))
    cuts.append(Pos(MIC['x'], -D / 2 - 0.01, MIC['z']) * Rot(-90, 0, 0) * Cone(2.3, 1.5, 0.8, align=CENTER_MIN))
    # radar window: thin the wall to 1.2 mm from inside (26 x 20)
    cuts.append(Pos(RAD['x'], YF + 0.5, RAD['z']) * Rot(90, 0, 0) * extrude(RectangleRounded(26, 20, 2.5), amount=1.5))
    # small back vents (N6)
    for x in (24.0, 31.0, 38.0):
        cuts.append(cyl_y(x, YI - 1, D / 2 + 1, 50.0, 2.5))
    # floor labels (engraved 0.4)
    eng = 0.4
    cuts.append(text_solid("HUB  3V3 | GND | SDA | SCL", 3.2, 35.0, -8.0, FLOOR - eng, eng + 0.1))
    cuts.append(text_solid("ANT - NO WIRES", 2.6, 6.4, Y_E, FLOOR - eng, eng + 0.1, rot=90))
    cuts.append(text_solid("ESP32", 3.0, -51.0, -3.0, FLOOR - eng, eng + 0.1))
    cuts.append(text_solid("PINS UP", 3.0, -51.0, -7.5, FLOOR - eng, eng + 0.1))
    # bottom: feet rings + name (mirrored, read from below)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring_c = cyl(sx * 50, sy * 30, -0.1, 0.4, 13.0) - cyl(sx * 50, sy * 30, -0.2, 0.5, 11.0)
            cuts.append(ring_c)
    cuts.append(wall_text("USB-C  5V", 3.4, 'left', Y_E, 20.5, wall_pos=-L / 2))
    cuts.append(Rot(0, 180, 0) * text_solid("SleepGuardian  Sensor Node  G31", 5.0, 0, 6, -0.5, 0.6))
    cuts.append(Rot(0, 180, 0) * text_solid("PLA  0.2 mm  -  front faces the bed", 3.2, 0, -4, -0.5, 0.6))
    for c in cuts:
        base = base - c
    return base


# ------------------------------------------------------------------ lid
KY4 = dict(x=-42.0, w=15.0, l=18.5, y_stop=-34.0)
KY16 = dict(x=-22.0, w=14.5, l=18.5, y_stop=-34.0)
RTC = dict(x=36.0, y=18.0, l=38.0, w=22.0)
KY4_PCB_TOP = (54.5, 51.8)            # two groove levels (switch <=5.2 mm / 5.5-7.5 mm)
KY16_PCB_TOP = 52.0
RTC_PCB_TOP = 55.0
BTN_XY = (KY4['x'], KY4['y_stop'] + 8.7)
LED_XY = (KY16['x'], KY16['y_stop'] + 7.4)
CAP_D, CAP_HOLE = 9.0, 9.8


def lid_rails_y(xc, inner_w, y0, y1, pcb_tops, z_bottom):
    """Two fins hanging from the lid, running along Y, with horizontal grooves."""
    fins, cuts = [], []
    for s in (-1, 1):
        fin = bx(xc + s * inner_w / 2, xc + s * (inner_w / 2 + 1.6), y0, y1, z_bottom, Z_LID + 0.01)
        fins.append(fin)
        for top in pcb_tops:
            cuts.append(bx(xc + s * (inner_w / 2 - 0.01), xc + s * (inner_w / 2 + 1.2), y0 - 1, y1 - 2.6, top - E_T - 0.15, top + 0.15))
            cuts.append(bx(xc + s * (inner_w / 2 - 0.01), xc + s * (inner_w / 2 + 1.2 - 0.35), y1 - 2.7, y1 - 1.6, top - E_T - 0.15, top + 0.15))
            cuts.append(bx(xc + s * (inner_w / 2 - 0.01), xc + s * (inner_w / 2 + 1.2), y1 - 1.7, y1 + 1, top - E_T - 0.15, top + 0.15))
    # front stop wall
    fins.append(bx(xc - inner_w / 2 - 1.6, xc + inner_w / 2 + 1.6, y0 - 1.6, y0, z_bottom, Z_LID + 0.01))
    return fins, cuts


def build_lid(led_window="thin"):
    lid = rr(0, 0, L, D, R_OUT, Z_LID, Z_TOP)
    try:
        lid = chamfer(lid.edges().group_by(Axis.Z)[-1], 1.0)
    except Exception:
        pass
    # skirt (locating lip) with corner notches
    sk_o = rr(0, 0, 2 * XI - 2 * FIT, 2 * YI - 2 * FIT, R_OUT - WALL - FIT, Z_LID - SKIRT_H, Z_LID + 0.01)
    sk_i = rr(0, 0, 2 * XI - 2 * FIT - 2 * SKIRT_T, 2 * YI - 2 * FIT - 2 * SKIRT_T, R_OUT - WALL - FIT - SKIRT_T, Z_LID - SKIRT_H - 1, Z_LID + 1)
    skirt = sk_o - sk_i
    for sx in (-1, 1):
        for sy in (-1, 1):
            skirt = skirt - bx(sx * (PIL[0] - PIL_R - 0.8), sx * (XI + 1), sy * (PIL[1] - PIL_R - 0.8), sy * (YI + 1), Z_LID - SKIRT_H - 1, Z_LID + 0.02)
    lid = lid + skirt
    adds, cuts = [], []
    # KY-004 cradle (two groove levels)
    f, c = lid_rails_y(KY4['x'], 16.2, KY4['y_stop'], KY4['y_stop'] + 16.0, KY4_PCB_TOP, 49.4)
    adds += f; cuts += c
    # KY-016 cradle
    f, c = lid_rails_y(KY16['x'], 15.7, KY16['y_stop'], KY16['y_stop'] + 16.0, (KY16_PCB_TOP,), 49.6)
    adds += f; cuts += c
    # retention bumps at the open end of every groove (0.35 mm)
    # RTC slot: fins along X, PCB slides in along X
    for s in (-1, 1):
        adds.append(bx(RTC['x'] - 12, RTC['x'] + 12, RTC['y'] + s * 11.4, RTC['y'] + s * 13.0, 52.2, Z_LID + 0.01))
        zg0, zg1 = RTC_PCB_TOP - E_T - 0.15, RTC_PCB_TOP + 0.15
        cuts.append(bx(RTC['x'] - 9.5, RTC['x'] + 9.5, RTC['y'] + s * 11.39, RTC['y'] + s * 12.6, zg0, zg1))
        for e in (-1, 1):   # 0.35 mm detent ridge near each end
            cuts.append(bx(RTC['x'] + e * 9.4, RTC['x'] + e * 10.6, RTC['y'] + s * 11.39, RTC['y'] + s * (12.6 - 0.35), zg0, zg1))
            cuts.append(bx(RTC['x'] + e * 10.5, RTC['x'] + e * 13, RTC['y'] + s * 11.39, RTC['y'] + s * 12.6, zg0, zg1))
    # harness tie point under the lid (back centre)
    s_, c_ = tie_loop(0, 0, 0, 0)
    adds.append(Pos(0, 31, Z_LID) * Rot(180, 0, 0) * s_)
    cuts.append(Pos(0, 31, Z_LID) * Rot(180, 0, 0) * c_)
    for a in adds:
        lid = lid + a
    # screws (countersunk M3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(countersink(sx * PIL[0], sy * PIL[1], Z_TOP, depth=10))
    # mute key hole
    cuts.append(cyl(BTN_XY[0], BTN_XY[1], Z_LID - 6, Z_TOP + 1, CAP_HOLE))
    # LED window
    if led_window == "thin":
        cuts.append(cyl(LED_XY[0], LED_XY[1], Z_LID - 6, Z_TOP - 0.6, 10.0))
    else:
        cuts.append(cyl(LED_XY[0], LED_XY[1], Z_LID - 6, Z_TOP + 1, 5.4))
    # top engraving: moon + name + MUTE
    eng = 0.6
    cuts.append(moon_icon(-8.5, -24.0, Z_TOP - eng, eng + 0.1, d=10.0, rot=-20))
    cuts.append(text_solid("SleepGuardian", 7.0, 28.5, -24.0, Z_TOP - eng, eng + 0.1))
    cuts.append(text_solid("MUTE", 3.0, BTN_XY[0], BTN_XY[1] - 8.8, Z_TOP - 0.5, 0.6))
    for c in cuts:
        lid = lid - c
    return lid


# ------------------------------------------------------------------ small printed parts
def build_cap(variant=1):
    """Mute key cap. variant 1/2/3 = bottom at z 59.6 / 58.9 / 58.2 (in assembly)."""
    bottom = {1: 59.6, 2: 58.9, 3: 58.2}[variant]
    top = Z_TOP + 1.0
    length = top - bottom
    cap = cyl(0, 0, 0, length, CAP_D) + cyl(0, 0, 0, 1.0, 13.0)
    try:
        cap = chamfer(cap.edges().group_by(Axis.Z)[-1], 0.6)
    except Exception:
        pass
    # id dots on the flange underside
    for i in range(variant):
        cap = cap - cyl(-3 + 3 * i, 4.8, -0.1, 0.4, 1.2)
    return cap, bottom


def build_esp_bar():
    """Hold-down bar for the flipped ESP32 (sits on the PCB, 2 x M2.5 into the corner posts)."""
    z0, z1 = Z_EPCB1, Z_EPCB1 + 2.5
    bar = bx(-60.0, X_E1 + 0.2, Y_E - 6.0, Y_E + 6.0, z0, z1)
    # tongue into the wall slot; raised underside so thick USB plugs (<= 8 mm) still pass below
    bar = bar + bx(-XI - 1.2, -59.9, Y_E - 3.0, Y_E + 3.0, 12.4, z1)
    bar = bar + bx(X_E1 + 0.6, X_E1 + 3.6, Y_E - 14.8, Y_E + 14.8, z0, z1)
    bar = bar + bx(X_E1 - 1.0, X_E1 + 3.6, Y_E - 6.0, Y_E + 6.0, z0, z1)
    for sy in (-1, 1):
        bar = bar - cyl(X_E1 + 2.1, Y_E + sy * 12.4, z0 - 1, z1 + 1, M25_CLEAR)
    # paper pin-label bed (0.3 mm)
    bar = bar - bx(-59.6, X_E1 - 0.5, Y_E - 4.9, Y_E + 4.9, z1 - 0.3, z1 + 1)
    return bar


def build_mic_cassette():
    wc, x = 22.0, MIC['x']
    y0 = YF
    body = bx(x - wc / 2, x + wc / 2, y0, y0 + CAS_T, FLOOR + 0.2, CAS_TOP)
    tongue = bx(x - wc / 2 - 2.0, x + wc / 2 + 2.0, y0, y0 + 1.6, FLOOR + 0.2, CAS_TOP)
    cas = body + tongue
    # pressure pads on the back of the tongue (take up rail clearance)
    for s in (-1, 1):
        cas = cas + bx(x + s * (wc / 2 + 0.6), x + s * (wc / 2 + 1.8), y0 + 1.6, y0 + 1.95, MIC['z'] - 6, MIC['z'] + 6)
    # pocket for the round PCB (protrudes 0.3 mm towards the wall ring)
    pocket = Pos(x, y0 - 0.01, MIC['z']) * Rot(-90, 0, 0) * Cylinder(15.6 / 2, 1.9 + 0.01, align=CENTER_MIN)
    window = Pos(x, y0 + CAS_T / 2, MIC['z']) * Rot(90, 0, 0) * extrude(RectangleRounded(12.0, 9.0, 2.0), amount=CAS_T, both=True)
    cas = cas - pocket - window
    cas = cas - Pos(x, y0 + CAS_T - 0.4, 40.5) * Rot(90, 0, 180) * text_solid("MIC", 3.5, 0, 0, 0, 0.5)
    return cas


def build_radar_cassette(tilt_deg=0.0):
    wc, x = 30.0, RAD['x']
    y0 = YF
    body = bx(x - wc / 2, x + wc / 2, y0, y0 + CAS_T, FLOOR + 0.2, CAS_TOP)
    tongue = bx(x - wc / 2 - 2.0, x + wc / 2 + 2.0, y0, y0 + 1.6, FLOOR + 0.2, CAS_TOP)
    cas = body + tongue
    for s in (-1, 1):
        cas = cas + bx(x + s * (wc / 2 + 0.6), x + s * (wc / 2 + 1.8), y0 + 1.6, y0 + 1.95, RAD['z'] - 6, RAD['z'] + 6)
    pw, ph = RAD['w'] + 0.8, RAD['h'] + 0.8
    zc = RAD['z']
    # pocket (module protrudes 0..0.8 mm into the 1.0 mm deep window recess)
    pocket = Pos(x, y0 - 0.01, zc) * Rot(-90, 0, 0) * Pos(0, 0, 0) * extrude(Rectangle(pw, ph), amount=0.8 + 0.01)
    window = bx(x - pw / 2, x + pw / 2, y0 - 1, y0 + CAS_T + 1, zc - ph / 2, zc + ph / 2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            window = window - bx(x + sx * pw / 2, x + sx * (pw / 2 - 3.0), y0 + 0.8, y0 + CAS_T + 2, zc + sz * ph / 2, zc + sz * (ph / 2 - 3.0))
    if abs(tilt_deg) > 0.01:
        # rotate the module seat about its lower edge: top edge moves away from the wall (aims down)
        piv = Location((x, y0, zc - ph / 2))
        rot = Location((0, 0, 0), (1, 0, 0), -tilt_deg)
        pocket = piv * rot * piv.inverse() * pocket
        window = piv * rot * piv.inverse() * window
        # make sure the tilted seat stays open at the wall side
        window = window + bx(x - pw / 2, x + pw / 2, y0 - 1, y0 + 2.9, zc - ph / 2, zc + ph / 2 + 3)
    cas = cas - pocket - window
    label = "RADAR %d" % round(tilt_deg) if tilt_deg else "RADAR 0"
    cas = cas - Pos(x, y0 + CAS_T - 0.4, 42.0) * Rot(90, 0, 180) * text_solid(label, 3.2, 0, 0, 0, 0.5)
    return cas


def build_imu_plate():
    cx, cy = IMU_C
    z0 = FLOOR + 3.0
    z1 = z0 + 3.0
    plate = rr(cx, cy - 2.5, 30.0, 26.0, 3.0, z0, z1)
    # standoffs at the GY-521 holes (2.5 mm from the front edge, spacing 15.3)
    hy = cy - IMU_D / 2 + 2.5
    so = []
    for sx in (-1, 1):
        so.append(cyl(cx + sx * 7.65, hy, z1 - 0.01, z1 + 5.0, 6.0))
    # support block under the pin row (back edge), tails rest on it
    pin_y = cy + IMU_D / 2 - 1.3
    so.append(bx(cx - 9.0, cx + 9.0, pin_y - 2.0, pin_y + 2.0, z1 - 0.01, z1 + 5.0 - 1.4 - 0.2))
    for s in so:
        plate = plate + s
    # slotted M2.5 pilots (+-0.8 mm along X) - tolerant to hole spacing
    for sx in (-1, 1):
        plate = plate - Pos(cx + sx * 7.65, hy, z1 - 2) * extrude(SlotOverall(2.2 + 1.6, M25_PILOT), amount=8)
    # M3 countersunk screws into the floor bosses
    for sx in (-1, 1):
        plate = plate - countersink(cx + sx * 11.5, cy - 11.5, z1, d_head=6.4, depth=6)
    plate = plate - text_solid("IMU  pins up", 2.6, cx, cy + 6.5 - 0.0, z1 - 0.4, 0.5)
    return plate


# ------------------------------------------------------------------ dummy components (fit checks + preview)
def dummies():
    d = {}
    # ESP32 flipped
    pcb = bx(X_E0, X_E1, Y_E - E_W / 2, Y_E + E_W / 2, Z_EPCB0, Z_EPCB1)
    usb = None
    for s in (-1, 1):
        u = bx(X_E0 - E_USB_PROT, X_E0 - E_USB_PROT + E_USB_L, Y_E + s * E_USB_DY - E_USB_W / 2, Y_E + s * E_USB_DY + E_USB_W / 2, Z_EPCB0 - E_USB_H, Z_EPCB0)
        usb = u if usb is None else usb + u
    mod = bx(X_E1 - E_MOD_L, X_E1, Y_E - 9, Y_E + 9, Z_EPCB0 - E_MOD_H, Z_EPCB0)
    ant = bx(X_E1, X_E1 + E_ANT, Y_E - 9, Y_E + 9, Z_EPCB0 - 0.8, Z_EPCB0)
    hdr = None
    for s in (-1, 1):
        h = bx(X_E0 + 1.9 - 1.27, X_E1 - 1.8 + 1.27, Y_E + s * E_ROW - 1.27, Y_E + s * E_ROW + 1.27, Z_EPCB1, Z_EPCB1 + 2.5)
        hdr = h if hdr is None else hdr + h
    d['esp32'] = pcb + usb + mod + ant + hdr
    # Dupont housings standing on both rows (worst case: every pin used)
    dup = None
    for s in (-1, 1):
        h = bx(X_E0 + 1.9 - 1.27, X_E1 - 1.8 + 1.27, Y_E + s * E_ROW - 1.27, Y_E + s * E_ROW + 1.27, Z_EPCB1 + 2.5, Z_EPCB1 + 2.5 + 14.0)
        dup = h if dup is None else dup + h
    d['esp32_dupont'] = dup
    zc = Z_EPCB0 - E_USB_H / 2
    d['usb_plug'] = bx(-L / 2 - 25, X_E0 - E_USB_PROT, Y_E - E_USB_DY - USB_OV_W / 2, Y_E - E_USB_DY + USB_OV_W / 2, zc - USB_OV_H / 2, zc + USB_OV_H / 2)
    # hub
    d['hub'] = bx(HUB['x0'], HUB['x1'], HUB['y0'], HUB['y1'], FLOOR, FLOOR + HUB['h'])
    # IMU (flipped, pins up) + housings
    z_imu = FLOOR + 3.0 + 3.0 + 5.0
    cx, cy = IMU_C
    imu = bx(cx - IMU_W / 2, cx + IMU_W / 2, cy - IMU_D / 2, cy + IMU_D / 2, z_imu, z_imu + 1.6)
    imu = imu + bx(cx - 3, cx + 3, cy - 3, cy + 3, z_imu - 1.2, z_imu)   # chip side down
    d['imu'] = imu
    d['imu_dupont'] = bx(cx - 10.2, cx + 10.2, cy + IMU_D / 2 - 2.6, cy + IMU_D / 2, z_imu + 1.6, z_imu + 1.6 + 2.5 + 14)
    # mic (round) + housings behind it
    yb = YF + 0.3
    d['mic'] = Pos(MIC['x'], yb, MIC['z']) * Rot(-90, 0, 0) * Cylinder(MIC['d'] / 2, 1.6, align=CENTER_MIN)
    d['mic_dupont'] = bx(MIC['x'] - 4, MIC['x'] + 4, yb + 1.6, yb + 1.6 + 2.5 + 14, MIC['z'] - 3, MIC['z'] + 3)
    # radar
    yr = YF - 0.6
    d['radar'] = bx(RAD['x'] - 11, RAD['x'] + 11, yr, yr + 1.2, RAD['z'] - 8, RAD['z'] + 8)
    d['radar_dupont'] = bx(RAD['x'] - 6.4, RAD['x'] + 6.4, yr + 1.2, yr + 1.2 + 2.5 + 14, RAD['z'] - 6.5, RAD['z'] - 3.5)
    # KY-004 (component side up) + switch + horizontal housings at the back
    t4 = KY4_PCB_TOP[0]
    k4 = bx(KY4['x'] - KY4['w'] / 2, KY4['x'] + KY4['w'] / 2, KY4['y_stop'], KY4['y_stop'] + KY4['l'], t4 - E_T, t4)
    k4 = k4 + bx(BTN_XY[0] - 3, BTN_XY[0] + 3, BTN_XY[1] - 3, BTN_XY[1] + 3, t4, t4 + 3.5) + cyl(BTN_XY[0], BTN_XY[1], t4 + 3.5, t4 + 5.0, 3.5)
    d['ky004'] = k4
    y_end = KY4['y_stop'] + KY4['l']
    d['ky004_dupont'] = bx(KY4['x'] - 3.9, KY4['x'] + 3.9, y_end + 2.5, y_end + 2.5 + 14, t4 - E_T - 1.3, t4 - E_T + 1.3)
    t16 = KY16_PCB_TOP
    k16 = bx(KY16['x'] - KY16['w'] / 2, KY16['x'] + KY16['w'] / 2, KY16['y_stop'], KY16['y_stop'] + KY16['l'], t16 - E_T, t16)
    k16 = k16 + cyl(LED_XY[0] + 1.15, LED_XY[1], t16, t16 + 8.6, 5.0)
    d['ky016'] = k16
    y_end = KY16['y_stop'] + KY16['l']
    d['ky016_dupont'] = bx(KY16['x'] - 5.1, KY16['x'] + 5.1, y_end + 2.5, y_end + 2.5 + 14, t16 - E_T - 1.3, t16 - E_T + 1.3)
    # RTC: battery side up (to the lid), headers at both ends, housings at the -X end
    tr = RTC_PCB_TOP
    rtc = bx(RTC['x'] - RTC['l'] / 2, RTC['x'] + RTC['l'] / 2, RTC['y'] - RTC['w'] / 2, RTC['y'] + RTC['w'] / 2, tr - E_T, tr)
    rtc = rtc + cyl(RTC['x'] + 4, RTC['y'], tr, tr + 4.5, 21.0)
    d['rtc'] = rtc
    x_end = RTC['x'] - RTC['l'] / 2
    d['rtc_dupont'] = bx(x_end - 2.5 - 14, x_end - 2.5, RTC['y'] - 7.6, RTC['y'] + 7.6, tr - E_T - 3.6, tr - E_T - 1.0)
    return d


def build_all():
    parts = {}
    parts['node_base'] = build_base()
    parts['node_lid'] = build_lid("thin")
    parts['node_lid_ledhole'] = build_lid("hole")
    for v in (1, 2, 3):
        cap, bottom = build_cap(v)
        parts['node_mute_cap_%d' % v] = cap
    parts['node_esp32_bar'] = build_esp_bar()
    parts['node_mic_cassette'] = build_mic_cassette()
    parts['node_radar_cassette_0deg'] = build_radar_cassette(0)
    parts['node_radar_cassette_8deg'] = build_radar_cassette(8)
    parts['node_imu_plate'] = build_imu_plate()
    return parts


if __name__ == "__main__":
    import time
    t = time.time()
    p = build_all()
    for k, v in p.items():
        bb = v.bounding_box()
        print(k, "valid", v.is_valid, "vol %.1f" % v.volume, "bbox", [round(a, 1) for a in (bb.min.X, bb.min.Y, bb.min.Z, bb.max.X, bb.max.Y, bb.max.Z)])
    print("time %.1f s" % (time.time() - t))
