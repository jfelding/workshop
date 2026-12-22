"""Clearance alone could mean the gears never touch. Nudge each gear both ways: something must stop it."""
import numpy as np, manifold3d as m3, cache, parts as pt
from check import mat
from motion import *
D = cache.load()
S = {n: m3.Manifold(m3.Mesh64(vert_properties=q['fine'][0], tri_verts=q['fine'][1].astype(np.uint64))) for n, q in D.items()
     if n in ('Half gear 24 of 48', 'Locking disc', 'Slice gear 24T', 'Slice lock', 'Tray gear 24T', 'Tray lock')}
for nm, grp, c, on in (('Slice', 'yoke', pt.Y1, 0), ('Tray', 'spr', (pt.CX, 0), 1)):
    play = {'driving': [], 'resting': []}
    for i in range(80):
        u = 1 + (i+.5)/80; q = state(u); w = mat(pt.pose('prog', q))
        a, l = S['Half gear 24 of 48'].transform(w), S['Locking disc'].transform(w)
        k = 'yok' if grp == 'yoke' else 'spr'
        def hits(d):
            m = mat(pt.pose(grp, {**q, k: q[k]+d}))
            return (S[f'{nm} gear 24T'].transform(m) ^ a).volume() + (S[f'{nm} lock'].transform(m) ^ l).volume() > .02
        r = []
        for sg in (1, -1):
            lo, hi = 0., 12.
            if not hits(sg*hi): r.append(99); continue
            for _ in range(8):
                mid = (lo+hi)/2
                if hits(sg*mid): hi = mid
                else: lo = mid
            r.append(hi)
        play['driving' if (u % 1 >= .5) == bool(on) else 'resting'].append(max(r))
    for k, v in play.items(): print(f'{nm} gear {k}: {len(v)} positions, worst free play {max(v):.2f} deg, uncontrolled {sum(x > 90 for x in v)}')
