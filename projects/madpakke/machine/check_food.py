"""The growing sandwich against every solid, 901 positions. It may only touch the tray plate, pusher and gates."""
import numpy as np, manifold3d as m3, cache, parts as pt
from check import mat
from motion import *
D = cache.load(); tot = {}; n = 0
S = {k: m3.Manifold(m3.Mesh64(vert_properties=q['fine'][0], tri_verts=q['fine'][1].astype(np.uint64))) for k, q in D.items()}
box = {k: (q['fine'][0].min(0), q['fine'][0].max(0)) for k, q in D.items()}
for i in range(901):
    q = state(i/100); x = q['push'] or q['tray']; z = q['seat']-q['squash']
    slabs = []
    for nm, t, f in q['layers']:
        if nm == 'rye':
            if f < 1: continue                                   # still falling inside the chimney
            slabs.append((49, 47.5, z, z+t))
        elif f > .02: slabs.append((40, 32, z, z+t))
        z += t
    for a, b, z0, z1 in slabs:
        m = m3.Manifold.cube([2*a-.1, 2*b-.1, z1-z0-.1]).translate([x-a+.05, -b+.05, z0+.05])
        lo, hi = np.array([x-a, -b, z0]), np.array([x+a, b, z1])
        for k, p in D.items():
            T = mat(pt.pose(p['group'], q))
            if p['group'] in ('crank', 'idler', 'prog', 'yoke', 'yoke2', 'spr', 'spr2'): continue      # shafts and gears: below z 35 or at the crank corner
            if np.array_equal(T[:, :3], np.eye(3)) and np.any(np.minimum(hi, box[k][1]+T[:, 3])-np.maximum(lo, box[k][0]+T[:, 3]) < .05): continue
            n += 1; v = (m ^ S[k].transform(T)).volume()
            if v > .5 and v > tot.get(k, (0, 0))[0]: tot[k] = round(v, 1), i/100
print(n, 'food tests,', len(tot), 'solids cut into the sandwich', tot)
