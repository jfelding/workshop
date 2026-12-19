"""Backplates with a design cut through them (negatives), in the chosen rail clearance.

    uv run python cad/artplates.py                       # the generated patterns -> exports/art_*.{stl,step,png}
    uv run python cad/artplates.py --private NAME FILE   # your own SVG/EPS/PNG -> private/ (git ignores it)

The generated patterns are ours and go in git. A design from somebody else's file goes in private/ and stays
out of git and out of every upload unless its licence says otherwise (AGENTS.md, "Other people's models").
Every plate is a drop-in plate (bumper_dropin) and prints outer face down like the blank one; the cuts go right through, so it needs no bridging.
"""
import argparse
import json
import math
import shutil
from pathlib import Path

import numpy as np
from shapely import voronoi_polygons
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, MultiPoint, Polygon
from shapely.ops import unary_union

from workshop.cad.checks import fits_bed, overhangs
from workshop.cad.export import export, export_many

import art
import lettering
import xa
from plate import BED, gaps, printed

ROOT = Path(__file__).parents[1]
CLEARANCE = 'plate_c20'      # the plate's gap (the drop-in pocket is seated for it, DROPIN_SEAT)
WEB = 1.2                    # web between pattern holes: 3 lines, stiffer than the 0.9 minimum
INLAY_MIN = 0.6              # narrowest inlay stroke or gap: one wide first-layer line, never cut through
LABEL_GAP = 3.0              # text stays this far from the design
LABEL_MAX = 52.0             # widest text, so it keeps some room from the plate edge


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
    inner = a.buffer(-2.5)
    x0, y0, x1, y1 = a.bounds
    ix0, _, ix1, _ = inner.bounds
    swing = 1.5 + slot / 2                      # widest the slot reaches from its centre line
    n = int((ix1 - ix0 - 2 * swing) // pitch) + 1
    start = (ix0 + ix1) / 2 - (n - 1) * pitch / 2   # centred, so no slot's swing leaves the area
    slots = []
    k = 2 * math.pi / 40
    for u in start + pitch * np.arange(n):
        line = LineString([(u + (0.4 + 1.1 * (v - y0) / (y1 - y0)) * math.sin(k * v), v)
                           for v in np.arange(y0 - 3, y1 + 3, 0.4)])
        slots.append(line.buffer(slot / 2, cap_style='round'))
    cut = unary_union(slots).intersection(inner).buffer(0)
    return unary_union([g for g in art.polys(cut) if g.area > 20 * slot])   # no stubs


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


def build(b, name, design, out, through=True, label=None, label_cut=False, **fix):
    """Clip, fix, cut, check and export one design; returns its report.

    label: a function from the design's finished cut to a placed label (see `name_label`), set as an inlay, or
    cut through like the design when label_cut."""
    if through:
        cut, rep = art.printable(design, b, through=True, **fix)
        inl = None
    else:
        inl, rep = art.printable(design, b, through=False, min_cut=INLAY_MIN, min_web=INLAY_MIN, **fix)
        cut = Polygon()
    if label is not None:
        lab, where = label(cut.union(inl) if inl is not None else cut)
        rep['label'] = where
        # fill gaps between strokes too narrow to print rather than notch the letters to widen them
        lab = lab.buffer(INLAY_MIN / 2, quad_segs=16).buffer(-INLAY_MIN / 2, quad_segs=16)
        if label_cut:
            before = cut
            cut, r = art.printable(cut.union(lab), b, through=True)
            rep['label'].update(islands_dropped=r['islands_dropped'], islands_mm2=r['islands_mm2'],
                                closed_mm2=round(lab.difference(cut).area, 2))
            rep.update({k: r[k] for k in ('cut_mm2', 'cut_share_of_face', 'narrowest_section_mm')})
            assert before.difference(cut).area < 0.5, 'the label changed the design'
        else:
            closed = lab
            lab, r = art.printable(closed, b, through=False, min_cut=INLAY_MIN, min_web=INLAY_MIN)
            rep['label'].update(inlay_mm2=r['cut_mm2'], thin_left_mm2=r['thin_cuts_left_mm2'],
                                letters_lost_mm2=round(closed.difference(lab).area, 2))
            inl = lab if inl is None else inl.union(lab)
    blank = xa.plate(b, gaps()[CLEARANCE])
    p, body = art.plate_with(b, gaps()[CLEARANCE], cut, inl)
    part = printed(p, b)
    assert len(part.solids()) == 1 and part.is_valid, f'{name}: not one valid solid'
    assert fits_bed(part, BED)
    rep.update(plate=CLEARANCE, volume_mm3=round(part.volume, 0), mass_g_petg=round(part.volume * 1.27e-3, 1),
               removed_share=round(1 - part.volume / blank.volume, 3),
               overhang_mm2=round(overhangs(part)['steeper_than_45_mm2'], 0))
    out.mkdir(parents=True, exist_ok=True)
    art.face_png(cut, b, out / f'{name}_face.png', f'{name}: face from the back', inlay=inl)
    export(name, part, out)
    if body is not None:   # load both STLs as one object in Studio, the inlay as a part in a second filament
        body = printed(body, b)
        rep['inlay_parts'] = len(body.solids())
        if len(body.solids()) == 1:
            export(f'{name}_inlay', body, out)
        else:
            export_many(f'{name}_inlay', body.solids(), out)
    print(name, rep)
    return rep


def name_label(b, text, font, bold, gap=LABEL_GAP, width=None, at=None, angle=None):
    """A function from a design's cut to `text` placed in the room the design leaves: as wide as fits, at least
    `gap` from the design, centred under it if it can be; or exactly at `at` (u, v) with `width` and `angle`."""
    make = lambda w: lettering.text(text, font, width=w, bold=bold)

    def place(cut):
        if at is not None:
            t = rotate(make(width), angle or 0, origin='centroid')
            x0, y0, x1, y1 = t.bounds
            t = translate(t, at[0] - (x0 + x1) / 2, at[1] - (y0 + y1) / 2)
            return t, {'text_width_mm': width, 'angle': angle or 0, 'centre': list(at), 'placed': 'by hand'}
        free = art.area(b).difference(cut.buffer(gap))
        x0, y0, x1, y1 = cut.bounds if not cut.is_empty else art.area(b).bounds
        _, _, _, ay1 = art.area(b).bounds
        prefer = ((x0 + x1) / 2, (y1 + ay1) / 2)
        widths = (width, width - 1) if width else (LABEL_MAX, 20)
        found = art.fit_label(make, free, prefer, widths=widths, angles=(0, -7) if angle is None else (angle,))
        if found is None:
            raise SystemExit(f'no room for "{text}" at least {gap} mm from the design')
        t, w, ang, centre = found
        x0, y0, x1, y1 = t.bounds
        return t, {'text_width_mm': round(w, 1), 'text_height_mm': round(y1 - y0, 1), 'angle': ang,
                   'centre': list(centre), 'placed': 'largest fit'}
    return place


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
    ap.add_argument('--name', help='text to add, e.g. a name, set in --font')
    ap.add_argument('--font', help='a .ttf or .otf file for --name')
    ap.add_argument('--name-cut', action='store_true', help='cut the text through instead of inlaying it')
    ap.add_argument('--name-width', type=float, help='text width in mm (default: as wide as fits)')
    ap.add_argument('--name-at', type=float, nargs=2, metavar=('U', 'V'), help='text centre in mm (needs width)')
    ap.add_argument('--name-angle', type=float, help='text angle in degrees, negative rises to the right')
    ap.add_argument('--bold', type=float, help='grow the text strokes by this per side, mm (default 0.15 inlay, '
                                               '0.3 cut)')
    o = ap.parse_args()
    b = xa.Bumper(dropin=True)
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
        label = None
        if o.name:
            font = out / 'sources' / Path(o.font).name
            if Path(o.font).resolve() != font.resolve():
                shutil.copy2(o.font, font)
            bold = o.bold if o.bold is not None else (0.3 if o.name_cut else 0.15)
            label = name_label(b, o.name, font, bold, width=o.name_width, at=o.name_at, angle=o.name_angle)
        rep = build(b, f'art_{name}', design, out, through=not o.inlay, label=label, label_cut=o.name_cut,
                    drop_lines=o.drop_lines, grow_webs=o.grow_webs)
        (out / f'art_{name}.json').write_text(json.dumps(rep, indent=1) + '\n')
        return
    out = ROOT / 'exports'
    reps = {f'art_{n}': build(b, f'art_{n}', f(b), out) for n, f in PATTERNS.items()}
    (out / 'checks_art.json').write_text(json.dumps(reps, indent=1) + '\n')


if __name__ == '__main__':
    main()
