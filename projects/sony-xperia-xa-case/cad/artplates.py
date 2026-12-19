"""Backplates with a design cut through them (negatives), in the chosen rail clearance.

    uv run python cad/artplates.py                       # the generated patterns -> exports/art_*.{stl,step,png}
    uv run python cad/artplates.py --private NAME FILE   # your own SVG/EPS/PNG -> private/ (git ignores it)

The generated patterns are ours and go in git. A design from somebody else's file goes in private/ and stays
out of git and out of every upload unless its licence says otherwise (AGENTS.md, "Other people's models").
Every plate prints outer face down like the blank one; the cuts go right through, so it needs no bridging.
"""
import argparse
import json
import math
import shutil
from pathlib import Path

import numpy as np
from shapely import voronoi_polygons
from shapely.affinity import scale
from shapely.geometry import LineString, MultiPoint, Polygon
from shapely.ops import unary_union

from workshop.cad.checks import fits_bed, overhangs
from workshop.cad.export import export

import art
import xa
from plate import BED, gaps, printed

ROOT = Path(__file__).parents[1]
CLEARANCE = 'plate_c20'      # the first-guess rail clearance; change once the coupons have picked one
WEB = 1.2                    # web between pattern holes: 3 lines, stiffer than the 0.9 minimum


def voronoi(b, seed=7, n=150):
    """Voronoi cells, small and dense near the camera, opening up toward the bottom."""
    a = art.area(b)
    x0, y0, x1, y1 = a.bounds
    rng = np.random.default_rng(seed)
    pts = []
    while len(pts) < n:
        u, v = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if rng.uniform() < 0.25 + 0.75 * (1 - (v - y0) / (y1 - y0)) ** 1.5:
            pts.append((u, v))
    cells = voronoi_polygons(MultiPoint(pts), extend_to=a.envelope.buffer(10))
    return unary_union([c.buffer(-WEB / 2, join_style='round') for c in cells.geoms])


def hexfade(b, pitch=5.0):
    """A hexagon grid whose holes grow from nothing at the top to almost touching at the bottom."""
    a = art.area(b)
    x0, y0, x1, y1 = a.bounds
    holes = []
    dv = pitch * math.sqrt(3) / 2
    for j, v in enumerate(np.arange(y0, y1 + dv, dv)):
        t = (v - y0) / (y1 - y0)
        r = (pitch - WEB) / math.sqrt(3) * min(1, max(0, 1.15 * t - 0.1))   # circumradius; flat-to-flat = r√3
        for u in np.arange(x0 + (pitch / 2 if j % 2 else 0), x1 + pitch, pitch):
            if r * math.sqrt(3) >= art.MIN_CUT:
                holes.append(Polygon([(u + r * math.cos(math.radians(30 + 60 * k)),
                                       v + r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]))
    return unary_union(holes)


def waves(b, pitch=4.4, slot=1.6):
    """Wavy slots running the plate's length, the swell growing toward the bottom. Lengthwise, so they leave the
    plate stiff in the bend a pocket gives it; open-ended, so nothing comes loose."""
    a = art.area(b)
    x0, y0, x1, y1 = a.bounds
    slots = []
    k = 2 * math.pi / 40
    for u in np.arange(x0 + slot / 2 + 0.5, x1, pitch):
        line = LineString([(u + (0.4 + 1.1 * (v - y0) / (y1 - y0)) * math.sin(k * v), v)
                           for v in np.arange(y0 - 3, y1 + 3, 0.4)])
        slots.append(line.buffer(slot / 2, cap_style='round'))
    return unary_union(slots).intersection(a.buffer(-2.5)).buffer(0)


def chevrons(b, pitch=5.0, slot=1.4):
    """Nested arrows pointing to the camera: V-shaped slots, open at both ends."""
    a = art.area(b)
    x0, y0, x1, y1 = a.bounds
    cu = (x0 + x1) / 2
    slots = []
    for v in np.arange(y0 + 8, y1 + 30, pitch):
        line = LineString([(x0 + 2.5, v + 12), (cu, v), (x1 - 2.5, v + 12)])
        slots.append(line.buffer(slot / 2, cap_style='round', join_style='round'))
    return unary_union(slots)


PATTERNS = {'voronoi': voronoi, 'hexfade': hexfade, 'waves': waves, 'chevrons': chevrons}


def build(b, name, design, out, through=True, **fix):
    """Clip, fix, cut, check and export one design; returns its report."""
    cut, rep = art.printable(design, b, through=through, **fix)
    blank = xa.plate(b, gaps()[CLEARANCE])
    p, inlay = art.plate_with(b, gaps()[CLEARANCE], cut, through)
    part = printed(p, b)
    assert len(part.solids()) == 1 and part.is_valid, f'{name}: not one valid solid'
    assert fits_bed(part, BED)
    rep.update(plate=CLEARANCE, volume_mm3=round(part.volume, 0), mass_g_petg=round(part.volume * 1.27e-3, 1),
               removed_share=round(1 - part.volume / blank.volume, 3),
               overhang_mm2=round(overhangs(part)['steeper_than_45_mm2'], 0))
    out.mkdir(parents=True, exist_ok=True)
    art.face_png(cut, b, out / f'{name}_face.png', f'{name}: face from the back')
    export(name, part, out)
    if inlay is not None:   # load both STLs as one object in Studio, the inlay as a part in a second filament
        inl = printed(inlay, b)
        rep['inlay_parts'] = len(inl.solids())
        if len(inl.solids()) == 1:
            export(f'{name}_inlay', inl, out)
        else:
            from workshop.cad.export import export_many
            export_many(f'{name}_inlay', inl.solids(), out)
    print(name, rep)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--private', nargs=2, metavar=('NAME', 'FILE'), help='a design from a file, into private/')
    ap.add_argument('--height', type=float, help='design height in mm (default: as large as fits)')
    ap.add_argument('--width', type=float, help='design width in mm')
    ap.add_argument('--at', type=float, nargs=2, default=(0.5, 0.5), help='centre as fractions of the design area')
    ap.add_argument('--flip', action='store_true', help='mirror the design left to right')
    ap.add_argument('--drop-lines', type=float, default=0.0, help='close white lines narrower than this (mm)')
    ap.add_argument('--grow-webs', type=float, default=0.0, help='shrink every cut by this (mm)')
    ap.add_argument('--inlay', action='store_true', help=f'cut only {art.INLAY} mm deep, for a second colour')
    o = ap.parse_args()
    b = xa.Bumper()
    if o.private:
        name, src = o.private
        out = ROOT / 'private'
        keep = out / 'sources' / Path(src).name
        keep.parent.mkdir(parents=True, exist_ok=True)
        if Path(src).resolve() != keep.resolve():
            shutil.copy2(src, keep)
        design = art.trace(art.raster(keep))
        if o.flip:
            design = scale(design, -1, 1, origin='center')
        design = art.place(design, art.area(b), o.width, o.height, tuple(o.at))
        rep = build(b, f'art_{name}', design, out, through=not o.inlay, drop_lines=o.drop_lines,
                    grow_webs=o.grow_webs)
        (out / f'art_{name}.json').write_text(json.dumps(rep, indent=1) + '\n')
        return
    out = ROOT / 'exports'
    reps = {f'art_{n}': build(b, f'art_{n}', f(b), out) for n, f in PATTERNS.items()}
    (out / 'checks_art.json').write_text(json.dumps(reps, indent=1) + '\n')


if __name__ == '__main__':
    main()
