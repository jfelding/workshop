"""Build the solids once per version of parts.py/motion.py; every other script reads the meshes."""
import hashlib, os, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def key(): return hashlib.sha1(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('parts.py', 'motion.py'))).hexdigest()[:12]
def path(): return os.path.join(tempfile.gettempdir(), f'madpakke-{key()}.npz')


def tess(s, tol, ang):
    v, f = s.tessellate(tol, ang)
    v = np.array([p.toTuple() for p in v]); f = np.array(f)
    k, i = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    f = i.reshape(-1)[f]
    return k, f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]


def load():
    if not os.path.exists(path()):
        import parts
        parts.build(); d = {}
        for n, (g, c, s) in parts.PARTS.items():
            view = tess(s, .12, .35)      # coarse first: the kernel reuses any finer mesh it already has
            v, f = tess(s, .03, .12)
            vol = np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum()/6
            assert abs(vol/s.Volume()-1) < .02, (n, vol, s.Volume())
            d[n] = dict(group=g, col=parts.COL[c], fine=(v, f), view=view)
        np.savez(path(), m=np.array(d, dtype=object))
    return np.load(path(), allow_pickle=True)['m'].item()


if __name__ == '__main__':
    d = load(); print(path(), len(d), 'solids', sum(len(q['fine'][1]) for q in d.values()), 'fine /', sum(len(q['view'][1]) for q in d.values()), 'view triangles')
