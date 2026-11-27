"""Pairwise interference check of the assembled arm band (parts + dummy boards)."""
import sys, os, itertools, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from build123d import *
import band as B

t = time.time()
P = B.build_all(); D = B.dummies()
asm = {'body': P['band_body'], 'plate': P['band_plate'], 'bar': P['band_esp32_bar']}
asm.update({'d_' + k: v for k, v in D.items()})
bad = []
for a, b in itertools.combinations(asm, 2):
    ba, bb = asm[a].bounding_box(), asm[b].bounding_box()
    if (ba.max.X < bb.min.X or bb.max.X < ba.min.X or ba.max.Y < bb.min.Y or bb.max.Y < ba.min.Y or ba.max.Z < bb.min.Z or bb.max.Z < ba.min.Z):
        continue
    try:
        v = (asm[a] & asm[b]).volume
    except Exception:
        v = -1
    if v > 0.05 or v < 0:
        bad.append((a, b, round(v, 2)))
for x in bad:
    print("OVERLAP", x)
print("checked %d parts in %.0f s, %d overlaps" % (len(asm), time.time() - t, len(bad)))
