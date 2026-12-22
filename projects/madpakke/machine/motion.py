"""Madpakke motion law. mm, degrees, z=0 is the worktop.

One input: u = program turns, 0..9 (= 18 crank turns). Every position below is a
function of u only. x: along the row, exit at -x. y: slicing direction. z: up.
"""
from math import pi, cos, sin, sqrt, floor, degrees

P = 95.25                 # 10 links of 9.525 mm chain = one station
R = 10*9.525/(2*pi)       # 10-tooth sprocket
LOOP = 9*P
DP = 89.0                 # chain pin sits this far behind the sandwich centre
XR = 3*P - pi*R/2         # right / left sprocket centres (sandwich reference)
XL = XR - (4.5*P - pi*R)
HALF = 34.8               # yoke crank radius
STROKE = 2*HALF
G = 92.5                  # underside of all gates
F = 94.5                  # food rests here
SEAT0, CREST, DIP = 62.0, 77.5, 69.5
KEY0 = -55.0
BREAD = (98.0, 95.0, 10.0)
BLOCK = (80.0, 64.0)
#            name       slice mm
FILL = {1: ('butter', 0.8), 2: ('cucumber', 2.5), 3: ('cheese', 3.0)}
TURNS = 9
CRANK_PER_TURN = 2
STATION = [0, 1, 2, 3, 2, 1, 0, -1, -1]     # where the tray stands on turn k
JAW_UP, JAW_DOWN = 94.5, 62.0


def pin(s):
    """Chain pin (x relative to sandwich reference, y)."""
    s %= LOOP
    q = pi*R/2
    a = s - 3*P                       # distance past the right apex
    if a > LOOP/2: a -= LOOP
    if abs(a) <= q: return XR + R*cos(a/R), R*sin(a/R)
    b = s - 7.5*P                     # distance past the left apex
    if b < -LOOP/2: b += LOOP
    if abs(b) <= q: return XL - R*cos(b/R), -R*sin(b/R)
    if -LOOP/2 < a < 0 and s < 3*P or s > 7.5*P:
        d = s if s < 3*P else s - LOOP
        return d, -R
    return XR - (a - q), R


XS = {k: pin(k*P)[0] for k in range(4)}
XS[-1] = pin(7*P)[0]


def smooth(a): return (1 - cos(pi*min(1, max(0, a))))/2


def contour(x):
    """Static track height under the tray, as bread seat height."""
    if x <= 0: return SEAT0
    flat = 5
    if x < XS[1]: return SEAT0 + (CREST-SEAT0)*smooth((x-4)/(XS[1]-flat-4))
    for a, b in ((XS[1], XS[2]), (XS[2], XS[3])):
        if x <= b:
            m = (a+b)/2; h = (b-a)/2 - flat
            return CREST - (CREST-DIP)*smooth(1 - max(0, abs(x-m))/h)
    return CREST


def layers(u):
    """[(name, thickness, fraction laid)] from the bottom up."""
    out = []
    for k in range(7):
        if u <= k: break
        psi = 2*pi*min(1, (u-k)*2)
        st = STATION[k]
        if st == 0:
            out.append(('rye', BREAD[2], smooth((psi/(2*pi)-.12)/.22)))
        else:
            n, t = FILL[st]
            y = 36 - HALF*(1-cos(min(psi, pi)))
            out.append((n, t, min(1, max(0, (32-y)/64))))
    return [q for q in out if q[2] > 0]


def state(u):
    u = min(max(u, 0), TURNS)
    k = min(int(floor(u)), TURNS-1)
    f = u - k
    psi = 4*pi*min(f, .5)             # yoke disc, one turn in the first half
    idx = max(0, f-.5)*2              # chain index in the second half
    s = (k+idx)*P
    x, py = pin(s)
    dy = -HALF*(1-cos(psi))
    st = STATION[k] if f < .5 else None
    L = layers(u)
    h = sum(t for n, t, q in L if q > .02)
    tray = max(x, 0.)
    comb = max(x, -14.)
    seat = contour(tray)
    squash = max(0, seat + h - G) if tray > 20 else 0
    gate = {j: (dy if st == j else 0.) for j in (1, 2, 3)}
    bread = dy if st == 0 else 0.
    jaw = dy if k == 8 else 0.
    # packed lunch keeps the furthest position the pusher has reached
    push = 0. if u < 6.5 else (min(0., x) if s < 7.5*P else XL-R)
    return dict(u=u, k=k, crank=-360*CRANK_PER_TURN*u, prog=-360*u,
                yok=degrees(psi) + 360*k, spr=360*(k+idx), s=s, pin_y=py,
                gantry=x, tray=tray, comb=comb, seat=seat, squash=squash,
                rail=dy, gate=gate, bread=bread,
                rocker=30*min(1, -bread/8), jaw=jaw,
                jawz=JAW_UP - (JAW_UP-JAW_DOWN)*(-jaw/STROKE),
                armed=1. if s >= 7.5*P and u < 8.5 else 0.,
                push=push, h=h, layers=L)


if __name__ == '__main__':
    N = 18000
    worst = dict(top=0, squash=0, gap=9, jump=0)
    prev = None
    bad = []
    for i in range(N+1):
        q = state(TURNS*i/N)
        top = q['seat'] - q['squash'] + q['h']
        worst['top'] = max(worst['top'], top)
        worst['squash'] = max(worst['squash'], q['squash'])
        moving = q['rail'] != 0
        if moving and prev and abs(q['gantry']-prev['gantry']) > 1e-9: bad.append(('tray moves during slice', q['u']))
        between = q['tray'] > 20 and min(abs(q['tray']-XS[j]) for j in (1, 2, 3)) > 40
        if between: worst['gap'] = min(worst['gap'], G-top)
        if top > G+1e-6: bad.append(('pile hits gate', q['u'], top))
        if prev: worst['jump'] = max(worst['jump'], abs(q['gantry']-prev['gantry']), abs(q['rail']-prev['rail']))
        # sandwich must be clear of the cutter plane whenever the jaw is down
        if q['jaw'] < -1:
            tail = 49 + XL - R
            if tail > -72: bad.append(('jaw on sandwich', q['u'], tail))
            if 49+q['gantry'] < -53: bad.append(('jaw on pusher', q['u']))
        prev = q
    a, b = state(0), state(TURNS)
    home = max(abs(a[z]-b[z]) for z in ('gantry', 'tray', 'rail', 'jaw', 'seat'))
    print('stations x', {k: round(v, 2) for k, v in XS.items()}, ' full push', round(XL-R, 2))
    print('samples', N+1, {k: round(v, 3) for k, v in worst.items()}, 'home error', home)
    print('final layers', [(n, t) for n, t, f in b['layers']], 'height', round(b['h'], 2))
    print('violations', len(bad), bad[:6])
