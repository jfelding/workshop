"""The machine as things to print: bed fit, thin walls, and running gaps. Reads the cached meshes."""
import sys, multiprocessing as mp, numpy as np, manifold3d as m3
import cache, check, parts as pt
from motion import state
BEDS = {'P3C': (256, 256, 260), 'Neptune': (220, 220, 270)}
SLIDE = .25      # 0.5 mm total between sliding printed parts (Neptune PLA, workshop materials/fits.md)
BOUGHT = ('shaft', 'pin', 'rod', 'spindle', 'spring', 'roll', 'blade', 'knife', 'Foot', 'Roller')

if __name__ == '__main__':
    src = cache.load()
    M = {n: m3.Manifold(m3.Mesh64(vert_properties=q['fine'][0], tri_verts=q['fine'][1].astype(np.uint64))) for n, q in src.items()}
    printed = [n for n in M if not any(b.lower() in n.lower() for b in BOUGHT)]
    size = {n: np.ptp(src[n]['fine'][0], axis=0) for n in M}
    print(len(M), 'solids,', len(printed), 'would be printed')
    for b, bed in BEDS.items():
        print(b, 'too big in every axis-aligned pose:', [f'{n} {max(size[n]):.0f}' for n in printed if any(x > y for x, y in zip(sorted(size[n]), sorted(bed)))])
    thin = []
    for n in printed:
        s = min(size[n])
        if s < 1.2: thin.append((n, round(float(s), 2)))
    print('whole part thinner than 1.2:', thin)
    # smallest gap ever seen between parts that move relative to each other
    G = {n: q['group'] for n, q in src.items()}; best = {}
    for u in np.linspace(0, 9, 55):
        q = state(u); T = {n: check.mat(pt.pose(G[n], q)) for n in printed}
        P = {n: M[n].transform(T[n]) for n in printed}; bb = {n: np.array(P[n].bounding_box()) for n in printed}
        for i, a in enumerate(printed):
            for b in printed[i+1:]:
                if G[a] == G[b] or np.any(np.minimum(bb[a][3:], bb[b][3:])-np.maximum(bb[a][:3], bb[b][:3]) < -SLIDE): continue
                k = tuple(sorted((G[a], G[b]))) + (a, b)
                if best.get(k, 9) > 0: best[k] = min(best.get(k, 9), P[a].min_gap(P[b], 1.))
    tight = sorted((round(v, 2), k[2], k[3]) for k, v in best.items() if v < SLIDE)
    print(len(tight), 'moving printed pairs closer than', SLIDE, 'per side:')
    for t in tight: print('  ', *t, sep=' | ')
