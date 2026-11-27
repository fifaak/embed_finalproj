"""SleepGuardian - upper-arm band pod: PPG heart rate (MAX30102) + IMU on the arm.  build123d, mm.

Wear position: outer side of the UPPER ARM (over the biceps), long side along the arm.
Coordinates: X along the arm (+X = end A towards the shoulder, -X = end B towards the elbow: both USB-C
ports + the power switch), Y across the arm, Z up from the skin. z = 0 is the skin under the centre line;
the underside is a concave cylinder of radius R_ARM about the X axis (arm centre at y = 0, z = -R_ARM).

Printed parts
  band_body   light PLA, printed TOP FACE DOWN: shell, top, ESP32 cradle (same as the node, turned
              component-side-up), end-A screw posts, end-B skirt with hook lips, strap fins
  band_plate  BLACK PLA (opaque: no ambient light / LED light piping into the PPG sensor), printed
              INNER FACE DOWN: curved skin side, MAX30102 seat tilted to the skin + 1.5 mm sensor pad,
              TP4056 / battery seats, IMU screw pilots
  bar         = node_esp32_bar.stl (identical part, third copy)
Stack: plate (z <= 3) -> battery / TP4056 / IMU on the plate -> ESP32 under the top wall.
"""
import math
from build123d import *
from common import *
import node as N

R_ARM = 55.0                    # underside radius (upper arm 25-35 cm circumference -> R 40-56)
XI, YI = 33.6, 20.5             # inner half sizes
WALL = 2.4
L, D = 2 * (XI + WALL), 2 * (YI + WALL)      # 72.0 x 45.8
R_PLAN = 9.0
P = 3.0                         # plate inner face (z), body rim sits here
Z_TOP = 24.5
Z_IN = Z_TOP - WALL             # 22.1
CH_TOP = 1.2

# ---------------------------------------------------------------- ESP32 = node cradle turned over
# node (x, y, z) -> band: rotate 180 deg about X (component side up), USB end on the end-B wall,
# board centreline at y = Y_E, node pad tops (z 6.5) end 2.0 mm under the top wall
Y_E = 0.0
DX, DY, DZ = -XI + N.XI, Y_E + N.Y_E, Z_TOP + 2.1      # 28.2, 17.0, 26.6


def to_band(shape):
    return Pos(DX, DY, DZ) * Rot(180, 0, 0) * shape


X_E0, X_E1 = N.X_E0 + DX, N.X_E1 + DX                   # PCB USB end -31.9, antenna end 25.1
Z_PCB_BOT, Z_PCB_TOP = DZ - N.Z_EPCB1, DZ - N.Z_EPCB0   # 15.24 .. 16.84
Z_UNDER = DZ - (N.Z_EPCB1 + 2.5)                       # bar / trimmed header strips end here (12.74)

# ---------------------------------------------------------------- parts on the plate
TP = dict(x0=-33.3, x1=-5.3, y0=-20.1, y1=-2.8, z0=2.0)        # TP4056 USB-C 28 x 17.3, USB-C at -X
TP_YC = (TP['y0'] + TP['y1']) / 2
TP_ZC = TP['z0'] + 1.6 + 3.26 / 2                              # USB-C centre 5.23
BAT = dict(x0=-33.0, x1=19.0, y0=0.65, y1=20.35, z0=3.8, t=8.0)  # 802050 LiPo on foam tape
IMU = dict(x0=-3.5, x1=16.8, y0=-20.4, y1=-4.8)                # GY-521, holes on the -Y edge
IMU_HOLES = [((IMU['x0'] + IMU['x1']) / 2 + s * 7.65, IMU['y0'] + 2.5) for s in (-1, 1)]
MAXM = dict(xc=6.5, yc=-7.6, w=21.0, d=16.0)                   # MAX30102 module, pin row on its +Y edge
PHI = math.degrees(math.asin(MAXM['yc'] / R_ARM))              # local skin tilt at the sensor (-7.9 deg)
SW = dict(y=17.7, z=17.3)                                      # slide switch (SS12D00) on the end-B wall
FIN_X, SLOT_HALF, FIN_HALF = MAXM['xc'], 15.75, 18.75          # strap over the sensor (30 mm strap)
POST_XY = [(31.0, 17.8), (31.0, -17.8)]                        # end-A screws (plate -> body)


def skin_z(y):
    return -R_ARM + math.sqrt(R_ARM * R_ARM - y * y)


def arm_solid(r=R_ARM, length=400.0):
    """The arm (everything at or below the skin)."""
    return Pos(0, 0, -R_ARM) * Rot(0, 90, 0) * Cylinder(r, length)


def plan(z0, z1, inset=0.0):
    return rr(0, 0, L - 2 * inset, D - 2 * inset, max(R_PLAN - inset, 0.5), z0, z1)


def max_frame():
    """Local frame of the PPG sensor: origin on the skin under the module centre, +Z = skin normal into the pod."""
    return Pos(MAXM['xc'], MAXM['yc'], skin_z(MAXM['yc'])) * Rot(-PHI, 0, 0)


# ---------------------------------------------------------------- body
def build_body():
    outer = plan(P, Z_TOP)
    try:
        outer = chamfer(outer.edges().group_by(Axis.Z)[-1], CH_TOP)
    except Exception:
        pass
    body = outer - rr(0, 0, 2 * XI, 2 * YI, 0.8, P - 1, Z_IN)          # square-ish inner corners (parts sit in them)
    # end-B skirt: covers the plate's end face down to the skin, with two hook lips under the plate
    skirt = (bx(-L / 2 - 1, -XI, -D / 2 - 1, D / 2 + 1, -20, P + 0.01) & plan(-20, P + 0.01)) - arm_solid()
    try:
        low = [e for e in skirt.edges() if e.center().Z < P - 0.5 and e.center().X < -XI - 1.0]
        skirt = fillet(low, 1.2)
    except Exception as ex:
        print("skirt fillet skipped:", ex)
    body = body + skirt
    zl = skin_z(13.0) + 0.9                  # lip sits in a groove in the plate's end face (tongue + groove hook)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * 13.0, sy * 20.5))
        tri = extrude(Plane.XZ * Polygon((-XI - 0.01, 0), (-XI + 1.6, 0), (-XI - 0.01, 1.6), align=None), amount=-(y1 - y0))
        body = body + Pos(0, y0, zl) * tri
    adds, cuts = [], []
    # ESP32 cradle (pads, fences, antenna-end posts) + wall slot + USB opening, all from the node
    cs, cc = N.esp32_cradle()
    keep = plan(P + 0.01, Z_TOP - 0.3, inset=0.01)
    adds += [to_band(s) & keep for s in cs]
    cuts += [to_band(c) for c in cc]
    usb, _ = N.usb_opening()
    cuts.append(to_band(usb))
    # end-A screw posts (to the plate), M2.5 pilots from below
    for (x, y) in POST_XY:
        adds.append(cyl(x, y, P + 0.05, Z_IN + 0.01, 5.0))
        cuts.append(cyl(x, y, P - 1, P + 8.0, M25_PILOT))
    # switch pocket ribs (end-B wall, +Y corner, switch stands vertical, lever out of the end wall)
    sw_y0, sw_y1 = SW['y'] - 1.8 - 0.2, SW['y'] + 1.8 + 0.2
    adds.append(bx(-XI - 0.01, -XI + 4.2, sw_y0 - 1.2, sw_y0, BAT['z0'] + BAT['t'] + 0.6, Z_IN + 0.01))
    adds.append(bx(-XI + 3.7, -XI + 4.9, sw_y0 - 1.2, YI + 0.01, BAT['z0'] + BAT['t'] + 0.6, Z_IN + 0.01))
    for a in adds:
        body = body + a
    # strap fins on both long walls, centred over the sensor (vertical slot, 45 deg underside when printed)
    z_ft = 13.0
    for sy in (-1, 1):
        prof = Polygon((D / 2 - 0.6, P), (D / 2 + 6.4, P), (D / 2 + 6.4, z_ft - 7.0), (D / 2 - 0.6, z_ft), align=None)
        fin = Pos(FIN_X - FIN_HALF, 0, 0) * extrude(Plane.YZ * prof, amount=2 * FIN_HALF)
        fin = fin - bx(FIN_X - SLOT_HALF, FIN_X + SLOT_HALF, D / 2 - 0.2, D / 2 + 3.4, P - 1, z_ft + 1)
        if sy < 0:
            fin = mirror(fin, about=Plane.XZ)
        body = body + fin
    # openings
    cuts.append(slot_x(-L / 2 - 1, -XI + 0.6, TP_YC, TP_ZC, 13.6, 8.0, r=2.0))           # TP4056 USB-C (charge)
    cuts.append(bx(-L / 2 - 1, -XI + 0.5, SW['y'] - 1.2, SW['y'] + 1.2, SW['z'] - 2.8, SW['z'] + 2.8))  # switch lever
    # light windows: ESP32 RGB LED glows through a 0.6 mm skin; TP4056 charge LEDs through the -Y wall
    cuts.append(rr(-10.0, Y_E, 28.0, 8.0, 3.0, Z_IN - 0.5, Z_TOP - 0.6))
    cuts.append(bx(-31.5, -9.0, -YI - 1.6, -YI + 0.5, P + 0.6, P + 6.5))
    # engraving
    eng = 0.6
    cuts.append(moon_icon(-26.0, 12.5, Z_TOP - eng, eng + 0.1, d=8.0, rot=-20))
    cuts.append(text_solid("SleepGuardian", 6.0, 4.0, 12.5, Z_TOP - eng, eng + 0.1))
    cuts.append(text_solid("SHOULDER", 3.2, 21.0, -12.5, Z_TOP - 0.5, 0.6))
    cuts.append(Pos(30.5, -12.5, Z_TOP - 0.5) * extrude(Polygon((-1.8, -2.2), (-1.8, 2.2), (1.9, 0), align=None), amount=0.6))
    cuts.append(text_solid("LED", 2.8, -10.0, Y_E - 6.6, Z_TOP - 0.5, 0.6))
    cuts.append(wall_text("USB", 3.0, 'left', Y_E, 11.0, wall_pos=-L / 2))
    cuts.append(wall_text("CHG", 3.0, 'left', TP_YC, 11.6, wall_pos=-L / 2))
    cuts.append(wall_text("ON", 3.0, 'left', SW['y'], 11.6, wall_pos=-L / 2))
    for c in cuts:
        body = body - c
    return body


# ---------------------------------------------------------------- skin plate
def build_plate():
    pl = plan(-20, P) - arm_solid()
    try:   # soften every edge that touches the arm (the long edges are the first to touch the skin)
        low = [e for e in pl.edges() if e.center().Z < P - 0.5]
        pl = fillet(low, 2.0)
    except Exception as ex:
        print("plate fillet skipped:", ex)
    pl = pl - bx(-L / 2 - 1, -XI + 0.2, -D / 2 - 1, D / 2 + 1, -25, P + 1)     # room for the end-B skirt
    # sensor pad: 25 x 20, 1.5 mm proud of the skin, square to the local skin normal
    F = max_frame()
    pad_local = Pos(0, 0, -1.5) * extrude(RectangleRounded(25.0, 20.0, 3.0), amount=4.0)
    try:
        pad_local = chamfer(pad_local.edges().group_by(Axis.Z)[0], 0.9)
    except Exception:
        pass
    pl = pl + ((F * pad_local) & bx(-60, 60, -40, 40, -10, P))
    # module seat (open to the inside), chip window, relief for the small parts next to the chip
    w, d = MAXM['w'] + 0.6, MAXM['d'] + 0.6
    pl = pl - F * bx(-w / 2, w / 2, -d / 2, d / 2, 0.05, 12.0)
    pl = pl - F * bx(-3.5, 3.5, -2.3, 2.3, -3.0, 0.2)
    relief = bx(-9.5, 9.5, -7.0, 7.0, -0.5, 0.1) - bx(-4.7, 4.7, -3.5, 3.5, -1, 1)
    pl = pl - F * relief
    # TP4056 seat (runs out of the end-B edge), battery seat, IMU pilots (slotted +-0.8 along X)
    pl = pl - bx(TP['x0'] - 1.5, TP['x1'] + 0.3, TP['y0'] - 0.2, TP['y1'] + 0.2, 1.2, P + 1)
    pl = pl - bx(BAT['x0'] - 0.5, BAT['x1'] + 0.4, BAT['y0'] - 0.2, BAT['y1'] + 0.1, P - 0.6, P + 1)
    for (x, y) in IMU_HOLES:
        pl = pl - Pos(x, y, P - 4.6) * extrude(SlotOverall(M25_PILOT + 1.6, M25_PILOT), amount=6)
    # end-A screws: clearance + counterbore from the skin side (head sits 0.5 mm inside the plate)
    for (x, y) in POST_XY:
        pl = pl - cyl(x, y, -20, P + 1, M25_CLEAR)
        pl = pl - cyl(x, y, -20, -0.5, 5.2)
    # groove for the hook lips of the skirt (+0.25 mm)
    zl = skin_z(13.0) + 0.9 - 0.25
    for sy in (-1, 1):
        y0, y1 = sorted((sy * 12.75, sy * 20.75))
        tri = extrude(Plane.XZ * Polygon((-XI - 1, 0), (-XI + 1.6 + 0.35, 0), (-XI - 1, 1.6 + 1.35), align=None), amount=-(y1 - y0))
        pl = pl - Pos(0, y0, zl) * tri
    # inner-face labels (engraved 0.4)
    pl = pl - text_solid("TP4056", 2.6, -19.3, -11.4, 1.2 - 0.4, 0.5)
    pl = pl - text_solid("LiPo 802050", 3.0, -8.0, 10.5, P - 0.6 - 0.4, 0.5)
    pl = pl - text_solid("IMU", 2.6, 7.0, -18.6, P - 0.4, 0.5)
    return pl


# ---------------------------------------------------------------- dummies
def dummies():
    d = {}
    nd = N.dummies()
    d['esp32'] = to_band(nd['esp32'])
    d['usb_plug'] = to_band(nd['usb_plug'])
    tp = bx(TP['x0'], TP['x1'], TP['y0'], TP['y1'], TP['z0'], TP['z0'] + 1.6)
    tp = tp + bx(TP['x0'] - 0.7, TP['x0'] + 6.7, TP_YC - 4.47, TP_YC + 4.47, TP['z0'] + 1.6, TP['z0'] + 1.6 + 3.26)
    tp = tp + bx(TP['x0'] + 10, TP['x1'] - 4, TP['y0'] + 3, TP['y1'] - 3, TP['z0'] + 1.6, TP['z0'] + 1.6 + 1.6)
    d['tp4056'] = tp
    d['tp_plug'] = bx(-L / 2 - 25, TP['x0'] - 0.7, TP_YC - 6.0, TP_YC + 6.0, TP_ZC - 3.5, TP_ZC + 3.5)
    d['battery'] = bx(BAT['x0'], BAT['x1'], BAT['y0'], BAT['y1'], BAT['z0'], BAT['z0'] + BAT['t'])
    d['imu'] = bx(IMU['x0'], IMU['x1'], IMU['y0'], IMU['y1'], P, P + 1.6) + bx(4.0, 8.0, -14.5, -10.5, P + 1.6, P + 2.6)
    F = max_frame()
    m = bx(-MAXM['w'] / 2, MAXM['w'] / 2, -MAXM['d'] / 2, MAXM['d'] / 2, 0.05, 1.65)
    m = m + bx(-2.8, 2.8, -1.65, 1.65, -1.5, 0.05)                   # optical module (5.6 x 3.3 x 1.55)
    m = m + bx(-6, 6, -4, 4, 1.65, 2.85)                              # regulators on the back
    d['max30102'] = F * m
    d['switch'] = bx(-XI, -XI + 3.5, SW['y'] - 1.8, SW['y'] + 1.8, SW['z'] - 4.3, SW['z'] + 4.3) + \
        bx(-XI - 3.5, -XI, SW['y'] - 0.7, SW['y'] + 0.7, SW['z'] - 0.7, SW['z'] + 0.7)
    # wiring that must stay clear: soldered wires leave the ESP32 rows downwards
    return d


def scene_extras():
    """Arm + strap for the preview only."""
    arm = Pos(0, 0, -R_ARM) * Rot(0, 90, 0) * Cylinder(R_ARM - 0.6, 150.0)      # 0.6 mm under the skin line (no z-fighting)
    arm = arm & bx(-75, 75, -60, 60, -R_ARM * 2, 1)
    strap = (Pos(0, 0, -R_ARM) * Rot(0, 90, 0) * (Cylinder(R_ARM + 1.6, 30.0) - Cylinder(R_ARM + 0.05, 31.0)))
    strap = Pos(FIN_X, 0, 0) * strap
    strap = strap - bx(-80, 80, -D / 2, D / 2, -30, 40)
    for sy in (-1, 1):
        strap = strap + bx(FIN_X - 15, FIN_X + 15, sy * (D / 2 + 0.6), sy * (D / 2 + 2.2), skin_z(D / 2 + 1.4) - 1, 15.0)
    return arm, strap


def build_all():
    parts = {}
    parts['band_body'] = build_body()
    parts['band_plate'] = build_plate()
    parts['band_esp32_bar'] = to_band(N.build_esp_bar())
    return parts


if __name__ == "__main__":
    import time
    t = time.time()
    p = build_all()
    for k, v in p.items():
        bb = v.bounding_box()
        print(k, "valid", v.is_valid, "vol %.1f" % v.volume, "bbox", [round(a, 1) for a in (bb.min.X, bb.min.Y, bb.min.Z, bb.max.X, bb.max.Y, bb.max.Z)])
    print("tilt %.1f deg, time %.0f s" % (PHI, time.time() - t))
