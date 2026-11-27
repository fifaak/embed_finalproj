"""Shared helpers for the SleepGuardian enclosures (build123d, units = mm).

Coordinate convention for every box: origin at the centre of the outside bottom,
X = left->right seen from the front, Y = front(-) -> back(+), Z = up.
"""
from build123d import *
import math

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

CENTER_MIN = (Align.CENTER, Align.CENTER, Align.MIN)

# ---------------------------------------------------------------- fasteners
M3_PILOT = 2.6      # self-tapping M3 into plastic
M3_CLEAR = 3.4
M3_INSERT = 4.0     # heat-set insert hole (M3, OD ~4.6, L 5-6)
M3_NUT_AF = 5.5     # hex nut across flats
M3_NUT_T = 2.4
M25_PILOT = 2.2
M25_CLEAR = 2.9
M2_PILOT = 1.7


def bx(x0, x1, y0, y1, z0, z1):
    """Axis aligned box from bounds."""
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    z0, z1 = min(z0, z1), max(z0, z1)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=CENTER_MIN)


def rr(cx, cy, w, d, r, z0, z1):
    """Rounded-rectangle prism (vertical corner radius r)."""
    r = min(r, w / 2 - 0.01, d / 2 - 0.01)
    if r <= 0.05:
        return bx(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0, z1)
    return Pos(cx, cy, z0) * extrude(RectangleRounded(w, d, r), amount=z1 - z0)


def cyl(x, y, z0, z1, d):
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=CENTER_MIN)


def cyl_x(x0, x1, y, z, d):
    """Cylinder along X."""
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, abs(x1 - x0))


def cyl_y(x, y0, y1, z, d):
    """Cylinder along Y."""
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0))


def slot_y(x, y0, y1, z, w, h, r=None):
    """Rounded slot through a wall that is normal to Y (opening in XZ plane)."""
    r = min(w, h) / 2 - 0.02 if r is None else min(r, min(w, h) / 2 - 0.02)
    sk = RectangleRounded(w, h, r) if r > 0.05 else Rectangle(w, h)
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * extrude(sk, amount=abs(y1 - y0) / 2, both=True)


def slot_x(x0, x1, y, z, w, h, r=None):
    """Rounded slot through a wall normal to X (opening in YZ plane); w along Y, h along Z."""
    r = min(w, h) / 2 - 0.02 if r is None else min(r, min(w, h) / 2 - 0.02)
    sk = RectangleRounded(w, h, r) if r > 0.05 else Rectangle(w, h)
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Rot(0, 0, 90) * extrude(sk, amount=abs(x1 - x0) / 2, both=True)


def countersink(x, y, z_top, d_head=6.6, d_hole=M3_CLEAR, depth=20):
    """Countersunk M3 hole: cone opening at z_top (90 deg), shaft going down."""
    h = (d_head - d_hole) / 2
    cone = Pos(x, y, z_top - h) * Cone(d_hole / 2, d_head / 2, h, align=CENTER_MIN)
    top = cyl(x, y, z_top - 0.01, z_top + 2, d_head)
    shaft = cyl(x, y, z_top - depth, z_top, d_hole)
    return cone + top + shaft


def text_solid(txt, size, x, y, z0, depth, font=FONT_BOLD, rot=0, mirror=False, halign=Align.CENTER):
    sk = Text(txt, font_size=size, font_path=font, align=(halign, Align.CENTER))
    if mirror:
        sk = mirror_sketch(sk)
    s = extrude(sk, amount=depth)
    return Pos(x, y, z0) * Rot(0, 0, rot) * s


def mirror_sketch(sk):
    return mirror(sk, about=Plane.YZ)


def moon_icon(x, y, z0, depth, d=9.0, rot=0):
    """Crescent moon (two circles) used as the SleepGuardian mark."""
    a = cyl(0, 0, 0, depth, d)
    b = cyl(d * 0.32, d * 0.22, -1, depth + 1, d * 0.86)
    return Pos(x, y, z0) * Rot(0, 0, rot) * (a - b)


def hex_prism(x, y, z0, z1, af, rot=0):
    """Hexagon prism (nut pocket), af = across flats."""
    r = af / math.sqrt(3)  # circumradius
    return Pos(x, y, z0) * Rot(0, 0, rot) * extrude(RegularPolygon(r, 6), amount=z1 - z0)


def hybrid_screw_cut(x, y, z_top, toward_deg, ins_depth=5.6, nut_gap=1.2, below=7.0, slot_len=9.0):
    """Cut for a lid screw boss that takes EITHER an M3 heat-set insert (top hole)
    OR a plain M3 hex nut slid in from the side (nut slot below the insert hole).
    toward_deg = direction (deg, XY plane) in which the nut slot opens."""
    ins = cyl(x, y, z_top - ins_depth, z_top + 0.5, M3_INSERT)
    nut_z0 = z_top - ins_depth - nut_gap - (M3_NUT_T + 0.4)
    nut_z1 = nut_z0 + M3_NUT_T + 0.4
    w = M3_NUT_AF + 0.4
    slot = Pos(x, y, nut_z0) * Rot(0, 0, toward_deg) * Pos(slot_len / 2, 0, 0) * Box(slot_len, w, nut_z1 - nut_z0, align=CENTER_MIN)
    hexp = hex_prism(x, y, nut_z0, nut_z1, w, rot=toward_deg)
    shaft = cyl(x, y, nut_z0 - below, z_top, M3_CLEAR)
    return ins + slot + hexp + shaft


def tie_loop(x, y, z_floor, along_deg=0, w=4.0, tunnel_w=3.2, tunnel_h=1.8, top=1.4, length=9.0):
    """Zip-tie / twist-tie anchor: a small bridge on the floor with a tunnel.
    Returns (solid, cut)."""
    h = tunnel_h + top
    solid = Pos(x, y, z_floor) * Rot(0, 0, along_deg) * Box(length, w, h, align=CENTER_MIN)
    cut = Pos(x, y, z_floor - 0.01) * Rot(0, 0, along_deg) * Box(length + 1, tunnel_w, tunnel_h + 0.01, align=CENTER_MIN)
    # rotate tunnel 90deg so tie goes across the bridge (tunnel runs along 'w')
    cut = Pos(x, y, z_floor - 0.01) * Rot(0, 0, along_deg + 90) * Box(w + 1, tunnel_w, tunnel_h + 0.01, align=CENTER_MIN)
    return solid, cut


def honeycomb(cx, cy, w, d, cell=6.0, rib=1.6, z0=-1, z1=10, clip=None):
    """Hexagonal hole pattern inside a w x d rectangle (returns the cutting solid)."""
    r = cell / math.sqrt(3)
    pitch_x = cell + rib
    pitch_y = (cell + rib) * math.sqrt(3) / 2
    holes = []
    ny = int(d / pitch_y) + 2
    nx = int(w / pitch_x) + 2
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x = i * pitch_x + (pitch_x / 2 if j % 2 else 0)
            y = j * pitch_y
            if abs(x) + r <= w / 2 and abs(y) + r <= d / 2:
                holes.append(Pos(cx + x, cy + y, z0) * extrude(RegularPolygon(r, 6, major_radius=True), amount=z1 - z0))
    out = holes[0]
    for h in holes[1:]:
        out = out + h
    return out, len(holes), len(holes) * (1.5 * math.sqrt(3) * r * r)


def union_all(parts):
    parts = [p for p in parts if p is not None]
    out = parts[0]
    for p in parts[1:]:
        out = out + p
    return out


def fuse_many(parts):
    """Faster union of many solids."""
    parts = [p for p in parts if p is not None]
    if len(parts) == 1:
        return parts[0]
    return Part(Compound(parts).fuse() if hasattr(Compound(parts), 'fuse') else union_all(parts))


def shell_box(L, D, H, wall, floor, r_out, chamfer_bottom=0.8):
    """Open-top box with rounded vertical edges."""
    outer = rr(0, 0, L, D, r_out, 0, H)
    if chamfer_bottom > 0:
        try:
            outer = chamfer(outer.edges().group_by(Axis.Z)[0], chamfer_bottom)
        except Exception:
            pass
    inner = rr(0, 0, L - 2 * wall, D - 2 * wall, r_out - wall, floor, H + 1)
    return outer - inner


def wall_text(txt, size, face, u, z, depth=0.4, font=FONT_BOLD, wall_pos=0.0):
    """Engrave readable text on an OUTER wall. face in {'front','back','left','right'};
    u = horizontal position along the wall (world X for front/back, world Y for left/right);
    wall_pos = outer surface coordinate (Y for front/back, X for left/right)."""
    sk = Text(txt, font_size=size, font_path=font, align=(Align.CENTER, Align.CENTER))
    s = extrude(sk, amount=depth + 0.2)
    if face == 'front':      # outward -Y : x_t->+x, y_t->+z, z_t->-y
        return Pos(u, wall_pos + depth, z) * Rot(90, 0, 0) * s
    if face == 'back':       # outward +Y : x_t->-x, y_t->+z, z_t->+y
        return Pos(u, wall_pos - depth, z) * Rot(0, 0, 180) * Rot(90, 0, 0) * s
    if face == 'left':       # outward -X : x_t->-y, y_t->+z, z_t->-x
        return Pos(wall_pos + depth, u, z) * Rot(0, 0, -90) * Rot(90, 0, 0) * s
    if face == 'right':      # outward +X : x_t->+y, y_t->+z, z_t->+x
        return Pos(wall_pos - depth, u, z) * Rot(0, 0, 90) * Rot(90, 0, 0) * s
    raise ValueError(face)
