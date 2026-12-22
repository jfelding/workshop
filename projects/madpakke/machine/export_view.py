"""Pack meshes and the checked motion table into one offline HTML file."""
import base64, json, sys, numpy as np, cache, parts as pt
from motion import *
D = cache.load(); blob = b''; meshes = []
for n, q in D.items():
    v, f = q['view']; v = np.round(v*50).astype('<i2').tobytes(); f = f.astype('<u2').tobytes()
    if len(v) % 4: v += b'\0\0'
    if len(f) % 4: f += b'\0\0'
    meshes.append(dict(n=n, g=q['group'], c=q['col'], v=[len(blob), len(q['view'][0])*3], f=[len(blob)+len(v), len(q['view'][1])*3])); blob += v+f
N = 100; qs = [state(i/N) for i in range(TURNS*N+1)]
groups = sorted({m['g'] for m in meshes}); tab = {}
for g in groups:
    ps = [pt.pose(g, q) for q in qs]
    a = [[round(x, 3) for x in p[0]] + [round(p[1][2], 3) if p[1] else 0] for p in ps]
    r = ps[0][1]
    if any(x != a[0] for x in a) or any(a[0]): tab[g] = dict(axis=r[0] if r else None, piv=r[1] if r else None, k=a)
food = [dict(tray=round(q['tray'], 3), z=round(q['seat']-q['squash'], 3), push=round(q['push'], 3), s=round(q['s'], 3), jaw=round(q['jaw'], 3),
             gate=[round(q['gate'][j], 3) for j in (1, 2, 3)], bread=round(q['bread'], 3), l=[[n, t, round(f, 4)] for n, t, f in q['layers']]) for q in qs]
data = dict(N=N, turns=TURNS, meshes=meshes, tab=tab, food=food, xs=[XS[j] for j in range(4)], P=P, R=R, XR=XR, XL=XL, DP=DP, F=F, G=G, fill=[FILL[j] for j in (1, 2, 3)])
t = open('viewer.html').read(); js = open(sys.argv[1]).read().replace('</script', '<\\/script')
out = t.replace('/*DATA*/', json.dumps(data, separators=(',', ':'))).replace('/*BLOB*/', base64.b64encode(blob).decode()).replace('/*JS*/', js)
open(sys.argv[2], 'w').write(out); print(sys.argv[2], len(out)//1024, 'KB')
