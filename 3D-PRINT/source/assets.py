"""Assembly STEPs, GLB models + metadata for the web preview, hero renders."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(__file__))
from build123d import *
import numpy as np, trimesh
import node as N, gateway as G, band as B
from render import render, to_mesh, grid

OUT = sys.argv[1]
WEB = sys.argv[2]
os.makedirs(WEB, exist_ok=True)

def col(h):
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]

NP = N.build_all(); ND = N.dummies()
GP, _ = G.build_all(); GD = G.dummies()
BP = B.build_all(); BD = B.dummies(); B_ARM, B_STRAP = B.scene_extras()

node_items = [  # key, shape, group, colour, label_th, explode(dx,dy,dz)
 ("base", NP['node_base'], "print", "#e9ecf1", "ฐานกล่อง (PLA ขาว)", (0, 0, 0)),
 ("lid", NP['node_lid'], "print", "#f6f7f9", "ฝา + ช่องปุ่ม/LED/RTC", (0, 0, 75)),
 ("cap", Pos(N.BTN_XY[0], N.BTN_XY[1], 59.6) * NP['node_mute_cap_1'], "print", "#ff8a3d", "ปุ่ม Mute (พิมพ์แยก)", (0, 0, 95)),
 ("bar", NP['node_esp32_bar'], "print", "#7fb2ff", "แท่งกด ESP32 + ป้ายชื่อขา", (0, 0, 28)),
 ("mic_cas", NP['node_mic_cassette'], "print", "#9ad7a8", "ตลับไมค์ INMP441", (0, -10, 45)),
 ("rad_cas", NP['node_radar_cassette_0deg'], "print", "#f3c784", "ตลับเรดาร์ (0° / 8°)", (0, -10, 45)),
 ("imu_plate", NP['node_imu_plate'], "print", "#c3a9ef", "แผ่นยึด IMU", (0, 0, 18)),
]
node_dum = [
 ("esp32", ND['esp32'], "board", "#1b1e24", "ESP32-S3 (คว่ำ ขาชี้ขึ้น)", (0, 0, 14)),
 ("usb", ND['usb_plug'], "board", "#d9dde3", "หัว USB-C", (-25, 0, 0)),
 ("hub", ND['hub'], "board", "#fbfbf6", "Breadboard 170 = จุดแจกไฟ", (0, 0, 10)),
 ("imu", ND['imu'], "board", "#24408f", "IMU GY-521", (0, 0, 26)),
 ("mic", ND['mic'], "board", "#15171b", "INMP441", (0, -18, 45)),
 ("radar", ND['radar'], "board", "#17633a", "mmWave LD2410C", (0, -18, 45)),
 ("ky004", ND['ky004'], "board", "#111316", "KY-004", (0, 0, 70)),
 ("ky016", ND['ky016'], "board", "#111316", "KY-016", (0, 0, 70)),
 ("rtc", ND['rtc'], "board", "#2b4db8", "DS3231", (0, 0, 70)),
 ("dupont", ND['esp32_dupont'] + ND['imu_dupont'] + ND['mic_dupont'] + ND['radar_dupont'] + ND['ky004_dupont'] + ND['ky016_dupont'] + ND['rtc_dupont'], "cable", "#3a3a3a", "หัว Dupont (พื้นที่ที่เผื่อไว้)", (0, 0, 0)),
]
arm_local = Rot(90, 0, 0) * GP['gw_flag_arm']          # pivot at origin
gw_items = [
 ("base", GP['gw_base'], "print", "#c9ced6", "ฐาน (PETG เทาอ่อน)", (0, 0, 0)),
 ("lid", GP['gw_lid'], "print", "#d7dbe2", "ฝา + หน้าต่าง BH1750", (0, 0, 90)),
 ("bar", GP['gw_esp32_bar'], "print", "#7fb2ff", "แท่งกด ESP32 (ชิ้นเดียวกับ Node)", (0, 0, 28)),
 ("bracket", GP['gw_servo_bracket'], "print", "#eef0f3", "ขาจับ SG90", (0, 0, 90)),
 ("post", G.post_in_assembly(GP['gw_rest_post']), "print", "#eef0f3", "เสารองธง", (0, 0, 90)),
 ("plate", Pos(G.JACK['x'], G.YI - 2.6, 0) * GP['gw_dc_plate_11mm'], "print", "#7fb2ff", "แผ่นแจ็ค DC (8/11 mm)", (0, 30, 0)),
 ("shroud", GP['gw_shroud'], "print", "#aab1bc", "ฝาครอบโซนไฟ 12V", (0, 0, 45)),
 ("sled", GP['gw_sensor_sled'], "print", "#7fb2ff", "ถาดเซนเซอร์ ENS160", (0, 0, 45)),
]
gw_dum = [
 ("esp32", GD['esp32'], "board", "#1b1e24", "ESP32-S3 (ตัวเดียวกับ Node, คว่ำ ขาชี้ขึ้น)", (0, 0, 14)),
 ("usb", GD['usb_plug'], "board", "#d9dde3", "หัว USB-C 5V", (-25, 0, 0)),
 ("hub", GD['hub'], "board", "#fbfbf6", "Breadboard 170 = I2C hub", (0, 0, 12)),
 ("pca", GD['pca9685'], "board", "#2a4aa8", "PCA9685", (0, 0, 20)),
 ("mp1584", GD['mp1584'], "board", "#1f6b3a", "MP1584EN", (0, 0, 30)),
 ("jack", GD['dc_jack'], "board", "#141414", "แจ็ค DC", (0, 30, 0)),
 ("ens160", GD['ens160'], "board", "#6d3fa8", "ENS160+AHT21", (0, 0, 45)),
 ("bh1750", GD['bh1750'], "board", "#2a4aa8", "BH1750", (0, 0, 90)),
 ("sg90", GD['sg90'], "board", "#3d6fe0", "SG90", (0, 0, 90)),
 ("dupont", GD['esp32_dupont'] + GD['servo_plug'] + GD['ens160_dupont'], "cable", "#3a3a3a", "หัว Dupont", (0, 0, 0)),
]

band_items = [
 ("plate", BP['band_plate'], "print", "#2b2e33", "แผ่นแนบผิว (PLA ดำ) + ที่นั่ง MAX30102", (0, 0, 0)),
 ("body", BP['band_body'], "print", "#eef0f3", "ตัวบน (PLA ขาว) + หูร้อยสายรัด", (0, 0, 46)),
 ("bar", BP['band_esp32_bar'], "print", "#7fb2ff", "แท่งกด ESP32 (ชิ้นเดียวกับ Node)", (0, 0, 30)),
]
band_dum = [
 ("esp32", BD['esp32'], "board", "#1b1e24", "ESP32-S3 (หงาย บัดกรีสายตรง)", (0, 0, 36)),
 ("usb", BD['usb_plug'], "board", "#d9dde3", "สาย USB-C (แฟลช)", (-25, 0, 0)),
 ("battery", BD['battery'], "board", "#d9a441", "LiPo 802050 ~800 mAh", (0, 0, 18)),
 ("tp4056", BD['tp4056'], "board", "#2a6fd0", "TP4056 Type-C (ชาร์จ)", (0, 0, 12)),
 ("imu", BD['imu'], "board", "#24408f", "MPU6050 GY-521", (0, 0, 14)),
 ("max30102", BD['max30102'], "board", "#c62828", "MAX30102 (ชิปแนบผิว)", (0, 0, 0)),
 ("switch", BD['switch'], "board", "#8a8f98", "สวิตช์เปิดปิด", (0, 0, 22)),
]
band_scene = [
 ("arm", B_ARM, "scene", "#d9a88f", "ต้นแขน (R55)", (0, 0, 0)),
 ("strap", B_STRAP, "scene", "#3c4250", "สายรัด 30 mm", (0, 0, 0)),
]

def step_assembly(items, fname):
    kids = []
    for key, shp, grp, c, lab, ex in items:
        s = shp.moved(Location()) if hasattr(shp, 'moved') else shp
        s.label = key; s.color = Color(*col(c))
        kids.append(s)
    export_step(Compound(children=kids), os.path.join(OUT, "STEP", fname))

step_assembly(node_items + node_dum, "ASSEMBLY_node_with_dummy_boards.step")
arm_asm = G.arm_in_assembly(GP['gw_flag_arm'], 0)
step_assembly(gw_items + [("flag_arm", arm_asm, "print", "#ff8a3d", "", (0, 0, 0))] + gw_dum, "ASSEMBLY_gateway_with_dummy_boards.step")
step_assembly(band_items + band_dum, "ASSEMBLY_band_with_dummy_boards.step")

def glb(items, fname, extra=None):
    sc = trimesh.Scene(); meta = []
    for key, shp, grp, c, lab, ex in items:
        m = to_mesh(shp, tol=0.12, ang=0.45) if grp != 'scene' else to_mesh(shp, tol=0.2, ang=0.07)
        rgba = [int(255 * v) for v in col(c)] + [255]
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=rgba, metallicFactor=0.0, roughnessFactor=0.7))
        sc.add_geometry(m, node_name=key, geom_name=key)
        meta.append(dict(key=key, group=grp, label=lab, explode=ex, tris=int(len(m.faces))))
    if extra:
        for key, shp, c, lab in extra:
            m = to_mesh(shp, tol=0.12, ang=0.45)
            rgba = [int(255 * v) for v in col(c)] + [255]
            m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=rgba, metallicFactor=0.0, roughnessFactor=0.6))
            sc.add_geometry(m, node_name=key, geom_name=key)
            meta.append(dict(key=key, group="print", label=lab, explode=(0, 0, 90), tris=int(len(m.faces))))
    data = sc.export(file_type="glb")
    open(os.path.join(WEB, fname), "wb").write(data)
    return meta, len(data)

nm, ns = glb(node_items + node_dum, "node.glb")
gm, gs = glb(gw_items + gw_dum, "gateway.glb", extra=[("arm", arm_local, "#ff8a3d", "แขนธง + ธง ALERT (≤ 5 g)")])
bm, bs = glb(band_items + band_dum + band_scene, "band.glb")
meta = dict(node=dict(parts=nm), gateway=dict(parts=gm, pivot=[G.AXIS_X, G.ARM_Y, G.Z_AXIS]), band=dict(parts=bm))
json.dump(meta, open(os.path.join(WEB, "parts.json"), "w"), ensure_ascii=False, indent=1)
print("glb sizes MB", round(ns / 1e6, 2), round(gs / 1e6, 2), round(bs / 1e6, 2))
# artifact hosting serves text, not .glb: ship each model as base64 text next to index.html
import base64
for _n in ("node", "gateway", "band"):
    with open(os.path.join(WEB, _n + ".glb"), "rb") as _f, open(os.path.join(WEB, _n + ".glb.txt"), "w") as _o:
        _o.write(base64.b64encode(_f.read()).decode())

# ---------------- hero renders
R = os.path.join(OUT, "renders")
def mesh_items(items, alpha_groups=()):
    out = []
    for key, shp, grp, c, lab, ex in items:
        cc = col(c) + [0.55 if grp in alpha_groups else 1.0]
        out.append((to_mesh(shp, key=None), cc))
    return out
nb = [i for i in node_items if i[0] not in ('lid', 'cap')]
render(mesh_items(nb + node_dum[:-1]), eye=(-150, -200, 210), target=(0, 0, 18), out=os.path.join(R, "node_open.png"), size=(1600, 1100))
render(mesh_items(node_items), eye=(-170, -230, 150), target=(0, 0, 30), out=os.path.join(R, "node_closed.png"), size=(1600, 1100))
gb = [i for i in gw_items if i[0] not in ('lid', 'bracket', 'post')]
render(mesh_items(gb + [i for i in gw_dum[:-1] if i[0] not in ("bh1750", "sg90")]), eye=(-150, -260, 430), target=(0, 0, 5), out=os.path.join(R, "gateway_open.png"), size=(1600, 1100))
arm70 = G.arm_in_assembly(GP['gw_flag_arm'], 70)
render(mesh_items(gw_items) + [(to_mesh(arm70), col("#ff8a3d") + [1]), (to_mesh(GD['sg90']), col("#3d6fe0") + [1])], eye=(-260, -330, 230), target=(0, 0, 55), out=os.path.join(R, "gateway_closed_flag_up.png"), size=(1600, 1100))
skin = col("#d9a88f") + [1]
render(mesh_items(band_items) + [(to_mesh(B_ARM), skin), (to_mesh(B_STRAP), col("#3c4250") + [1])], eye=(-170, -190, 160), target=(0, 0, 0), out=os.path.join(R, "band_worn.png"), size=(1600, 1100))
render(mesh_items([band_items[0], band_items[2]] + band_dum), eye=(-120, -170, 190), target=(0, 0, 8), out=os.path.join(R, "band_open.png"), size=(1600, 1100))
render(mesh_items(band_items[:2]), eye=(-90, -140, -150), target=(0, 0, 0), out=os.path.join(R, "band_underside_sensor.png"), size=(1600, 1100))
print("renders ok")
