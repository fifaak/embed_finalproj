"""Build every part, orient for printing, export STL / STEP / 3MF plates, run printability checks."""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(__file__))
from build123d import *
import trimesh, numpy as np
import node as N
import gateway as G
import band as B

OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/out/enclosure"
for d in ("STL/node", "STL/gateway", "STL/band", "STEP", "3MF", "DXF", "renders", "source", "labels"):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

PLA, PETG = 1.24, 1.27

def on_bed(shape, rot):
    s = rot * shape if rot is not None else shape
    bb = s.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * s

R180 = Rot(180, 0, 0)
RX90 = Rot(90, 0, 0)
RY90 = Rot(0, 90, 0)

t0 = time.time()
NP = N.build_all()
GP, grille_area = G.build_all()
BP = B.build_all()
print("built in %.0f s" % (time.time() - t0))

# name, part (as modelled), print rotation, material, colour, qty, box, note
spec = [
 ("node_base",                NP['node_base'],                None, "PLA", "white", 1, "node", "upright, no supports"),
 ("node_lid",                 NP['node_lid'],                 R180, "PLA", "white", 1, "node", "top face DOWN, no supports; white PLA so the LED glows through the 0.6 mm skin"),
 ("node_lid_LED_hole",        NP['node_lid_ledhole'],         R180, "PLA", "white", 0, "node", "alternative lid with a 5.4 mm LED hole (use if the PLA is not white)"),
 ("node_mute_cap_1",          NP['node_mute_cap_1'],          None, "PLA", "white", 1, "node", "print all three, keep the one that sits 1 mm proud"),
 ("node_mute_cap_2",          NP['node_mute_cap_2'],          None, "PLA", "white", 1, "node", ""),
 ("node_mute_cap_3",          NP['node_mute_cap_3'],          None, "PLA", "white", 1, "node", ""),
 ("node_esp32_bar",           NP['node_esp32_bar'],           None, "PLA", "any",   1, "node", "flat"),
 ("node_mic_cassette",        NP['node_mic_cassette'],        RX90, "PLA", "any",   1, "node", "wall face down"),
 ("node_radar_cassette_0deg", NP['node_radar_cassette_0deg'], RX90, "PLA", "any",   1, "node", "wall face down"),
 ("node_radar_cassette_8deg", NP['node_radar_cassette_8deg'], RX90, "PLA", "any",   1, "node", "optional: aims the radar 8 deg down"),
 ("node_imu_plate",           NP['node_imu_plate'],           None, "PLA", "any",   1, "node", "flat"),
 ("gw_base",                  GP['gw_base'],                  None, "PETG", "light grey", 1, "gateway", "upright; enable bridging (38 mm front window)"),
 ("gw_lid",                   GP['gw_lid'],                   R180, "PETG", "light grey", 1, "gateway", "top face DOWN, no supports"),
 ("gw_shroud",                GP['gw_shroud'],                R180, "PETG", "light grey", 1, "gateway", "top face down"),
 ("gw_servo_bracket",         GP['gw_servo_bracket'],         None, "PETG", "light grey", 1, "gateway", "base down"),
 ("gw_dc_plate_8mm",          GP['gw_dc_plate_8mm'],          RX90, "PETG", "light grey", 1, "gateway", "flat; for jacks with an 8 mm thread"),
 ("gw_dc_plate_11mm",         GP['gw_dc_plate_11mm'],         RX90, "PETG", "light grey", 1, "gateway", "flat; for jacks with an 11 mm thread"),
 ("gw_sensor_sled",           GP['gw_sensor_sled'],           RY90, "PETG", "light grey", 1, "gateway", "flat"),
 ("gw_flag_arm",              GP['gw_flag_arm'],              None, "PLA", "orange", 1, "gateway", "flat, back face down, 100% infill not needed (<= 5 g)"),
 ("gw_rest_post",             GP['gw_rest_post'][0] if isinstance(GP['gw_rest_post'], tuple) else GP['gw_rest_post'], None, "PLA", "any", 1, "gateway", "upright"),
 ("band_body",                BP['band_body'],                R180, "PLA", "white", 1, "band", "top face DOWN, no supports"),
 ("band_plate",               BP['band_plate'],               R180, "PLA", "black", 1, "band", "inner face DOWN (skin side up), BLACK PLA, 0.12-0.16 mm layers"),
 ("band_esp32_bar",           BP['band_esp32_bar'],           R180, "PLA", "any",   1, "band", "flat; same part as node_esp32_bar"),
]

report = []
oriented = {}
for name, part, rot, mat, col, qty, box, note in spec:
    p = on_bed(part, rot)
    oriented[name] = p
    stl = os.path.join(OUT, "STL", box, name + ".stl")
    export_stl(p, stl, tolerance=0.01, angular_tolerance=0.15)
    export_step(part, os.path.join(OUT, "STEP", name + ".step"))
    m = trimesh.load(stl)
    bb = m.bounds
    size = (bb[1] - bb[0]).round(1).tolist()
    # overhang check: faces pointing down steeper than 45 deg, not on the bed
    n = m.face_normals; c = m.triangles_center; a = m.area_faces
    down = (n[:, 2] < -0.707) & (c[:, 2] > 0.3)
    flat = (n[:, 2] < -0.99) & (c[:, 2] > 0.3)
    dens = PLA if mat == "PLA" else PETG
    report.append(dict(name=name, box=box, material=mat, colour=col, qty=qty, size_mm=size,
                       fits_220=bool(size[0] <= 210 and size[1] <= 210 and size[2] <= 200),
                       volume_cm3=round(m.volume / 1000, 1), solid_mass_g=round(m.volume / 1000 * dens, 1),
                       overhang_mm2=round(float(a[down].sum()), 0), bridge_mm2=round(float(a[flat].sum()), 0),
                       watertight=bool(m.is_watertight), note=note))
    print("%-26s %-5s size %-22s vol %6.1f cm3  overhang %6.0f mm2 (flat %5.0f)  watertight %s" %
          (name, mat, size, m.volume / 1000, a[down].sum(), a[flat].sum(), m.is_watertight))

json.dump(report, open(os.path.join(OUT, "print_report.json"), "w"), indent=1)

# key Pi 5 airflow numbers for the docs (W1 gap above the fan, W2 open area)
_slot = 3.0 * 24.0 - (4 - math.pi) * 1.48 ** 2          # one 3 x 24 rounded exhaust slot (left wall), 9 of them
design = dict(grille_mm2=round(grille_area), exhaust_mm2=round(9 * _slot),
              fan_gap_mm=round(G.Z_LID - (G.Z_PI1 + G.COOLER_H), 1))
json.dump(design, open(os.path.join(OUT, "design_numbers.json"), "w"), indent=1)
print("design numbers", design)

# ---------------- 3MF plates (220 x 220)
def plate(fname, items):
    sc = trimesh.Scene()
    for (nm, dx, dy, rz) in items:
        box = [s[6] for s in spec if s[0] == nm][0]
        m = trimesh.load(os.path.join(OUT, "STL", box, nm + ".stl"))
        T = trimesh.transformations.rotation_matrix(math.radians(rz), [0, 0, 1])
        T[:3, 3] = [dx + 110, dy + 110, 0]
        sc.add_geometry(m, node_name=nm, geom_name=nm, transform=T)
    # parts must not touch each other (2D bounding boxes, >= 3 mm apart)
    boxes = [(n, sc.geometry[n].bounds.copy() + sc.graph[n][0][:3, 3]) for n in sc.graph.nodes_geometry]
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            (na, ba), (nb, bb) = boxes[i], boxes[j]
            gap = max(bb[0][0] - ba[1][0], ba[0][0] - bb[1][0], bb[0][1] - ba[1][1], ba[0][1] - bb[1][1])
            if gap < 3.0:
                print("  PLATE OVERLAP/TIGHT", fname, na, nb, "gap %.1f mm" % gap)
    # bed check
    b = sc.bounds
    ok = b[0][0] >= 0 and b[0][1] >= 0 and b[1][0] <= 220 and b[1][1] <= 220
    with open(os.path.join(OUT, "3MF", fname), "wb") as f:
        f.write(sc.export(file_type="3mf"))
    print("plate", fname, "bounds", np.round(b, 1).tolist(), "fits 220x220" if ok else "DOES NOT FIT")

plate("node_plate1_base_PLA-white.3mf", [("node_base", 0, 0, 0)])
plate("node_plate2_lid_and_parts_PLA-white.3mf", [("node_lid", 0, 45, 0), ("node_mic_cassette", -70, -83.3, 0), ("node_radar_cassette_0deg", -30, -83.3, 0),
      ("node_radar_cassette_8deg", 10, -83.3, 0), ("node_imu_plate", 55, -87, 0), ("node_mute_cap_1", 86.5, -98.5, 0), ("node_mute_cap_2", 86.5, -80.5, 0),
      ("node_mute_cap_3", 86.5, -62.5, 0), ("node_esp32_bar", -38, -35, 0)])
plate("gw_plate1_base_PETG.3mf", [("gw_base", 0, 0, 0)])
plate("gw_plate2_lid_PETG.3mf", [("gw_lid", 0, 0, 0)])
plate("gw_plate3_parts_PETG.3mf", [("gw_shroud", -60, 50, 0), ("gw_servo_bracket", 30, 70, 0), ("gw_dc_plate_8mm", -70, -40, 0), ("gw_dc_plate_11mm", -40, -40, 0), ("gw_sensor_sled", 0, -40, 0)])
plate("gw_plate4_flag_PLA-orange.3mf", [("gw_flag_arm", 0, 0, 0), ("gw_rest_post", 60, 40, 0)])
plate("band_plate1_body_PLA-white.3mf", [("band_body", 0, 30, 0), ("band_esp32_bar", 0, -50, 0)])
plate("band_plate2_skin_PLA-black.3mf", [("band_plate", 0, 0, 0)])

# ---------------- acrylic lid DXF / SVG
sk = G.lid_outline_sketch()
exporter = ExportDXF(unit=Unit.MM)
exporter.add_layer("CUT")
exporter.add_shape(sk, layer="CUT")
exporter.write(os.path.join(OUT, "DXF", "gw_lid_acrylic_3mm.dxf"))
svg = ExportSVG(unit=Unit.MM)
svg.add_layer("CUT", line_weight=0.1)
svg.add_shape(sk, layer="CUT")
svg.write(os.path.join(OUT, "DXF", "gw_lid_acrylic_3mm.svg"))
print("exports done in %.0f s, grille %.0f mm2" % (time.time() - t0, grille_area))
