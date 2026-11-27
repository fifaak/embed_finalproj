import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from build123d import *
import gateway as G
from render import render, to_mesh, grid
from section import section_plot
O = "/home/claude/out/review"
P, _ = G.build_all(); D = G.dummies()
m = {k: to_mesh(v) for k, v in P.items() if k not in ('gw_flag_arm', 'gw_rest_post')}
dm = {k: to_mesh(v) for k, v in D.items()}
grey, blue, dark, green = '#c9ced6', '#7fb2ff', '#2b2f36', '#9ad7a8'
# section through the Pi USB-C port (XZ plane at the port centre) and through the front window
y_usb = G.USB_PI['y']
it = [(m['gw_base'], grey, 'base'), (m['gw_lid'], '#e3e6ea', 'lid'), (dm['pi5'], green, 'Pi 5 + cooler'),
      (dm['pi_usb_plug'], '#f0d090', 'USB-C plug'), (dm['pi5_gpio_dupont'], '#9a9a9a', 'Dupont'), (dm['hub'], '#fbfbf6', 'hub')]
section_plot(it, 'y', y_usb, O + "/gw_sec_usb.png", xlim=(-128, -20), ylim=(-3, 56), title="Gateway: section through the Pi USB-C port (y=%.1f)" % y_usb)
fx = (G.pi_xy(0, 6.0)[0] + G.pi_xy(0, 44.0)[0]) / 2
section_plot(it, 'x', fx, O + "/gw_sec_front.png", xlim=(-72, 10), ylim=(-3, 56), title="Gateway: section x=%.1f (front window: microSD / LED)" % fx)
cx = (G.GRILLE['x0'] + G.GRILLE['x1']) / 2
section_plot(it, 'x', cx, O + "/gw_sec_fan.png", xlim=(-72, 72), ylim=(-3, 56), title="Gateway: section x=%.1f (cooler under the lid grille)" % cx)
section_plot([(m['gw_base'], grey, 'base')] + [(dm[k], c, k) for k, c in (('pi5', green), ('hub', '#fbfbf6'), ('pca9685', '#2a4aa8'), ('mp1584', green), ('ens160', '#6d3fa8'))],
             'z', 4.0, O + "/gw_sec_z4.png", xlim=(-102, 102), ylim=(-72, 72), title="Gateway floor at z=4")
# renders
base_items = [(m['gw_base'], [0.79, 0.81, 0.84, 1]), (m['gw_shroud'], [0.67, 0.69, 0.74, 1]), (m['gw_sensor_sled'], [0.5, 0.7, 1, 1])]
boards = [(dm[k], c) for k, c in (('pi5', [0.18, 0.48, 0.29, 1]), ('pi_usb_plug', [0.85, 0.87, 0.89, 1]), ('hub', [0.98, 0.98, 0.96, 1]),
          ('pca9685', [0.16, 0.29, 0.66, 1]), ('mp1584', [0.12, 0.42, 0.23, 1]), ('dc_jack', [0.1, 0.1, 0.1, 1]), ('ens160', [0.43, 0.25, 0.66, 1]))]
render(base_items + boards, eye=(-170, -260, 300), target=(-10, 0, 5), out=O + "/gw_open.png", size=(1400, 1000))
render(base_items + boards, eye=(0, 0, 420), target=(0, 0, 0), out=O + "/gw_top.png", size=(1400, 1000))
render([(m['gw_base'], [0.79, 0.81, 0.84, 1]), (dm['pi_usb_plug'], [0.85, 0.87, 0.89, 1])], eye=(-330, -120, 90), target=(-60, 0, 20), out=O + "/gw_left.png", size=(1400, 900))
render([(m['gw_base'], [0.79, 0.81, 0.84, 1]), (dm['pi5'], [0.18, 0.48, 0.29, 1])], eye=(-120, -330, 80), target=(-40, -40, 15), out=O + "/gw_front.png", size=(1400, 900))
lid_items = [(m['gw_lid'], [0.84, 0.86, 0.89, 1]), (m['gw_servo_bracket'], [0.93, 0.94, 0.95, 1]), (m['gw_base'], [0.79, 0.81, 0.84, 1])]
render(lid_items, eye=(-200, -300, 300), target=(0, 0, 40), out=O + "/gw_closed.png", size=(1400, 1000))
print("ok")
