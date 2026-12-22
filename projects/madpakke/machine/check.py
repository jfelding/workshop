"""Every solid against every other solid through the whole cycle (mesh booleans, mm^3)."""
import sys, time, multiprocessing as mp
import numpy as np, manifold3d as m3
from itertools import combinations
import cache
from motion import *
import parts as pt

LIMIT = .05
# springs are drawn at free length and are meant to shorten against the chassis
SPRINGS = {f'Soft spring {x} {y}' for x in (-25, 25) for y in (-18, 18)}
M = {}


def mat(p):
    t, r = p; A = np.eye(3); b = np.array(t, float)
    if r:
        ax, c, a = r; a = np.radians(a); c = np.array(c); C, S = np.cos(a), np.sin(a)
        A = np.array([[C, -S, 0], [S, C, 0], [0, 0, 1]]) if ax[2] else np.array([[1, 0, 0], [0, C, -S], [0, S, C]])
        b = b + c - A@c
    return np.column_stack([A, b])


def init(path):
    """Workers start clean and load plain arrays: forking a threaded boolean kernel deadlocks."""
    global M
    d = np.load(path, allow_pickle=True)['m'].item()
    M = {n: m3.Manifold(m3.Mesh64(vert_properties=v, tri_verts=f.astype(np.uint64))) for n, (v, f) in d.items()}
    assert all(m.status() == m3.Error.NoError for m in M.values())


def job(c):
    a, b, rel, u, n = c
    return a, b, u, n, (M[a] ^ M[b].transform(rel)).volume()


def cases(D, G, us):
    """Broad phase, then one test per distinct relative pose."""
    seen = {}; names = list(D)
    box = {n: (D[n][0].min(0), D[n][0].max(0)) for n in names}
    for u in us:
        q = state(u); T = {n: mat(pt.pose(G[n], q)) for n in names}
        lo, hi = {}, {}
        for n in names:
            if np.array_equal(T[n][:, :3], np.eye(3)): lo[n], hi[n] = box[n][0]+T[n][:, 3], box[n][1]+T[n][:, 3]; continue
            v = D[n][0]@T[n][:, :3].T + T[n][:, 3]; lo[n], hi[n] = v.min(0), v.max(0)
        for a, b in combinations(names, 2):
            if G[a] == G[b] or np.any(np.minimum(hi[a], hi[b])-np.maximum(lo[a], lo[b]) < 1e-4): continue
            Ra = T[a][:, :3]
            rel = np.column_stack([Ra.T@T[b][:, :3], Ra.T@(T[b][:, 3]-T[a][:, 3])])
            if {a, b} & SPRINGS and 'Tray chassis' in (a, b): continue
            k = a, b, tuple(np.round(rel, 4).ravel()+0.)
            if k in seen: seen[k][4] += 1
            else: seen[k] = [a, b, rel, u, 1]
    return list(seen.values())


if __name__ == '__main__':
    import tempfile, os
    t0 = time.time(); per = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    src = cache.load(); D = {n: q['fine'] for n, q in src.items()}; G = {n: q['group'] for n, q in src.items()}
    us = [TURNS*i/(9*per) for i in range(9*per+1)]
    if len(sys.argv) > 2:                  # dense pass across one hand-over in each direction
        us = [1+.5*h+.06*(i/per-1) for h in (0, 1) for i in range(2*per+1)]
    C = cases(D, G, us)
    print(len(D), 'solids,', len(us), 'positions,', len(C), 'distinct tests, prepared in', round(time.time()-t0, 1), 's', flush=True)
    p = os.path.join(tempfile.mkdtemp(), 'm.npz'); np.savez(p, m=np.array(D, dtype=object))
    tot = {}
    with mp.get_context('spawn').Pool(5, init, (p,)) as pool:
        for a, b, u, n, v in pool.imap_unordered(job, C, chunksize=16):
            if v > LIMIT:
                z = tot.setdefault((a, b), [0, 0, 0]); z[0] += n
                if v > z[1]: z[1], z[2] = v, u
    print(len(tot), 'penetrating pairs above', LIMIT, 'mm3,', round(time.time()-t0, 1), 's')
    for k, (c, v, u) in sorted(tot.items(), key=lambda x: -x[1][1]): print(f'  {k[0]} x {k[1]}: {c} positions, max {v:.2f} mm3 at turn {u:.3f}')
