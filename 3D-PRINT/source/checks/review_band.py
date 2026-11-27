import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from build123d import *
import band as B
from render import render, to_mesh
from section import section_plot
O = "/home/claude/out/review"
P = B.build_all(); D = B.dummies(); arm, strap = B.scene_extras()
m = {k: to_mesh(v) for k, v in P.items()}
dm = {k: to_mesh(v) for k, v in D.items()}
it = [(m['band_body'], '#d9dde3', 'body'), (m['band_plate'], '#3a3d42', 'plate (black)'), (m['band_esp32_bar'], '#7fb2ff', 'bar'),
      (dm['esp32'], '#1b1e24', 'ESP32'), (dm['battery'], '#e0b040', 'LiPo 802050'), (dm['tp4056'], '#2a6fd0', 'TP4056'),
      (dm['imu'], '#24408f', 'IMU'), (dm['max30102'], '#c03030', 'MAX30102'), (dm['switch'], '#888888', 'switch'),
      (dm['usb_plug'], '#f0d090', 'USB plug'), (dm['tp_plug'], '#f0d090', 'charge plug')]
section_plot(it, 'x', B.MAXM['xc'], O + "/band_sec_sensor.png", xlim=(-32, 32), ylim=(-8, 27), title="Band: section across the arm at the sensor (x=%.1f)" % B.MAXM['xc'])
section_plot(it, 'x', -28.0, O + "/band_sec_endB.png", xlim=(-32, 32), ylim=(-8, 27), title="Band: section x=-28 (TP4056, battery, switch)")
section_plot(it, 'y', B.TP_YC, O + "/band_sec_tp.png", xlim=(-62, 40), ylim=(-8, 27), title="Band: section y=%.1f (charge port, ESP32 port)" % B.TP_YC)
section_plot(it, 'y', 0.0, O + "/band_sec_y0.png", xlim=(-62, 40), ylim=(-8, 27), title="Band: section y=0 (ESP32, bar tongue in the wall slot)")
section_plot(it, 'y', B.MAXM['yc'], O + "/band_sec_maxy.png", xlim=(-40, 40), ylim=(-8, 27), title="Band: section y=%.1f through the PPG window" % B.MAXM['yc'])
section_plot(it, 'z', 2.0, O + "/band_sec_z2.png", xlim=(-40, 40), ylim=(-32, 32), title="Band: plate at z=2 (seats)")
skin = [0.87, 0.69, 0.58, 1]
body_c, plate_c = [0.86, 0.87, 0.89, 1], [0.16, 0.17, 0.19, 1]
ext = [(m['band_body'], body_c), (m['band_plate'], plate_c), (to_mesh(arm), skin), (to_mesh(strap), [0.25, 0.27, 0.32, 1])]
render(ext, eye=(-170, -190, 170), target=(0, 0, 0), out=O + "/band_worn.png", size=(1400, 1000))
under = [(m['band_body'], body_c), (m['band_plate'], plate_c)]
render(under, eye=(-90, -140, -150), target=(0, 0, 0), out=O + "/band_under.png", size=(1400, 1000))
inside = [(m['band_plate'], plate_c), (m['band_esp32_bar'], [0.5, 0.7, 1, 1])] + [(dm[k], c) for k, c in (
    ('esp32', [0.11, 0.12, 0.14, 1]), ('battery', [0.88, 0.69, 0.25, 1]), ('tp4056', [0.16, 0.44, 0.82, 1]), ('imu', [0.14, 0.25, 0.56, 1]),
    ('switch', [0.5, 0.5, 0.5, 1]), ('usb_plug', [0.85, 0.87, 0.89, 1]))]
render(inside, eye=(-120, -170, 190), target=(0, 0, 8), out=O + "/band_inside.png", size=(1400, 1000))
render([(m['band_plate'], plate_c), (dm['max30102'], [0.75, 0.2, 0.2, 1]), (dm['tp4056'], [0.16, 0.44, 0.82, 1])], eye=(-60, -110, 180), target=(0, -4, 0), out=O + "/band_plate_top.png", size=(1400, 1000))
render([(m['band_body'], body_c)], eye=(-150, -120, 60), target=(-20, 0, 10), out=O + "/band_endB.png", size=(1400, 1000))
print("ok")
