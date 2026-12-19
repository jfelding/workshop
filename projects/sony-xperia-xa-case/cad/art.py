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
BORDER = 2.5       # solid frame round a through-cut design: keeps the plate stiff where it meets the bumper
TAIL_KEEP = 14.0   # no art in a sliding plate's bottom 14 mm: the tail flexes over the detent (TAIL_FREE 12 + 2)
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


def area(b, inlay=False):
    """Where a design may go: the face less BORDER and the window's keep-off, or for an inlay, which leaves the
    plate whole, the entire face; a sliding plate's tail stays clear too."""
    o = outlines(b)
    a = face(b) if inlay else Polygon(o['plate']).buffer(-BORDER).difference(Polygon(o['window_keep_off']))
    h = b.x1 - b.x0
    return a if b.dropin else a.difference(sbox(-1, h - TAIL_KEEP, 100, h + 1))


# --- getting a design in -----------------------------------------------------------------------

def image(src, px=3000):
    """An RGB image array (0..1) from an SVG, EPS, PNG or JPEG file, transparent areas on white."""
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
        img = Image.open(png)
        rgba = img.convert('RGBA')
        img = Image.new('RGBA', rgba.size, 'white')
        img.alpha_composite(rgba)
        img = img.convert('RGB')
        if max(img.size) > px:
            img.thumbnail((px, px))
        return np.asarray(img, dtype=float) / 255.0


def raster(src, px=3000):
    """A greyscale image array (0 black .. 1 white)."""
    return image(src, px) @ np.array([0.299, 0.587, 0.114])


def nearest(src, colours, px=3000):
    """For each colour ('#dbb383'), an array that is 0 where the pixel is nearer that colour than the others, else 1:
    trace() then gives that colour's regions, and neighbouring colours share their borders exactly."""
    rgb = np.array([[int(c.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)] for c in colours])
    d = ((image(src, px)[:, :, None, :] - rgb) ** 2).sum(3)
    near = d.argmin(2)
    return [(near != i).astype(float) for i in range(len(colours))]


def rim_islands(white, dark, r):
    """`dark` (0 = dark) with a ring `r` px wide round every island of `white` (0 = white) that the image's edge does
    not touch, laid over the background: an enclosed white detail stays walled off from it once printed."""
    from scipy import ndimage
    w = white == 0
    lab, n = ndimage.label(w)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    islands = np.isin(lab, [i for i in range(1, n + 1) if i not in edge])
    yy, xx = np.mgrid[-int(r) - 1:int(r) + 2, -int(r) - 1:int(r) + 2]
    ring = ndimage.binary_dilation(islands, structure=xx ** 2 + yy ** 2 <= r * r) & w & ~islands
    out = dark.copy()
    out[ring] = 0
    return out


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


def placing(g, region, width=None, height=None, at=(0.5, 0.5)):
    """The move that scales `g` to `width` or `height` mm (default: as large as fits) and centres it at fraction
    `at` of the region's bounding box, as a function to apply to `g` and anything drawn with it."""
    x0, y0, x1, y1 = g.bounds
    rx0, ry0, rx1, ry1 = region.bounds
    s = (width / (x1 - x0) if width else height / (y1 - y0) if height
         else min((rx1 - rx0) / (x1 - x0), (ry1 - ry0) / (y1 - y0)))
    cx, cy = rx0 + at[0] * (rx1 - rx0), ry0 + at[1] * (ry1 - ry0)
    dx, dy = cx - s * (x0 + x1) / 2, cy - s * (y0 + y1) / 2
    return lambda h: affinity.affine_transform(h, [s, 0, 0, s, dx, dy])


def place(g, region, width=None, height=None, at=(0.5, 0.5)):
    """`g` moved by `placing`."""
    return placing(g, region, width, height, at)(g)


# --- making it printable ----------------------------------------------------------------------

def thin(g, w, speck=0.02):
    """The parts of `g` narrower than w (a morphological opening with a w disc), specks of polygon noise left out."""
    rest = g.difference(g.buffer(-w / 2, quad_segs=16).buffer(w / 2, quad_segs=16))
    return unary_union([p for p in polys(rest) if p.area > speck])


def fill_specks(g, a):
    """`g` with its holes smaller than `a` mm² filled: specks of background a pixel or two across."""
    return unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area >= a]) for p in polys(g)])


def printable(cut, b, through=True, grow_webs=0.0, drop_lines=0.0, min_cut=MIN_CUT, min_web=MIN_WEB):
    """Clip `cut` to the design area and make it printable. Returns (cut, report).

    grow_webs: shrink every cut by this much, which widens every web by twice it (keeps hairline details).
    drop_lines: close white features narrower than this instead (a cleaner silhouette)."""
    a = area(b, inlay=not through)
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


def face_png(cut, b, path, title, inlay=None, accent=None):
    """The face as it will look from the back: plate grey, cuts dark, an inlay beige, an accent inlay brown, the
    design area dashed."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath

    def fill(g, c):    # holes stay open, so what lies under them shows
        for p in polys(g):
            rings = [p.exterior, *p.interiors]
            ax.add_patch(PathPatch(MPath.make_compound_path(*[MPath(np.asarray(r.coords)) for r in rings]),
                                   color=c, lw=0))

    fig, ax = plt.subplots(figsize=(3.6, 7))
    fill(unary_union([Polygon(p.exterior) for p in polys(face(b))]), '#2b2b2b')   # cuts and the camera window
    fill(face(b).difference(cut), '#b9c6d3')
    for g, c in ((inlay, '#c9a979'), (accent, '#7a4e22')):
        if g is not None:
            fill(g, c)
    for p in polys(area(b, inlay=inlay is not None)):
        ax.plot(*p.exterior.xy, color='#0a7', lw=0.5, ls='--')
    ax.set_xlim(-1, b.y1 - b.y0 + 1); ax.set_ylim(b.x1 - b.x0 + 1, -1); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title, fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f'wrote {path}')

