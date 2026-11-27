"""Pairwise interference check of the assembled Gateway (parts + dummy boards)."""
import sys, os, itertools, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from build123d import *
import gateway as G

t = time.time()
P, _ = G.build_all(); D = G.dummies()
asm = {
 'base': P['gw_base'], 'lid': P['gw_lid'], 'bar': P['gw_esp32_bar'], 'shroud': P['gw_shroud'],
 'sled': P['gw_sensor_sled'], 'bracket': P['gw_servo_bracket'],
 'post': G.post_in_assembly(P['gw_rest_post'][0] if isinstance(P['gw_rest_post'], tuple) else P['gw_rest_post']),
 'plate': Pos(G.JACK['x'], G.YI - 2.6, 0) * P['gw_dc_plate_11mm'],
 'arm0': G.arm_in_assembly(P['gw_flag_arm'], 0), 'arm70': G.arm_in_assembly(P['gw_flag_arm'], 70),
}
asm.update({'d_' + k: v for k, v in D.items()})
skip = {('arm0', 'arm70')}
bad = []
for a, b in itertools.combinations(asm, 2):
    if (a, b) in skip or (b, a) in skip:
        continue
    if a.startswith('d_') and b.startswith('d_'):
        # dummy-vs-dummy only matters for boards that must not overlap
        pass
    try:
        ba, bb = asm[a].bounding_box(), asm[b].bounding_box()
        if (ba.max.X < bb.min.X or bb.max.X < ba.min.X or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z):
            continue
        v = (asm[a] & asm[b]).volume
    except Exception as e:
        v = -1
    if v > 0.05 or v < 0:
        bad.append((a, b, round(v, 2)))
for x in bad:
    print("OVERLAP", x)
print("checked %d pairs in %.0f s, %d overlaps" % (len(asm) * (len(asm) - 1) // 2, time.time() - t, len(bad)))
