"""SleepGuardian - Gateway enclosure (desk).  build123d, mm.  Prints in PETG.

Layout (top view, front = -Y faces the bed):
  front-left  : Raspberry Pi 5 + Active Cooler (microSD / LED / button end at the FRONT, USB-C out the LEFT wall)
  front-centre: I2C / 3V3 hub = mini breadboard 170
  front-right : ENS160+AHT21 in its own sealed compartment with its own vents (W4)
  back-centre : PCA9685
  back-right  : 12 V power zone = DC jack plate + MP1584EN under a shroud (W9)
  lid         : honeycomb intake over the cooler, BH1750 window, SG90 bracket + flag arm + rest post
"""
import math
from build123d import *
from common import *

# ------------------------------------------------------------------ main sizes (fits a 220 x 220 bed)
L, D, H = 200.0, 140.0, 50.0
WALL, FLOOR, R_OUT = 2.4, 2.4, 10.0
XI, YI = L / 2 - WALL, D / 2 - WALL          # 97.6 x 67.6
LID_T = 3.0
FIT = 0.4
SKIRT_T, SKIRT_H = 1.6, 4.0
PIL = (XI - 5.0, YI - 5.0)                   # 92.6, 62.6
PIL_R = 5.0
PIL_ZLOW = 22.0                              # hanging corner bosses start here (45 deg underside)
Z_LID, Z_TOP = H, H + LID_T

# ------------------------------------------------------------------ Raspberry Pi 5 (official 85 x 56, holes 58 x 49)
PI_X0, PI_Y0 = -XI + 2.0, -YI + 4.5          # PCB corner at USB-C edge / microSD end
PI_SO_H = 6.0                                # standoff height (>= 5)
Z_PI0 = FLOOR + PI_SO_H                      # PCB underside 8.4
Z_PI1 = Z_PI0 + 1.6                          # PCB top 10.0
COOLER_H = 13.7                              # official Active Cooler height above PCB


def pi_xy(u, v):
    """u = along the 85 mm side from the microSD end, v = along the 56 mm side from the USB-C edge."""
    return PI_X0 + v, PI_Y0 + u


PI_HOLES = [pi_xy(u, v) for u in (3.5, 61.5) for v in (3.5, 52.5)]
USB_PI = dict(y=pi_xy(11.2, 0)[1], z=Z_PI1 + 1.6, w=15.0, h=10.0)

# ------------------------------------------------------------------ other boards
HUB = dict(x0=-28.0, x1=19.0, y0=-64.0, y1=-29.0, h=9.5)
ENS_WALL_X, ENS_WALL_Y = 58.4, -30.0         # compartment walls (front-right)
PCA = dict(xc=23.0, yc=50.5, w=62.5, d=25.4, hx=56.0, hy=19.0)
MPC = (78.0, 40.0)                           # MP1584EN centre
JACK = dict(x=72.0, z=22.0)
BH = dict(x=46.0, y=-46.0)                   # BH1750 (under lid)
SERVO = dict(xs=70.0, ys=40.0)               # bracket front face (Y) and centre (X)
REST_X = None                                # computed


def corner_bosses():
    inner = rr(0, 0, 2 * XI, 2 * YI, R_OUT - WALL, FLOOR - 0.01, H)
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * PIL[0], sy * PIL[1]
            p = cyl(cx, cy, PIL_ZLOW - 20, H, 2 * PIL_R)
            p = p + bx(cx - sx * PIL_R, sx * (XI + 1), cy, sy * (YI + 1), PIL_ZLOW - 20, H)
            p = p + bx(cx, sx * (XI + 1), cy - sy * PIL_R, sy * (YI + 1), PIL_ZLOW - 20, H)
            # 45 deg underside: starts at the wall corner at PIL_ZLOW and rises towards the box centre
            ang = math.degrees(math.atan2(-sy, -sx))
            cut = Pos(sx * XI, sy * YI, PIL_ZLOW) * Rot(0, 0, ang) * Rot(0, -45, 0) * Box(200, 200, 200, align=(Align.CENTER, Align.CENTER, Align.MAX))
            p = (p - cut) & inner
            out.append(p)
    return out


def boss_cuts():
    cuts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * PIL[0], sy * PIL[1]
            ang = math.degrees(math.atan2(-cy, -cx))
            cuts.append(hybrid_screw_cut(cx, cy, H, ang, below=5.0))
    return cuts


def pi_standoffs():
    s, c = [], []
    for (x, y) in PI_HOLES:
        s.append(cyl(x, y, FLOOR - 0.01, Z_PI0, 7.0))
        c.append(cyl(x, y, FLOOR - 1.4, Z_PI0 + 0.1, M25_PILOT))
    return s, c


def pca_standoffs():
    s, c = [], []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = PCA['xc'] + sx * PCA['hx'] / 2, PCA['yc'] + sy * PCA['hy'] / 2
            s.append(Pos(x, y, FLOOR - 0.01) * extrude(SlotOverall(10.0, 7.0), amount=6.0 + 0.01))
            # slotted pilot: +-1.5 mm along X (hole spacing differs between PCA9685 clones)
            c.append(Pos(x, y, FLOOR - 1.2) * extrude(SlotOverall(M25_PILOT + 3.0, M25_PILOT), amount=8))
    return s, c


def guides(x0, x1, y0, y1, clr=0.8, t=1.2, leg=7.0, h=4.0):
    s = []
    x0, x1, y0, y1 = x0 - clr, x1 + clr, y0 - clr, y1 + clr
    for (cx, sx) in ((x0, 1), (x1, -1)):
        for (cy, sy) in ((y0, 1), (y1, -1)):
            s.append(bx(cx - sx * t, cx + sx * leg, cy - sy * t, cy, FLOOR - 0.01, FLOOR + h))
            s.append(bx(cx - sx * t, cx, cy - sy * t, cy + sy * leg, FLOOR - 0.01, FLOOR + h))
    return s


def ens_compartment():
    """Isolated sensor room (front-right) + rails for the sensor sled on the right wall."""
    s, c = [], []
    s.append(bx(ENS_WALL_X, ENS_WALL_X + 1.6, -YI - 0.5, ENS_WALL_Y + 1.6, FLOOR - 0.01, H))
    s.append(bx(ENS_WALL_X, XI + 0.5, ENS_WALL_Y, ENS_WALL_Y + 1.6, FLOOR - 0.01, H))
    # wire pass-through at the top of the inner wall (towards the hub)
    c.append(bx(ENS_WALL_X - 1, ENS_WALL_X + 2.6, -46.0, -36.0, H - 9.0, H + 1))
    # sled rails (vertical C-rails on the right wall, sled 30 wide)
    yc, wc = -45.0, 25.0
    for sgn in (-1, 1):
        s.append(bx(XI + 0.5, XI - 9.0, yc + sgn * (wc / 2 + 0.4), yc + sgn * (wc / 2 + 2.0), FLOOR - 0.01, 40.0))
        s.append(bx(XI - 7.4, XI - 9.0, yc + sgn * (wc / 2 - 2.0), yc + sgn * (wc / 2 + 2.0), FLOOR - 0.01, 40.0))
    # vents: right wall + front wall of the compartment
    for i in range(4):
        y = -60.0 + i * 6.5
        c.append(slot_x(XI - 1, XI + WALL + 1, y, 26.0, 3.0, 26.0))
    for i in range(4):
        x = 68.0 + i * 6.5
        c.append(slot_y(x, -YI - WALL - 1, -YI + 1, 26.0, 3.0, 26.0))
    return s, c


def dc_frame():
    """Vertical rails on the back wall that take a sliding DC-jack plate."""
    s, c = [], []
    x0, x1 = JACK['x'] - 13.0, JACK['x'] + 13.0          # plate 26 wide
    yw = YI
    for sgn, xe in ((-1, x0), (1, x1)):
        s.append(bx(xe + sgn * 0.4, xe + sgn * 2.0, yw + 0.5, yw - 4.4, FLOOR - 0.01, H - 4.5))
        s.append(bx(xe - sgn * 2.0, xe + sgn * 2.0, yw - 2.8, yw - 4.4, FLOOR - 0.01, H - 4.5))
    c.append(slot_y(JACK['x'], yw - 1, yw + WALL + 1, JACK['z'], 20.0, 22.0, r=3.0))
    return s, c


def mp1584_holder():
    s = []
    x, y = MPC
    w, d = 22.0 + 1.0, 17.0 + 1.0
    t, h = 1.6, FLOOR + 3.5
    # three low walls, corners left open for the soldered wires
    s.append(bx(x - w / 2 + 3, x + w / 2 - 3, y - d / 2 - t, y - d / 2, FLOOR - 0.01, h))
    s.append(bx(x - w / 2 + 3, x + w / 2 - 3, y + d / 2, y + d / 2 + t, FLOOR - 0.01, h))
    s.append(bx(x + w / 2, x + w / 2 + t, y - d / 2 + 3, y + d / 2 - 3, FLOOR - 0.01, h))
    s.append(bx(x - w / 2 - t, x - w / 2, y - d / 2 + 3, y + d / 2 - 3, FLOOR - 0.01, h))
    # board rests on 4 small pads (2 mm) so wires under the pads are not crushed
    for sx in (-1, 1):
        for sy in (-1, 1):
            s.append(bx(x + sx * (w / 2 - 5), x + sx * (w / 2 - 1.5), y + sy * (d / 2 - 4), y + sy * (d / 2 - 1), FLOOR - 0.01, FLOOR + 2.0))
    return s


def shroud_bosses():
    s, c = [], []
    for (x, y) in ((62.0, 26.0), (92.0, 26.0)):
        s.append(cyl(x, y, FLOOR - 0.01, FLOOR + 3.0, 8.0))
        c.append(cyl(x, y, 0.6, FLOOR + 3.2, M3_PILOT))
    return s, c


def wall_clip_x(xw_sign, a0, a1, z0=14.0, z1=40.0, depth=5.0, gap=3.4):
    t = 1.4
    parts = []
    xw = xw_sign * XI
    for yy in (a0, a1 - t):
        parts.append(bx(xw + xw_sign * 0.5, xw - xw_sign * depth, yy, yy + t, z0, z1))
    lip = ((a1 - a0) - 2 * t - gap) / 2
    parts.append(bx(xw - xw_sign * (depth - t), xw - xw_sign * depth, a0, a0 + t + lip, z0, z1))
    parts.append(bx(xw - xw_sign * (depth - t), xw - xw_sign * depth, a1 - t - lip, a1, z0, z1))
    return parts


def wall_clip_y(yw_sign, a0, a1, z0=14.0, z1=40.0, depth=5.0, gap=3.4):
    t = 1.4
    parts = []
    yw = yw_sign * YI
    for xx in (a0, a1 - t):
        parts.append(bx(xx, xx + t, yw + yw_sign * 0.5, yw - yw_sign * depth, z0, z1))
    lip = ((a1 - a0) - 2 * t - gap) / 2
    parts.append(bx(a0, a0 + t + lip, yw - yw_sign * (depth - t), yw - yw_sign * depth, z0, z1))
    parts.append(bx(a1 - t - lip, a1, yw - yw_sign * (depth - t), yw - yw_sign * depth, z0, z1))
    return parts


def build_base():
    base = shell_box(L, D, H, WALL, FLOOR, R_OUT, chamfer_bottom=0.8)
    add, cuts = [], []
    add += corner_bosses()
    s, c = pi_standoffs(); add += s; cuts += c
    s, c = pca_standoffs(); add += s; cuts += c
    add += guides(HUB['x0'], HUB['x1'], HUB['y0'], HUB['y1'])
    s, c = ens_compartment(); add += s; cuts += c
    s, c = dc_frame(); add += s; cuts += c
    add += mp1584_holder()
    s, c = shroud_bosses(); add += s; cuts += c
    # cable clips + tie anchors (I2C route hub -> PCA9685 runs up the middle)
    add += wall_clip_y(-1, 26.0, 36.0)                     # front wall, between hub and sensor room
    add += wall_clip_y(1, -72.0, -62.0)                    # back wall, behind the Pi
    add += wall_clip_y(1, -30.0, -20.0)
    tie_cuts = []
    for (x, y, a) in ((-24.0, -20.0, 0), (-24.0, 4.0, 0), (-8.0, 26.0, 90), (30.0, -20.0, 0), (45.0, 10.0, 90), (-60.0, 36.0, 0)):
        s_, c_ = tie_loop(x, y, FLOOR, a)
        add.append(s_); tie_cuts.append(c_)
    for a in add:
        base = base + a
    cuts += boss_cuts() + tie_cuts
    # Pi USB-C (left wall) + front window (microSD / power LED / button) + exhaust vents
    cuts.append(slot_x(-XI - WALL - 1, -XI + 1, USB_PI['y'], USB_PI['z'], USB_PI['w'], USB_PI['h'], r=2.5))
    fx0, fx1 = pi_xy(0, 6.0)[0], pi_xy(0, 44.0)[0]
    cuts.append(slot_y((fx0 + fx1) / 2, -YI - WALL - 1, -YI + 1, 9.6, fx1 - fx0, 10.0, r=2.5))
    for i in range(9):
        y = -36.0 + i * 6.0
        cuts.append(slot_x(-XI - WALL - 1, -XI + 1, y, 28.0, 3.0, 24.0))
    # floor labels
    eng = 0.4
    cuts.append(text_solid("I2C HUB  3V3 | GND | SDA | SCL", 3.0, (HUB['x0'] + HUB['x1']) / 2, HUB['y1'] + 4.6, FLOOR - eng, eng + 0.1))
    cuts.append(text_solid("RASPBERRY PI 5", 4.0, pi_xy(42.5, 28)[0], 26.0, FLOOR - eng, eng + 0.1))
    cuts.append(text_solid("PCA9685", 3.5, PCA['xc'], PCA['yc'] - PCA['d'] / 2 - 5.0, FLOOR - eng, eng + 0.1))
    cuts.append(text_solid("ENS160+AHT21", 3.0, 78.0, -34.5, FLOOR - eng, eng + 0.1))
    cuts.append(text_solid("12V ZONE", 3.0, 78.0, 21.0, FLOOR - eng, eng + 0.1))
    cuts.append(wall_text("12V DC IN", 4.0, 'back', JACK['x'], JACK['z'] + 16.0, wall_pos=D / 2))
    cuts.append(wall_text("PI 5  USB-C", 3.6, 'left', USB_PI['y'], USB_PI['z'] + 9.0, wall_pos=-L / 2))
    cuts.append(wall_text("microSD  |  PWR LED", 3.4, 'front', (fx0 + fx1) / 2, 19.0, wall_pos=-D / 2))
    cuts.append(wall_text("AIR", 3.4, 'right', -48.0, 44.0, wall_pos=L / 2))
    # bottom: feet rings + name
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(cyl(sx * 84, sy * 54, -0.1, 0.4, 13.0) - cyl(sx * 84, sy * 54, -0.2, 0.5, 11.0))
    cuts.append(Rot(0, 180, 0) * text_solid("SleepGuardian  Gateway  G31", 6.0, 0, 6, -0.5, 0.6))
    cuts.append(Rot(0, 180, 0) * text_solid("PETG  0.2 mm  -  front faces the bed", 3.6, 0, -6, -0.5, 0.6))
    for c in cuts:
        base = base - c
    return base


# ------------------------------------------------------------------ lid
GRILLE = dict(x0=pi_xy(0, 8)[0], x1=pi_xy(0, 49)[0], y0=pi_xy(10, 0)[1], y1=pi_xy(74, 0)[1])
SERVO_CABLE = (46.0, 47.0)
BRK_SCREWS = [(SERVO['xs'] - 17.0, SERVO['ys'] + 4.0), (SERVO['xs'] + 17.0, SERVO['ys'] + 4.0)]
# SG90 geometry
SG = dict(L=22.8, W=12.2, H=22.7, tab_span=32.3, tab_t=2.5, tab_from_top=4.3, hole_dx=13.9, shaft_dx=-5.5)
Z_AXIS = Z_TOP + 3.0 + 2.0 + SG['W'] / 2 + 0.5     # servo shaft height above the lid
AXIS_X = SERVO['xs'] + SG['shaft_dx']
ARM_Y = SERVO['ys'] - SG['tab_t'] - SG['tab_from_top'] - 7.5   # front face of horn ~ arm plane
ARM_LEN = 120.0
REST_X = AXIS_X - 100.0


def build_lid(kind="printed"):
    lid = rr(0, 0, L, D, R_OUT, Z_LID, Z_TOP)
    try:
        lid = chamfer(lid.edges().group_by(Axis.Z)[-1], 1.0)
    except Exception:
        pass
    sk_o = rr(0, 0, 2 * XI - 2 * FIT, 2 * YI - 2 * FIT, R_OUT - WALL - FIT, Z_LID - SKIRT_H, Z_LID + 0.01)
    sk_i = rr(0, 0, 2 * XI - 2 * FIT - 2 * SKIRT_T, 2 * YI - 2 * FIT - 2 * SKIRT_T, R_OUT - WALL - FIT - SKIRT_T, Z_LID - SKIRT_H - 1, Z_LID + 1)
    skirt = sk_o - sk_i
    for sx in (-1, 1):
        for sy in (-1, 1):
            skirt = skirt - bx(sx * (PIL[0] - PIL_R - 0.8), sx * (XI + 1), sy * (PIL[1] - PIL_R - 0.8), sy * (YI + 1), Z_LID - SKIRT_H - 1, Z_LID + 0.02)
    # notches where the sensor-room walls and DC rails meet the outer walls
    skirt = skirt - bx(ENS_WALL_X - 0.8, ENS_WALL_X + 2.4, -YI - 1, -YI + 4, Z_LID - SKIRT_H - 1, Z_LID + 0.02)
    skirt = skirt - bx(XI - 4, XI + 1, ENS_WALL_Y - 0.8, ENS_WALL_Y + 2.4, Z_LID - SKIRT_H - 1, Z_LID + 0.02)
    skirt = skirt - bx(JACK['x'] - 16.0, JACK['x'] + 16.0, YI - 5.0, YI + 1, Z_LID - SKIRT_H - 1, Z_LID + 0.02)
    lid = lid + skirt
    cuts = []
    # BH1750 cradle under the lid (board slides in along X, sensor up), window above
    bh_w = 14.5
    for sgn in (-1, 1):
        lid = lid + bx(BH['x'] - 10, BH['x'] + 10, BH['y'] + sgn * (bh_w / 2), BH['y'] + sgn * (bh_w / 2 + 1.6), Z_LID - 7.5, Z_LID + 0.01)
        cuts.append(bx(BH['x'] - 11, BH['x'] + 11, BH['y'] + sgn * (bh_w / 2 - 0.01), BH['y'] + sgn * (bh_w / 2 + 1.2), Z_LID - 4.0 - 1.75, Z_LID - 4.0 + 0.15))
    lid = lid + bx(BH['x'] + 10, BH['x'] + 11.6, BH['y'] - bh_w / 2 - 1.6, BH['y'] + bh_w / 2 + 1.6, Z_LID - 7.5, Z_LID + 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(countersink(sx * PIL[0], sy * PIL[1], Z_TOP, depth=10))
    # cooler intake grille (honeycomb)
    g, n, area = honeycomb((GRILLE['x0'] + GRILLE['x1']) / 2, (GRILLE['y0'] + GRILLE['y1']) / 2,
                           GRILLE['x1'] - GRILLE['x0'], GRILLE['y1'] - GRILLE['y0'], cell=6.5, rib=1.8, z0=Z_LID - 1, z1=Z_TOP + 1)
    cuts.append(g)
    # BH1750 light window (8 x 12 slot covers +-2 mm placement error)
    cuts.append(Pos(BH['x'], BH['y'], Z_LID - 1) * extrude(SlotOverall(12.0, 8.0), amount=LID_T + 2))
    # servo bracket screws (M3 + nut under lid), servo cable hole, rest post screw
    for (x, y) in BRK_SCREWS:
        cuts.append(cyl(x, y, Z_LID - 1, Z_TOP + 1, M3_CLEAR))
    cuts.append(Pos(SERVO_CABLE[0], SERVO_CABLE[1], Z_LID - 1) * extrude(RectangleRounded(10.0, 6.0, 1.5), amount=LID_T + 2))
    cuts.append(cyl(REST_X, ARM_Y - 1.5, Z_LID - 1, Z_TOP + 1, M3_CLEAR))
    # name + mark
    eng = 0.6
    cuts.append(moon_icon(-30.0, -56.0, Z_TOP - eng, eng + 0.1, d=11.0, rot=-20))
    cuts.append(text_solid("SleepGuardian", 8.0, 15.0, -56.0, Z_TOP - eng, eng + 0.1))
    cuts.append(text_solid("LIGHT", 3.0, BH['x'], BH['y'] - 7.5, Z_TOP - 0.5, 0.6))
    cuts.append(text_solid("AIR IN", 3.0, (GRILLE['x0'] + GRILLE['x1']) / 2, GRILLE['y0'] - 4.0, Z_TOP - 0.5, 0.6))
    for c in cuts:
        lid = lid - c
    return lid, area


def lid_outline_sketch():
    """2D outline + holes for a laser-cut 3 mm clear acrylic lid (same hole pattern)."""
    sk = RectangleRounded(L, D, R_OUT)
    holes = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            holes.append(Pos(sx * PIL[0], sy * PIL[1]) * Circle(M3_CLEAR / 2))
    # intake: 3 x 4 grid of 9 mm holes over the cooler
    gx = [(GRILLE['x0'] + GRILLE['x1']) / 2 + dx for dx in (-13, 0, 13)]
    gy = [(GRILLE['y0'] + GRILLE['y1']) / 2 + dy for dy in (-21, -7, 7, 21)]
    for x in gx:
        for y in gy:
            holes.append(Pos(x, y) * Circle(4.5))
    for (x, y) in BRK_SCREWS:
        holes.append(Pos(x, y) * Circle(M3_CLEAR / 2))
    holes.append(Pos(*SERVO_CABLE) * RectangleRounded(10.0, 6.0, 1.5))
    holes.append(Pos(REST_X, ARM_Y - 1.5) * Circle(M3_CLEAR / 2))
    holes.append(Pos(BH['x'] + 14.0, BH['y']) * Circle(M3_CLEAR / 2))   # BH1750 hangs from a screw + spacer
    out = sk
    for h in holes:
        out = out - h
    return out


# ------------------------------------------------------------------ separate parts
def build_dc_plate(hole_d):
    w, h, t = 26.0 - 0.8, H - 4.5 - FLOOR - 0.5, 2.4
    z0 = FLOOR + 0.3
    p = bx(-w / 2, w / 2, 0, t, z0, z0 + h)
    p = p - cyl_y(0, -1, t + 1, JACK['z'], hole_d)
    p = p - Pos(0, -0.01, JACK['z'] + hole_d / 2 + 4.5) * Rot(90, 0, 0) * text_solid("12V", 4.0, 0, 0, 0, 0.6, mirror=True)
    p = p - Pos(0, t + 0.01, JACK['z'] - hole_d / 2 - 5.0) * Rot(-90, 0, 0) * text_solid("%g mm" % hole_d, 3.0, 0, 0, 0, 0.6)
    # finger tab at the top
    p = p + bx(-6, 6, 0, t, z0 + h, z0 + h + 3.0) - cyl_y(0, -1, t + 1, z0 + h + 0.5, 6.0)
    return p


def build_shroud():
    x0, x1, y0, y1, ztop = ENS_WALL_X + 2.0, XI - 0.6, 21.5, JACK['x'] * 0 + YI - 4.8, 32.0
    t = 1.8
    outer = bx(x0, x1, y0, y1, FLOOR + 0.2, ztop)
    inner = bx(x0 + t, x1 - t, y0 + t, y1 + 3, FLOOR, ztop - t)
    sh = outer - inner
    # ears for the two M3 screws
    for (x, y) in ((62.0, 26.0), (92.0, 26.0)):
        # full-height screw tubes (no overhang when printed top-down); screw head sits at z = FLOOR+6
        sh = sh + cyl(x, y, FLOOR + 3.0, ztop, 11.0)
        sh = sh - cyl(x, y, FLOOR + 6.0, ztop + 1, 7.0)
        sh = sh - countersink(x, y, FLOOR + 6.0, d_head=6.4, depth=8)
    # trimpot access + wire exits (towards PCA9685) + DC rails clearance
    sh = sh - Pos(MPC[0], MPC[1], ztop - t - 1) * extrude(SlotOverall(16.0, 9.0), amount=t + 2)
    sh = sh - bx(x0 - 1, x0 + t + 1, 34.0, 56.0, FLOOR, 16.0)
    sh = sh - bx(JACK['x'] - 15.5, JACK['x'] + 15.5, YI - 6.0, YI + 3, FLOOR, ztop + 1)
    sh = sh - (cyl(PIL[0], PIL[1], PIL_ZLOW - 6, ztop + 1, 2 * PIL_R + 4.0) + bx(PIL[0] - 1, XI + 2, PIL[1] - 1, YI + 2, PIL_ZLOW - 6, ztop + 1))
    for (x, y) in ((62.0, 26.0), (92.0, 26.0)):
        sh = sh - cyl(x, y, FLOOR - 1, FLOOR + 3.0 + 0.05, 8.8)       # clear the floor bosses under the ears
    sh = sh - text_solid("12V -> 5V  SERVO POWER", 3.2, (x0 + x1) / 2, (y0 + y1) / 2 - 9.0, ztop - 0.5, 0.6)
    sh = sh - text_solid("trim 5.0-5.2V", 2.8, MPC[0], MPC[1] + 7.5, ztop - 0.5, 0.6)
    return sh


def build_ens_sled():
    """Frame that slides into the rails in the sensor room. Zip-tie the ENS160+AHT21 board on the
    WALL side (sensor facing the vents); its header + Dupont housings pass through the window."""
    w, hgt, t = 25.0 - 0.8, 34.0, 2.0
    z0 = FLOOR + 0.2
    fr = bx(-t, 0, -w / 2, w / 2, z0, z0 + hgt)                 # x: -t..0 (0 = wall side)
    zc = z0 + hgt / 2 + 3.0
    fr = fr - bx(-t - 1, 1, -8.0, 8.0, zc - 11.0, zc + 11.0)    # window for pins/housings
    for dy in (-10.2, 10.2):
        for dz in (-6.0, 6.0):
            fr = fr - Pos(-t / 2, dy, zc + dz) * Rot(0, 90, 0) * extrude(SlotOverall(5.0, 2.0), amount=t + 2, both=True)
    for dz in (-14.0, 14.0):
        for dy in (-5.0, 5.0):
            fr = fr - Pos(-t / 2, dy, zc + dz) * Rot(0, 90, 0) * Rot(0, 0, 90) * extrude(SlotOverall(5.0, 2.0), amount=t + 2, both=True)
    fr = fr - Pos(-t - 0.01, 0, z0 + 4.0) * Rot(0, -90, 0) * Rot(0, 0, -90) * text_solid("SENSOR FACES WALL", 2.4, 0, 0, -0.6, 0.6)
    # finger tab on top
    fr = fr + bx(-t, 0, -6, 6, z0 + hgt - 0.01, z0 + hgt + 6.0)
    fr = fr - cyl_x(-t - 1, 1, 0, z0 + hgt + 3.2, 4.0)
    return Pos(XI - 5.0, -45.0, 0) * fr


def build_servo_bracket():
    xs, ys = SERVO['xs'], SERVO['ys']
    z0 = Z_TOP
    base = bx(xs - 21, xs + 21, ys - 6.0, ys + 9.0, z0, z0 + 3.0)
    plate_h = Z_AXIS + SG['W'] / 2 + 5.0 - z0
    plate = bx(xs - 21, xs + 21, ys, ys + 3.0, z0, z0 + plate_h)
    brk = base + plate
    # gussets behind the plate at both ends
    for sx in (-1, 1):
        tri = Plane.YZ * Polygon((0, 0), (5.9, 0), (0, plate_h - 6.0), align=None)
        g = Pos(xs + sx * 19.6, ys + 3.0, z0 + 3.0) * extrude(tri, amount=1.4, both=True)
        brk = brk + g
    # servo body window and tab screw pilots
    zc = Z_AXIS
    xc_body = AXIS_X - SG['shaft_dx']
    brk = brk - bx(xc_body - (SG['L'] + 0.8) / 2, xc_body + (SG['L'] + 0.8) / 2, ys - 1, ys + 4, zc - (SG['W'] + 0.8) / 2, zc + (SG['W'] + 0.8) / 2)
    for sx in (-1, 1):
        brk = brk - cyl_y(xc_body + sx * SG['hole_dx'], ys - 1, ys + 4, zc, M2_PILOT)
    for (x, y) in BRK_SCREWS:
        brk = brk - countersink(x, y, z0 + 3.0, d_head=6.4, depth=6)
    return brk


def build_flag_arm():
    """Arm + flag in one light part. Print flat: BACK face on the bed (z=0), front (text) up.
    The SG90 single-arm horn lies in a 0.8 mm recess on the back face: fix it with the two
    tiny horn screws or CA glue / thin wire through the 1.4 mm holes, then push onto the spline
    and fit the centre screw through the 5.6 mm hole."""
    t_arm = 3.0
    arm = extrude(Polygon((8.0, -3.0), (8.0, 3.0), (-ARM_LEN, 2.0), (-ARM_LEN, -2.0), align=None), amount=t_arm)
    hub = cyl(0, 0, 0, t_arm + 1.0, 14.0)
    part = arm + hub
    fl = bx(-ARM_LEN, -ARM_LEN + 50.0, 1.5, 36.5, 0, 0.9)
    rim = bx(-ARM_LEN, -ARM_LEN + 50.0, 1.5, 36.5, 0, 1.5) - bx(-ARM_LEN + 2.0, -ARM_LEN + 48.0, 3.5, 34.5, -1, 2)
    part = part + fl + rim
    part = part + text_solid("!", 22.0, -ARM_LEN + 13.0, 19.0, 0.9, 0.7)
    part = part + text_solid("ALERT", 6.0, -ARM_LEN + 32.5, 19.0, 0.9, 0.6)
    # generous horn recess on the back face (single-arm horn, ~20 mm)
    horn = cyl(0, 0, -1, 0.8, 8.4) + Pos(0, 0, -1) * extrude(Polygon((0, -3.6), (0, 3.6), (-18.5, 2.8), (-18.5, -2.8), align=None), amount=1.8)
    part = part - horn
    part = part - cyl(0, 0, -1, t_arm + 2, 5.6)          # horn centre screw access
    for dx in (-8.0, -10.0, -12.0, -14.0, -16.0):
        part = part - cyl(dx, 0, -1, t_arm + 2, 1.4)     # matches the horn hole row (2 mm pitch)
    return part


def build_rest_post():
    """Post that carries the arm at 0 deg (W8) so the servo can be released (PWM detached)."""
    h = Z_AXIS + 1.0 - Z_TOP
    p = rr(0, 0, 12.0, 10.0, 2.0, 0, h)
    rest_z = Z_AXIS - 2.25 - 0.2 - Z_TOP                  # arm underside at the post (local)
    p = p - bx(-7, 7, -2.3, 2.3, rest_z, h + 1)           # U-cradle, 4.6 wide for the 3 mm arm
    p = p - cyl(0, 0, -1, min(rest_z - 1.0, 9.0), M3_PILOT)
    return p, h


# ------------------------------------------------------------------ dummies
def dummies():
    d = {}
    pcb = bx(PI_X0, PI_X0 + 56, PI_Y0, PI_Y0 + 85, Z_PI0, Z_PI1)
    cx0, cy0 = pi_xy(10, 7)
    cx1, cy1 = pi_xy(73.5, 49.5)
    cooler = bx(cx0, cx1, cy0, cy1, Z_PI1, Z_PI1 + COOLER_H)
    usb_eth = bx(PI_X0 + 2, PI_X0 + 54, PI_Y0 + 85 - 18, PI_Y0 + 85 + 3, Z_PI1, Z_PI1 + 16)
    usbc = bx(PI_X0 - 0.5, PI_X0 + 7, USB_PI['y'] - 4.5, USB_PI['y'] + 4.5, Z_PI1, Z_PI1 + 3.2)
    gpio = bx(PI_X0 + 52.5 - 2.6, PI_X0 + 52.5 + 2.6, PI_Y0 + 7.1, PI_Y0 + 57.9, Z_PI1, Z_PI1 + 8.5)
    sd = bx(PI_X0 + 15, PI_X0 + 30, PI_Y0 - 2.5, PI_Y0 + 12, Z_PI0 - 1.5, Z_PI0)
    d['pi5'] = pcb + cooler + usb_eth + usbc + gpio + sd
    d['pi5_gpio_dupont'] = bx(PI_X0 + 52.5 - 2.6, PI_X0 + 52.5 + 2.6, PI_Y0 + 7.1, PI_Y0 + 17.3, Z_PI1 + 2.5, Z_PI1 + 2.5 + 14)
    d['pi_usb_plug'] = bx(-L / 2 - 25, PI_X0 - 0.5, USB_PI['y'] - 6.0, USB_PI['y'] + 6.0, USB_PI['z'] - 3.5, USB_PI['z'] + 3.5)
    d['hub'] = bx(HUB['x0'], HUB['x1'], HUB['y0'], HUB['y1'], FLOOR, FLOOR + HUB['h'])
    pz = FLOOR + 6.0
    pca = bx(PCA['xc'] - PCA['w'] / 2, PCA['xc'] + PCA['w'] / 2, PCA['yc'] - PCA['d'] / 2, PCA['yc'] + PCA['d'] / 2, pz, pz + 1.6)
    pca = pca + bx(PCA['xc'] - 22, PCA['xc'] + 22, PCA['yc'] + PCA['d'] / 2 - 8.5, PCA['yc'] + PCA['d'] / 2 - 0.5, pz + 1.6, pz + 1.6 + 8.5)
    pca = pca + bx(PCA['xc'] - 4, PCA['xc'] + 4, PCA['yc'] - PCA['d'] / 2 + 1, PCA['yc'] - PCA['d'] / 2 + 8, pz + 1.6, pz + 1.6 + 9)
    d['pca9685'] = pca
    d['servo_plug'] = bx(PCA['xc'] - 22, PCA['xc'] - 14, PCA['yc'] + PCA['d'] / 2 - 8.5, PCA['yc'] + PCA['d'] / 2 - 0.5, pz + 1.6 + 8.5, pz + 1.6 + 8.5 + 15)
    x, y = MPC
    d['mp1584'] = bx(x - 11, x + 11, y - 8.5, y + 8.5, FLOOR + 2.0, FLOOR + 2.0 + 1.6) + bx(x - 6, x + 6, y - 6, y + 6, FLOOR + 3.6, FLOOR + 8.0)
    d['dc_jack'] = cyl_y(JACK['x'], YI - 16, YI + WALL + 6, JACK['z'], 10.5)
    d['ens160'] = bx(XI - 5.0 + 0.0, XI - 3.4, -45 - 11, -45 + 11, 15, 33) + bx(XI - 3.4, XI - 2.4, -45 - 3, -45 + 3, 20, 26)
    d['ens160_dupont'] = bx(XI - 5.0 - 2.5 - 14, XI - 5.0, -45 - 5.1, -45 + 5.1, 28.5, 31.0)
    d['bh1750'] = bx(BH['x'] - 9.25, BH['x'] + 9.25, BH['y'] - 6.95, BH['y'] + 6.95, Z_LID - 4.0 - 1.6, Z_LID - 4.0)
    # servo on its bracket
    xc_body = AXIS_X - SG['shaft_dx']
    ys = SERVO['ys']
    body = bx(xc_body - SG['L'] / 2, xc_body + SG['L'] / 2, ys - SG['tab_t'] - SG['tab_from_top'], ys - SG['tab_t'] - SG['tab_from_top'] + SG['H'], Z_AXIS - SG['W'] / 2, Z_AXIS + SG['W'] / 2)
    tabs = bx(xc_body - SG['tab_span'] / 2, xc_body + SG['tab_span'] / 2, ys - SG['tab_t'], ys, Z_AXIS - SG['W'] / 2, Z_AXIS + SG['W'] / 2)
    shaft = cyl_y(AXIS_X, ys - SG['tab_t'] - SG['tab_from_top'] - 4.0, ys - SG['tab_t'] - SG['tab_from_top'], Z_AXIS, 11.8)
    spline = cyl_y(AXIS_X, ys - SG['tab_t'] - SG['tab_from_top'] - 7.3, ys - SG['tab_t'] - SG['tab_from_top'] - 3.9, Z_AXIS, 4.8)
    d['sg90'] = body + tabs + shaft + spline
    return d


def arm_in_assembly(arm, angle_deg=0.0):
    """Flat-printed arm -> mounted: local X -> world X, local Y (flag up) -> world Z, local Z (towards front) -> world -Y."""
    return Pos(AXIS_X, ARM_Y, Z_AXIS) * Rot(0, angle_deg, 0) * Rot(90, 0, 0) * arm


def post_in_assembly(post):
    return Pos(REST_X, ARM_Y - 1.5, Z_TOP) * post


def build_all():
    parts = {}
    parts['gw_base'] = build_base()
    lid, area = build_lid()
    parts['gw_lid'] = lid
    parts['gw_dc_plate_8mm'] = build_dc_plate(8.2)
    parts['gw_dc_plate_11mm'] = build_dc_plate(11.2)
    parts['gw_shroud'] = build_shroud()
    parts['gw_sensor_sled'] = build_ens_sled()
    parts['gw_servo_bracket'] = build_servo_bracket()
    parts['gw_flag_arm'] = build_flag_arm()
    rp, h = build_rest_post()
    parts['gw_rest_post'] = rp
    return parts, area


if __name__ == "__main__":
    import time
    t = time.time()
    p, area = build_all()
    for k, v in p.items():
        bb = v.bounding_box()
        print(k, "valid", v.is_valid, "vol %.1f" % v.volume, "bbox", [round(a, 1) for a in (bb.min.X, bb.min.Y, bb.min.Z, bb.max.X, bb.max.Y, bb.max.Z)])
    print("grille open area %.0f mm2" % area)
    print("flag arm mass PLA %.2f g" % (p['gw_flag_arm'].volume / 1000 * 1.24))
    print("time %.1f s" % (time.time() - t))
