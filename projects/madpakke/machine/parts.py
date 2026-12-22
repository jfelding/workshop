"""Madpakke solids, drawn at u = 0 (parked). register(name, group, colour, solid)."""
import cadquery as cq
from math import *
from motion import *

PARTS = {}
COL = dict(green='155E58', ivory='EFECE0', orange='E2602A', steel='B9C2C4', brass='C9A24B',
           dark='2B3A3C', glass='CFE3DD', butter='F2D67A', cheese='F2B338', cuke='6FA84E',
           blade='DDE5E8', black='222222', paper='F7F2E2', sage='7FAE94')


def reg(name, group, col, s):
    s = s.val() if isinstance(s, cq.Workplane) and len(s.vals()) == 1 else cq.Compound.makeCompound(s.vals()) if isinstance(s, cq.Workplane) else s
    assert s.isValid() and s.Volume() > 0, name
    PARTS[name] = (group, col, s)


def B(x0, x1, y0, y1, z0, z1, r=0):
    w = cq.Workplane().box(x1-x0, y1-y0, z1-z0).translate(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    return w.edges('|Z').fillet(r) if r else w


def cyl(x, y, z0, z1, d): return cq.Workplane(origin=(x, y, z0)).circle(d/2).extrude(z1-z0)
def cylx(y, z, x0, x1, d): return cq.Workplane('YZ', origin=(x0, y, z)).circle(d/2).extrude(x1-x0)
def cyly(x, z, y0, y1, d): return cq.Workplane('XZ', origin=(x, y0, z)).circle(d/2).extrude(-(y1-y0))


def gear(n, m, z0, z1, bore, keep=None, phase=0., x=0, y=0, slack=.12, short=(), tip=0.):
    """20 degree involute gear. keep = set of teeth present (None = all)."""
    rp, rb = n*m/2, n*m/2*cos(radians(20)); ra, rr = rp+m*.95, rp-1.22*m
    inv = lambda r: tan(acos(rb/r)) - acos(rb/r) if r > rb else 0
    half = lambda r: pi/(2*n) + inv(rp) - inv(r) - slack/2/rp
    pts = []
    for i in range(n):
        c = 2*pi*i/n + radians(phase)
        if keep is not None and i not in keep:
            pts += [(rr, c - pi/n*.5), (rr, c + pi/n*.5)]; continue
        # hand-over: contact may begin/end exactly half a base pitch from the pitch point
        top = rp + tip if i in short else ra
        rs = [max(rb, rr+.01) + (top-max(rb, rr+.01))*q/4 for q in range(5)]
        pts += [(rr, c-half(rs[0]))] + [(r, c-half(r)) for r in rs] + [(r, c+half(r)) for r in rs[::-1]] + [(rr, c+half(rs[0]))]
    w = cq.Workplane(origin=(0, 0, z0)).polyline([(r*cos(a), r*sin(a)) for r, a in pts]).close().extrude(z1-z0)
    return w.cut(cyl(0, 0, z0-1, z1+1, bore)).translate((x, y, 0))


def hand(rp):
    s = pi*M*cos(radians(20))/2
    return sqrt(rp*rp + s*s + 2*rp*s*sin(radians(20))) - rp - .03


def sprocket(x, y, z0, z1, bore=6):
    w = cyl(x, y, z0, z1, 2*R-7.2)
    for i in range(10):
        a = 2*pi*(i+.5)/10
        t = cq.Workplane().polyline([(R-5, -2.6), (R-1, -1.5), (R+1.8, -.7), (R+1.8, .7), (R-1, 1.5), (R-5, 2.6)]).close().extrude(2)
        w = w.union(t.rotate((0, 0, 0), (0, 0, 1), degrees(a)).translate((x, y, (z0+z1)/2-1)))
    return w.cut(cyl(x, y, z0-1, z1+1, bore))


# --- shaft layout, all vertical -------------------------------------------------
CX, CL = XR+DP, XL+DP
W = (CX-54, 0.); Y1 = (CX-108, 0.); Y2 = (60., 0.)
CR = (345., 62.); M = 1.5
def _idler():
    d = hypot(CR[0]-W[0], CR[1]-W[1]); a, b = (40+26)*M/2, (20+26)*M/2
    q = (d*d+a*a-b*b)/(2*d); h = sqrt(a*a-q*q); ux, uy = (CR[0]-W[0])/d, (CR[1]-W[1])/d
    return W[0]+q*ux-h*uy, W[1]+q*uy+h*ux
ID = _idler()
NHALF = 24


def drive():
    reg('Base plate', 'static', 'dark', B(-104, 378, -135, 110, 3, 6, 12))
    for x in (-88, 362):
        for y in (-119, 94): reg(f'Foot {x} {y}', 'static', 'black', cyl(x, y, 0, 3, 22))
    # mesh phases
    a = degrees(atan2(ID[1]-W[1], ID[0]-W[0])); b = degrees(atan2(CR[1]-ID[1], CR[0]-ID[0]))
    # tooth of driver on the line of centres, gap of the driven gear facing it
    g1p = a; idp = a+180-180/26
    t = (b-idp) % (360/26); crp = b+180 + 180/20 + t*26/20
    reg('Input pinion 20T', 'crank', 'brass', gear(20, M, 7, 11.5, 8, None, crp, *CR))
    reg('Idler 26T', 'idler', 'brass', gear(26, M, 7, 11.5, 6.2, None, idp, *ID))
    reg('Idler pin', 'static', 'steel', cyl(*ID, 6, 12.5, 6))
    reg('Program wheel 40T', 'prog', 'brass', gear(40, M, 7, 11.5, 6, None, g1p, *W))
    reg('Program shaft', 'prog', 'steel', cyl(*W, 6, 19.5, 6))
    # W turns clockwise. First half turn drives Y (at -x), second half drives X (at +x)
    # teeth at angles 180 .. 360 at u=0 sweep past 180 as the wheel turns clockwise
    keep = set(range(24))
    reg('Half gear 24 of 48', 'prog', 'orange', 
        # stepped teeth: end teeth only in the upper half, so they pass over the
        # two half-height teeth of a gear that is still locked
        gear(48, M, 14.5, 16.4, 6, keep-{0, 23}, 180+3.75, *W)
        .union(gear(48, M, 16.6, 18.5, 6, keep, 180+3.75, *W, short=(0, 23), tip=hand(36)))
        .union(cyl(*W, 16.3, 16.7, 60).cut(cyl(*W, 16, 17, 6))))
    lock = cyl(*W, 12, 14, 80).cut(cyl(*W, 11, 15, 6))
    sect = cq.Workplane(origin=(*W, 11)).moveTo(0, 0).polyline(
        [(60*cos(radians(q)), 60*sin(radians(q))) for q in [178.5+183/20*i for i in range(21)]]).close().extrude(5)
    lock = lock.cut(sect.cut(cyl(*W, 10, 17, 55)))
    reg('Locking disc', 'prog', 'sage', lock)
    for nm, c, g, side in (('Slice gear 24T', Y1, 'yoke', 0), ('Tray gear 24T', (CX, 0.), 'spr', 180)):
        # at rest a half tooth pitch keeps the entering tooth in a gap
        reg(nm, g, 'brass', gear(24, M, 14.5, 16.4, 6, None, side, *c, short=(0,), tip=hand(18))
            .union(gear(24, M, 16.6, 18.5, 6, set(range(24))-{1, 23}, side, *c, short=(0,), tip=hand(18)))
            .union(cyl(*c, 16.3, 16.7, 30).cut(cyl(*c, 16, 17, 6))))
        d = cyl(*c, 12, 14, 38).cut(cyl(*c, 11, 15, 6)).cut(cyl(*W, 11, 15, 80.8))
        reg(nm.split()[0]+' lock', g, 'sage', d)
    # slicing train: two discs, one chain, one yoke rail
    for i, c in ((1, Y1), (2, Y2)):
        g = 'yoke' if i == 1 else 'yoke2'
        reg(f'Yoke shaft {i}', g, 'steel', cyl(*c, 6, 20, 6))
        reg(f'Yoke sprocket {i}', g, 'dark', sprocket(*c, 7, 11.5))
        reg(f'Yoke disc {i}', g, 'green', cyl(*c, 20, 23, 80))
        reg(f'Yoke pin {i}', g, 'steel', cyl(c[0], c[1]+HALF, 23, 27, 6))
        yo = B(c[0]-41, c[0]+41, HALF-7, HALF+7, 24, 27, 3).union(B(c[0]-8, c[0]+8, KEY0, HALF-6.5, 24, 27))
        reg(f'Yoke {i}', 'rail', 'steel', yo.cut(B(c[0]-38, c[0]+38, HALF-3.15, HALF+3.15, 23, 28, 3)))
    rail = B(18, 326, KEY0-1.5, KEY0+1.5, 27, 70).union(B(18, 326, KEY0-4.5, KEY0+4.5, 68, 70)) \
        .union(B(18, 326, KEY0-4.5, KEY0-2.6, 70, 76)).union(B(18, 326, KEY0+2.6, KEY0+4.5, 70, 76))
    for x in range(40, 320, 40): rail = rail.cut(B(x-14, x+14, -60, -50, 32, 62, 4))
    reg('Shift rail', 'rail', 'green', rail)
    # tray train
    reg('Tray shaft', 'spr', 'steel', cyl(CX, 0, 6, 35, 6))
    reg('Tray sprocket', 'spr', 'dark', sprocket(CX, 0, 29.5, 33.5))
    reg('Return sprocket', 'spr2', 'dark', sprocket(CL, 0, 29.5, 33.5))
    reg('Return pin', 'static', 'steel', cyl(CL, 0, 6, 35, 6))


def tray():
    for y in (-44, 44): reg(f'Tray rod {y}', 'static', 'steel', cylx(y, 41, -56, 375, 5))
    reg('Chain pin', 'pin', 'steel', cyl(DP, -R, 28.5, 38.8, 4))
    b = B(82, 96, -48, 48, 36, 39).cut(B(86.8, 91.2, -20, 20, 35, 40, 2.1))
    for y in (-44, 44): b = b.union(cylx(y, 41, 82, 96, 8)).cut(cylx(y, 41, 80, 98, 5.2))
    for k in (-1, 1):
        c = B(80, 96, *sorted((k*48.5, k*50)), 36, 77).cut(B(82, 101, 40, 60, 52, 56) if k > 0 else B(82, 101, -60, -40, 52, 56))
        c = c.cut(B(82, 86.4, *sorted((k*40, k*60)), 52, 72))
        b = b.union(c).union(B(82, 96, *sorted((k*47, k*49)), 36, 39))
    b = b.union(B(80, 84, -50, 50, 73, 77))
    for y in (-30, 30): b = b.union(B(50, 82, y-2, y+2, 73, 77))
    b = b.union(B(49.2, 51.2, -37, 37, 63.5, 89))
    reg('Pusher', 'gantry', 'orange', b)
    # tray chassis on four rollers, sprung bread plate above
    ch = B(-44, 44, -43, 43, 53.5, 54.5)
    for k in (-1, 1): ch = ch.union(B(30, 86, *sorted((k*38, k*43)), 53.5, 54.5)).union(cyly(84, 54, *sorted((k*39, k*49.8)), 3))
    for x, y in ((-12, 28), (35, 34)):
        for k in (-1, 1):
            ch = ch.union(B(x-3, x+3, k*y+1.7, k*y+3, 48, 53.6)).union(cyly(x, 50, k*y-1.4, k*y+2, 2))
            reg(f'Roller {x} {k}', 'tray', 'black', cyly(x, 50, k*y-1.3, k*y+1.3, 6).cut(cyly(x, 50, k*y-3, k*y+3, 2.02)))
    for k in (-1, 1):                      # the tracks rise through these slots
        for y, lo, hi in ((28, -20, -4), (34, 27, 43)):
            for a, b_ in ((-46, lo), (hi, 46)): ch = ch.cut(B(a, b_, *sorted((k*y-1.5, k*y+1.5)), 53, 55))
    for x in (-25, 25):
        for y in (-18, 18): ch = ch.cut(cyl(x, y, 50, 57, 5.4))
    reg('Tray chassis', 'tray', 'steel', ch)
    pl = B(-48.3, 48.3, -47.7, 47.7, 60, 62, 4)
    for k in (-1, 1): pl = pl.union(B(-40, 40, *sorted((k*47.6, k*48.3)), 60, 65))
    for x in (-25, 25):
        for y in (-18, 18):
            pl = pl.union(cyl(x, y, 52.6, 60.5, 4.8))
            reg(f'Soft spring {x} {y}', 'spring', 'brass', cyl(x, y, 54.6, 59.9, 8).cut(cyl(x, y, 54, 61, 6)))
    for k in (-1, 1): pl = pl.cut(B(-4, 50, *sorted((k*26.5, k*29.5)), 59, 63))
    reg('Bread plate', 'plate', 'ivory', pl)
    # contour tracks: seat height minus 15 = roller contact line
    for off, y, x0, x1 in ((-12, 28, -56, 275), (35, 34, 24, 375)):
        n = 220
        def top(x):                        # envelope of a 6 mm roller following the seat height
            return min(contour(x+d*.25-off)-12-sqrt(9-(d*.25)**2) for d in range(-12, 13)) - .02
        pts = [(x, top(x)) for x in [x0+(x1-x0)*i/n for i in range(n+1)]]
        for k in (-1, 1):
            w = cq.Workplane('XZ', origin=(0, k*y-1, 0)).polyline([(x0, 40.2)]+pts+[(x1, 40.2)]).close().extrude(-2)
            if off < 0:
                for x in (60, 150, 240): w = w.union(B(x-4, x+4, *sorted((k*29, k*33)), 40.2, 44))
            reg(f'Contour track {"front" if off < 0 else "rear"} {k}', 'static', 'green', w)
    reg('Key', 'key', 'orange', cyl(38, KEY0, 71, 91.5, 4.4))
    cb = B(31, 45, -131, -51, 78, 81).cut(B(35.6, 40.4, -128, -52, 77, 82, 2.3))
    reg('Key comb', 'comb', 'steel', cb)
    reg('Comb ledge', 'static', 'green', B(-40, 335, -132, -127.2, 76.3, 77.8))


def cassette(j):
    nm, t = FILL[j]; X = XS[j]; g = f'gate{j}'; col = {'butter': 'butter', 'cucumber': 'cuke', 'cheese': 'cheese'}[nm]
    N = nm.capitalize()
    fl = B(-42.3, 42.3, -60, 34, G, F, 2)
    for k in (-1, 1): fl = fl.union(B(*sorted((k*41.1, k*42.3)), 30, 104, G, F+t+1.2))
    fl = fl.union(B(33, 43-.7, -60, -57.6, 84, G+.5)).union(B(33, 43-.7, -52.4, -50, 84, G+.5))
    reg(f'{N} sliding floor', g, 'ivory', fl.translate((X, 0, 0)))
    kn = cq.Workplane('YZ', origin=(-41.1, 0, 0)).polyline([(36, F+t), (104, F+t), (104, F+t+1.2), (41, F+t+1.2)]).close().extrude(82.2)
    reg(f'{N} knife', g, 'blade', kn.translate((X, 0, 0)))
    zc = F+t+1.5
    ch = B(-42.5, 42.5, -35.6, 34.6, zc, 193, 1.5).cut(B(-41, 41, -33.6, 33, zc-1, 200, 1))
    if nm == 'cucumber':
        ch = ch.union(B(-41.5, 41.5, -34, 33.5, zc, 193))
        for x in (-20.4, 20.4): ch = ch.cut(cyl(x, 0, zc-1, 200, 40.4))
    ch = ch.union(B(-40.8, 40.8, -35.6, -33.9, F+.3, zc+1))              # fixed cutting lip
    ch = ch.cut(B(-42.3, 42.3, -37, -33.0, F-1, F+.3))
    ch = ch.union(B(-42.5, 42.5, -61, -35, 101.2, 102.7)).union(B(-42.5, 42.5, -66, -60, 101.2, 102.7))
    ch = ch.union(B(-42.5, 42.5, 34, 104, 103, 104.2)).union(B(-42.5, 42.5, 104.4, 106.8, 94.1, 104.2))
    reg(f'{N} box', f'box{j}', 'glass', ch.translate((X, 0, 0)))
    fw = cyl(-20.4, 0, 186, 189, 39).union(cyl(20.4, 0, 186, 189, 39)) if nm == 'cucumber' else B(-39.5, 39.5, -31.5, 31.5, 186, 189, 2)
    reg(f'{N} follower', f'food{j}w', col, fw.translate((X, 0, 0)))


def bread():
    # chimney: outer walls carry two thin cross ties; 99 x 98 clear inside
    c = B(-52.5, 52.5, -58, 58, 113, 193, 2).cut(B(-50, 50, -49, 49, 112, 194, 2))
    c = c.union(B(-52.5, -51.4, -48, 104, 94, 114)).union(B(51.4, 52.5, -48, 104, 94, 114))
    c = c.union(B(-52.5, 52.5, 104.4, 106.8, 94.1, 104)).union(B(-52.5, 52.5, -66, -57, 113, 115))
    reg('Bread chimney', 'boxb', 'glass', c)
    for k in (-1, 1):
        p = [(49.6, 111), (49.6, 100), (49.6, 94.5), (44, 94.5), (44, 94), (46.5, 93), (51.6, 93), (52.4, 102.5), (51.6, 111)]
        r = cq.Workplane('YZ', origin=(-42, 0, 0)).polyline([(k*y, z) for y, z in p]).close().extrude(52)
        r = r.union(cylx(k*51, 102.5, -44, 45 if k < 0 else 12, 2.6))
        for x in range(-36, 10, 9): r = r.union(cylx(k*51, 102.5, 0, 1, 1)).union(cyly(x, 109.5, *sorted((k*48.9, k*50.5)), 1.4))
        if k < 0: r = r.union(cq.Workplane('YZ', origin=(34.5, 0, 0)).polyline([(-50, 103), (-52.6, 103), (-54.4, 96.2), (-53, 95.6), (-50, 100)]).close().extrude(7))
        reg(f'Bread rocker {k}', 'rockN' if k < 0 else 'rockP', 'orange', r)
    s = B(33, 43, -60, -49.2, G, F).union(B(33, 43, -60, -57.6, 84, G+.5)).union(B(33, 43, -52.4, -50, 84, G+.5)).union(B(34, 42, -56.6, -54.6, F, 96.8))
    reg('Bread release slide', 'bslide', 'ivory', s)
    reg('Bread follower', 'foodbw', 'sage', B(-48, 48, -46, 46, 195, 197, 3))


def wrapper():
    jx = -62
    s = B(19, 29, -61.8, -50, G, F).cut(B(18.9, 29.1, -60.1, -57.5, 90, 96)).union(B(19, 21, -61.8, -57, F, F+1.6)).union(B(27, 29, -61.8, -57, F, F+1.6))
    s = s.union(B(19, 29, -52.4, -50, 84, G+.5)).union(B(-56, 19.5, -61.8, -57.6, G, F)).union(B(-56.6, -54.6, -61.8, 77, G, F))
    reg('Jaw arming latch', 'latch', 'orange', B(21.5, 26.5, -60, -57.6, 84, 96.8))
    pl = B(-56.6, -54.6, -61.8, 77, G, 134)
    d = JAW_UP-JAW_DOWN
    for y in (-55., 5.):
        # slot rides up along +y: moving the plate by -STROKE lowers the follower
        a = atan2(-d, STROKE)
        L = hypot(d, STROKE)
        q = cq.Workplane('YZ', origin=(-58, y+STROKE/2, 130-d/2)).transformed(rotate=(0, 0, degrees(a))).slot2D(L+4.3, 4.3).extrude(5)
        pl = pl.cut(q)
    reg('Jaw wedge slide', 'jaw', 'green', s.union(pl))
    b = B(jx-4, jx+4, -72, 72, 94.5, 99).cut(B(jx-.4, jx+.4, -73, 73, 94, 96.5))
    for y in (-55, 5): b = b.union(B(jx-1.5, jx+1.5, y-4, y+4, 98, 134)).union(cylx(y, 130, jx+1, -54.8, 4))
    reg('Crimp jaw', 'jawbar', 'steel', b)
    reg('Cut-off blade', 'jawbar', 'blade', B(jx-.35, jx+.35, -71, 71, 93.1, 96.4))
    reg('Anvil', 'static', 'steel', B(jx-4, jx+4, -74, 74, 57, 61.4).cut(B(jx-.6, jx+.6, -75, 75, 59.8, 62)))
    for nm, z, dd in (('Lower', 23, 30), ('Upper', 172, 30)):
        reg(f'{nm} madpapir roll', f'roll{nm[0]}', 'paper', cyly(-85, z, -72, 72, dd).cut(cyly(-85, z, -73, 73, 14)))
        reg(f'{nm} roll spindle', 'static', 'steel', cyly(-85, z, -78, 78, 6))
    for k in (-1, 1):
        for nm, z in (('low', 67), ('high', 78.2)):
            w = cq.Workplane('XZ', origin=(-86, k*66-3, z)).polyline(
                [((5.5 if i % 2 else 5.0)*cos(2*pi*i/40), (5.5 if i % 2 else 5.0)*sin(2*pi*i/40)) for i in range(40)]).close().extrude(-6)
            reg(f'Edge crimp wheel {nm} {k}', f'wheel{nm}', 'brass', w.cut(cyly(-86, z, k*66-4, k*66+4, 3.02)))
            reg(f'Wheel pin {nm} {k}', 'static', 'steel', cyly(-86, z, *sorted((k*62, k*78)), 3))


def shell():
    out = B(-104, 378, -135, 110, 6, 90, 12).cut(B(-101, 375, -132, 107, 5, 91, 10))
    out = out.cut(B(-110, -95, -76, 76, 58, 91))
    reg('Lower housing', 'static', 'ivory', out)
    up = B(-104, 378, -135, 110, 90.2, 196, 12).cut(B(-101, 375, -132, 107, 90, 197, 10)).cut(B(-110, -95, -76, 76, 90, 97))
    up = up.union(B(-50, 375.5, -66, -60.2, 97, 101)).union(B(-40, 335, 103.6, 107.2, 91, 94) .cut(B(-60, 340, 100, 104.1, 90, 95)))
    for x, y in ((-100, 0),): pass
    reg('Pantry frame', 'pantry', 'green', up)
    ld = B(-104, 378, -135, 110, 197.2, 200, 12).cut(cyl(*CR, 190, 210, 11))
    reg('Lid', 'lid', 'glass', ld)
    reg('Crank shaft', 'crank', 'steel', cyl(*CR, 6, 203, 8))
    reg('Crank arm', 'crank', 'orange', B(CR[0]-78, CR[0]+9, CR[1]-9, CR[1]+9, 203, 208, 8.9))
    reg('Folding knob', 'crank', 'ivory', cyl(CR[0]-69, CR[1], 208, 213, 20))
    reg('Shaft bush', 'static', 'brass', cyl(*CR, 82, 90, 14).cut(cyl(*CR, 80, 92, 8.1)))
    reg('Shaft bracket', 'static', 'green', B(352.5, 375, 56, 68, 82, 90).cut(cyl(*CR, 80, 92, 15)))
    reg('Bulkhead', 'static', 'green', B(-62, -56.1, -48, 48, 6, 56).cut(B(-63, -55, -30, 30, 5, 36)))


def pose(group, q):
    """[translation, (axis, pivot, degrees)|None] taking a part from u=0 to state q."""
    z = (0., 0., 0.)
    Z = lambda c, a: (z, ((0, 0, 1), (c[0], c[1], 0.), a))
    X = lambda y, zz, a: (z, ((1, 0, 0), (0., y, zz), a))
    dz = q['seat']-SEAT0
    if group == 'crank': return Z(CR, q['crank'])
    if group == 'idler': return Z(ID, -q['crank']*20/26)
    if group == 'prog': return Z(W, q['prog'])
    if group == 'yoke': return Z(Y1, q['yok'])
    if group == 'yoke2': return Z(Y2, q['yok'])
    if group == 'spr': return Z((CX, 0), q['spr'])
    if group == 'spr2': return Z((CL, 0), q['spr'])
    if group == 'rail': return (0., q['rail'], 0.), None
    if group == 'pin': return (q['gantry'], q['pin_y']+R, 0.), None
    if group == 'gantry': return (q['gantry'], 0., 0.), None
    if group == 'tray': return (q['tray'], 0., dz), None
    if group in ('plate', 'spring'): return (q['tray'], 0., dz-q['squash']), None
    if group == 'key': return (q['comb'], q['rail'], 0.), None
    if group == 'comb': return (q['comb'], 0., 0.), None
    if group.startswith('gate'): return (0., q['gate'][int(group[4])], 0.), None
    if group == 'bslide': return (0., q['bread'], 0.), None
    if group == 'rockN': return X(-51., 102.5, -q['rocker'])
    if group == 'rockP': return X(51., 102.5, q['rocker'])
    if group == 'jaw': return (0., q['jaw'], 0.), None
    if group == 'latch': return (0., q['jaw'], 0. if q['armed'] else 8.6), None
    if group == 'jawbar': return (0., 0., q['jawz']-JAW_UP), None
    return z, None


def build():
    PARTS.clear()
    drive(); tray(); bread(); wrapper(); shell()
    for j in (1, 2, 3): cassette(j)
    return PARTS


if __name__ == '__main__':
    import sys, time
    t = time.time(); build()
    bb = cq.Compound.makeCompound([s for _, _, s in PARTS.values()]).BoundingBox()
    print(len(PARTS), 'solids', round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1), round(time.time()-t, 1), 's')
