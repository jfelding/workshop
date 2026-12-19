"""The plate's artwork boundary as SVG and DXF, seen from the back of the phone (camera at top left).

Three outlines, in mm, origin at the bumper's top left corner seen from the back:
- `plate`: the plate's outer (decorated) face, inside its edge chamfer. Paint stops here.
- `window`: the camera window, at its outer chamfer. Keep it empty.
- `safe`: 1.5 mm inside both. Keep anything that must not be cut off inside it.
The plate prints face down, so art on the outer face is the first layers; mirror it in the slicer, not here.
"""
import math

from workshop.measure import dims

import measurements as m
import xa

dim = dims(m)
SAFE = 1.5
SEG = 8           # straight segments per 90° of corner arc in the DXF and SVG polylines


def rounded(x0, x1, y0, y1, r):
    """Closed polyline of a rounded rectangle (frame coordinates), counter-clockwise."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for i in range(SEG + 1):
            a = math.radians(a0 + 90 * i / SEG)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def outlines(b):
    """{name: [(u, v)...]} with u across from the button side, v down from the top, both in mm."""
    s, u, f = dim('RAIL_STEM'), dim('RAIL_UNDERCUT'), dim('FIRST_LAYER_RELIEF')
    i = s + u + f            # the outer face's inset from the bumper outside (zero gap; a gap only shrinks it)
    plate = rounded(b.x0 + (i if b.dropin else 0), b.x1 - i, b.y0 + i, b.y1 - i, b.Ro - i)
    x0, x1, y0, y1 = xa.window(b, 0, 0)
    c, r = dim('WINDOW_CHAMFER'), dim('WINDOW_R')
    window = rounded(x0 - c, x1 + c, y0 - c, y1 + c, r + c)
    safe = rounded(b.x0 + SAFE, b.x1 - i - SAFE, b.y0 + i + SAFE, b.y1 - i - SAFE, b.Ro - i - SAFE)
    keep_off = rounded(x0 - c - SAFE, x1 + c + SAFE, y0 - c - SAFE, y1 + c + SAFE, r + c + SAFE)
    view = lambda pts: [(round(b.y1 - y, 3), round(b.x1 - x, 3)) for x, y in pts]
    return {'plate': view(plate), 'window': view(window), 'safe': view(safe), 'window_keep_off': view(keep_off)}


def svg(o, w, h):
    style = {'plate': 'stroke:#000;stroke-width:0.3', 'window': 'stroke:#000;stroke-width:0.3',
             'safe': 'stroke:#0a7;stroke-width:0.2;stroke-dasharray:1 1',
             'window_keep_off': 'stroke:#0a7;stroke-width:0.2;stroke-dasharray:1 1'}
    paths = ''.join(f'<path id="{k}" style="fill:none;{style[k]}" d="M ' + ' L '.join(f'{u},{v}' for u, v in p)
                    + ' Z"/>\n' for k, p in o.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n'
            f'<title>Xperia XA backplate artwork boundary, seen from the back (camera top left), mm</title>\n'
            f'{paths}</svg>\n')


def dxf(o):
    """Minimal R12 DXF: one closed POLYLINE per outline, on a layer named after it, units mm."""
    out = ['0', 'SECTION', '2', 'HEADER', '9', '$INSUNITS', '70', '4', '0', 'ENDSEC', '0', 'SECTION', '2', 'ENTITIES']
    for k, p in o.items():
        out += ['0', 'POLYLINE', '8', k, '66', '1', '70', '1']
        for u, v in p:
            out += ['0', 'VERTEX', '8', k, '10', f'{u:.3f}', '20', f'{-v:.3f}']   # DXF y up: v down becomes -v
        out += ['0', 'SEQEND', '8', k]
    out += ['0', 'ENDSEC', '0', 'EOF']
    return '\n'.join(out) + '\n'


def write_artwork(b, out):
    o = outlines(b)
    w, h = round(b.y1 - b.y0, 2), round(b.x1 - b.x0, 2)
    (out / 'artwork.svg').write_text(svg(o, w, h))
    (out / 'artwork.dxf').write_text(dxf(o))
    print(f'artwork boundary: plate face {w - 2 * (dim("RAIL_STEM") + dim("RAIL_UNDERCUT")):.1f} mm wide '
          f'→ {out / "artwork.svg"}, artwork.dxf')
