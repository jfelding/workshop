"""Artwork on a backplate: a 2D design cut through the plate (a negative) or inlaid in a second colour.

Designs live in (u, v) mm, as in artwork.py: seen from the back of the phone, u across from the button side,
v down from the top, camera at top left. Nothing here is mirrored: the plate is built in the bumper's frame and
flipped face-down only when it is exported.

A cut-through design has two limits a picture does not:
- every web of plate left between two cuts must be printable: MIN_WEB, two lines of the 0.4 nozzle;
- material that ends up surrounded by cut on all sides (an island: a horse's eye) has nothing holding it. It is
  dropped and reported. The inlay mode keeps it, because there the cut only goes INLAY deep.
"""
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from build123d import Face, Wire, extrude
from contourpy import FillType, contour_generator
from shapely import affinity
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from workshop.measure import dims

import measurements as m
import xa
from artwork import outlines

dim = dims(m)
MIN_WEB = 0.9      # narrowest plate material left between cuts: 2 lines of a 0.4 nozzle
MIN_CUT = 0.9      # narrowest opening: below this a slot closes up in print
BORDER = 2.5       # solid frame inside the plate's face edge: keeps the plate stiff and the rails' grip intact
TAIL_KEEP = 14.0   # no art in the bottom 14 mm: the tail flexes over the detent there (TAIL_FREE 12 + 2)
INLAY = 0.6        # inlay depth: the first 3 layers of the face-down print


def polys(g):
    """The polygons of any shapely geometry, empty ones left out."""
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]


def face(b):
    """The plate's outer face, without the camera window."""
    o = outlines(b)
    return Polygon(o['plate']).difference(Polygon(o['window']))


def area(b):
    """Where a design may go: the face less BORDER, the window's keep-off and the tail."""
    o = outlines(b)
    h = b.x1 - b.x0
    return (Polygon(o['plate']).buffer(-BORDER).difference(Polygon(o['window_keep_off']))
            .difference(sbox(-1, h - TAIL_KEEP, 100, h + 1)))


# --- getting a design in -----------------------------------------------------------------------

def raster(src, px=3000):
    """A greyscale image array (0 black .. 1 white) from an SVG, EPS, PNG or JPEG file."""
    src = Path(src)
    with tempfile.TemporaryDirectory() as d:
        png = Path(d) / 'art.png'
        if src.suffix.lower() == '.svg':
            subprocess.run([shutil.which('rsvg-convert'), '-w', str(px), '-b', 'white', str(src), '-o', str(png)],
                           check=True)
        elif src.suffix.lower() in ('.eps', '.ps', '.pdf'):
            head = src.read_bytes()[:20000].decode('latin-1')
            bbox = [float(v) for v in head.split('%%BoundingBox:')[1].split()[:4]]
            dpi = 72 * px / max(bbox[2] - bbox[0], bbox[3] - bbox[1])
            subprocess.run([shutil.which('gs'), '-q', '-dSAFER', '-dBATCH', '-dNOPAUSE', '-dEPSCrop',
                            '-sDEVICE=pnggray', f'-r{dpi:.1f}', f'-sOutputFile={png}', str(src)], check=True)
        else:
            png = src
        from PIL import Image
        img = Image.open(png).convert('L')
        if max(img.size) > px:
            img.thumbnail((px, px))
        return np.asarray(img, dtype=float) / 255.0


def trace(gray, level=0.5):
    """Dark regions of `gray` as shapely polygons in pixels (x right, y down), holes included."""
    a = np.pad(1.0 - gray, 2)                       # a white margin closes shapes that touch the edge
    gen = contour_generator(z=a, fill_type=FillType.OuterOffset)
    out = []
    for pts, offs in zip(*gen.filled(level, 2.0)):
        rings = [pts[offs[i]:offs[i + 1]] - 2 for i in range(len(offs) - 1)]
        if len(rings[0]) >= 4:
            out.append(Polygon(rings[0], [r for r in rings[1:] if len(r) >= 4]).buffer(0))
    return unary_union(out)


def place(g, region, width=None, height=None, at=(0.5, 0.5)):
    """Scale `g` to `width` or `height` mm (default: as large as fits) and centre it at fraction `at` of the
    region's bounding box."""
    x0, y0, x1, y1 = g.bounds
    rx0, ry0, rx1, ry1 = region.bounds
    s = (width / (x1 - x0) if width else height / (y1 - y0) if height
         else min((rx1 - rx0) / (x1 - x0), (ry1 - ry0) / (y1 - y0)))
    g = affinity.scale(g, s, s, origin=(0, 0))
    x0, y0, x1, y1 = g.bounds
    cx, cy = rx0 + at[0] * (rx1 - rx0), ry0 + at[1] * (ry1 - ry0)
    return affinity.translate(g, cx - (x0 + x1) / 2, cy - (y0 + y1) / 2)


# --- making it printable ----------------------------------------------------------------------

def thin(g, w, speck=0.02):
    """The parts of `g` narrower than w (a morphological opening with a w disc), specks of polygon noise left out."""
    rest = g.difference(g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16))
    return unary_union([p for p in polys(rest) if p.area > speck])


def printable(cut, b, through=True, grow_webs=0.0, drop_lines=0.0, min_cut=MIN_CUT, min_web=MIN_WEB):
    """Clip `cut` to the design area and make it printable. Returns (cut, report).

    grow_webs: shrink every cut by this much, which widens every web by twice it (keeps hairline details).
    drop_lines: close white features narrower than this instead (a cleaner silhouette)."""
    a = area(b)
    if drop_lines:
        cut = cut.buffer(drop_lines / 2).buffer(-drop_lines / 2)
    cut = cut.buffer(-grow_webs) if grow_webs else cut
    cut = cut.intersection(a)
    cut = cut.buffer(-min_cut / 2).buffer(min_cut / 2).intersection(a)    # openings too narrow to print
    material = face(b).difference(cut)
    webs = thin(material, min_web)
    cut = cut.difference(webs.buffer(min_web / 2))                         # widen the webs that are too thin
    cut = cut.buffer(-min_cut / 2).buffer(min_cut / 2).intersection(a)
    islands = []
    if through:
        parts = polys(face(b).difference(cut))
        frame = max(parts, key=lambda p: p.area)
        islands = [p for p in parts if p is not frame]
        cut = unary_union([cut] + islands)
    cut = cut.simplify(0.02)
    rest = face(b).difference(cut)
    x0, y0, x1, y1 = face(b).bounds
    sections = [rest.intersection(sbox(x0 - 1, v, x1 + 1, v + 0.01)).area / 0.01
                for v in np.arange(y0 + 1, y1 - 1, 0.25)]
    report = {'cut_mm2': round(cut.area, 1), 'cut_share_of_face': round(cut.area / face(b).area, 3),
              'islands_dropped': len(islands), 'islands_mm2': round(sum(p.area for p in islands), 2),
              'narrowest_section_mm': round(min(sections), 1),
              'webs_widened_mm2': round(webs.area, 2),
              'thin_webs_left_mm2': round(thin(rest, min_web - 0.05).area, 3),
              'thin_cuts_left_mm2': round(thin(cut, min_cut - 0.05).area, 3)}
    return cut, report


def fit_label(make, free, prefer, widths=(60, 20), angles=(0, -7), step=1.0):
    """Place a label as wide as fits inside `free`, closest to the point `prefer` among the widest fits.

    make(width) gives the label at that width; returns (label, width, angle, centre) or None."""
    from shapely.prepared import prep
    room = prep(free)
    x0, y0, x1, y1 = free.bounds

    def spot(w):
        best = None
        for ang in angles:
            t = affinity.rotate(make(w), ang, origin='centroid')
            hull = t.convex_hull.simplify(0.2)
            tx0, ty0, tx1, ty1 = t.bounds
            for cu in np.arange(x0 + (tx1 - tx0) / 2, x1 - (tx1 - tx0) / 2 + 1e-9, step):
                for cv in np.arange(y0 + (ty1 - ty0) / 2, y1 - (ty1 - ty0) / 2 + 1e-9, step):
                    dx, dy = cu - (tx0 + tx1) / 2, cv - (ty0 + ty1) / 2
                    if not room.contains(affinity.translate(hull, dx, dy)):
                        continue
                    d = math.hypot(cu - prefer[0], cv - prefer[1])
                    if best is None or d < best[0]:
                        best = (d, affinity.translate(t, dx, dy), w, ang, (round(cu, 1), round(cv, 1)))
        return best and best[1:]

    lo, hi, found = widths[1], widths[0], None
    while hi - lo > 1:
        mid = (lo + hi) / 2
        s = spot(mid)
        lo, hi, found = (mid, hi, s) if s else (lo, mid, found)
    return found or spot(lo)


# --- into the solid --------------------------------------------------------------------------

def prism(g, b, z0, z1):
    """Extrude design `g` (u, v) between z0 and z1 in the bumper's frame (x = x1 - v, y = y1 - u)."""
    faces = []
    for p in polys(g):
        p = orient(affinity.affine_transform(p, [0, -1, -1, 0, b.x1, b.y1]).buffer(0))   # (x1 - v, y1 - u)
        for q in polys(p):
            ring = lambda r: Wire.make_polygon([(x, y, z0) for x, y in r.coords[:-1]], close=True)
            faces.append(Face(ring(q.exterior), [ring(h) for h in q.interiors]))
    return extrude(faces, amount=z1 - z0)


def plate_with(b, gap, cut, inlay=None):
    """(plate, inlay): the plate with `cut` through it and `inlay` INLAY deep, and the inlay body (or None)."""
    p = xa.plate(b, gap)
    if cut is not None and not cut.is_empty:
        p -= prism(cut, b, b.zb - 1, b.zt + 1)
    if inlay is None or inlay.is_empty:
        return p, None
    body = p & prism(inlay, b, b.zt - INLAY, b.zt + 1)
    return p - body, body


def face_png(cut, b, path, title, inlay=None):
    """The face as it will look from the back: plate grey, cuts dark, an inlay beige, the design area dashed."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(3.6, 7))
    for p in polys(face(b).difference(cut)):
        ax.fill(*p.exterior.xy, color='#b9c6d3')
        for h in p.interiors:
            ax.fill(*h.xy, color='#2b2b2b')
    for p in polys(inlay) if inlay is not None else []:
        ax.fill(*p.exterior.xy, color='#c9a979')
        for h in p.interiors:
            ax.fill(*h.xy, color='#b9c6d3')
    for p in polys(area(b)):
        ax.plot(*p.exterior.xy, color='#0a7', lw=0.5, ls='--')
    ax.set_xlim(-1, b.y1 - b.y0 + 1); ax.set_ylim(b.x1 - b.x0 + 1, -1); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f'wrote {path}')

