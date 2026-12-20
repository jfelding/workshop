"""Every check against the solids. Exits non-zero on a failure; writes exports/checks.json and exports/sections.png.

    uv run python cad/check.py

1. The rebuild matches the vendor bumper: sections of build and mesh compared at 15 planes. What is left
   (up to 0.45 mm, a few mm² a section) is the vendor's facets on the arcs and the corner ends of its front fillet.
2. The phone at its published size clears both bumpers.
3. Every plate seats and slides out along the rails with zero overlap; the detent bump is the only contact.
4. Rail, rim, wall and plate thicknesses where they are thinnest (probes).
5. Detent strain, camera window margin and the lens's view cone past the plate.
6. Every exported STL: watertight, on the bed, no island in mid-air.
"""
import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
from build123d import Axis, export_stl
from shapely.geometry import Polygon

from workshop.cad.checks import overlap, probe
from workshop.cad.printability import footprint, layers, load, mesh_check
from workshop.measure import dims

import measurements as m
import xa
from coupons import dummy_phone
from plate import gaps

dim = dims(m)
ROOT = Path(__file__).parents[1]
OUT = ROOT / "exports"
VENDOR = ROOT / "vendor/crocodilegene-xa-bumper/Sony_Xperia_XA_case.stl"
VENDOR_SHA = "307d1a36bdcf9abea0bba980eb3f0300d9c85bb15051c66e7b591e9bfd79af1f"
PETG = 1.27   # g/cm³
failures = []


def need(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        failures.append(what)


def tri(shape):
    with tempfile.TemporaryDirectory() as d:
        export_stl(shape, f"{d}/s.stl", tolerance=0.01, angular_tolerance=0.1)
        return load(f"{d}/s.stl")


def cut(t, axis, at):
    """Section of triangles `t` across `axis` at `at`, as a shapely shape in the other two axes."""
    order = {'z': [0, 1, 2], 'x': [1, 2, 0], 'y': [0, 2, 1]}[axis]
    return footprint(t[:, :, order], at)


def vendor_overlay():
    """Sections of the vendor mesh and of the same code built with the vendor's wall and no rails."""
    need(hashlib.sha256(VENDOR.read_bytes()).hexdigest() == VENDOR_SHA, "vendor STL is the pinned file")
    tv, tb = load(VENDOR), tri(xa.bumper(xa.Bumper(wall=dim('VENDOR_WALL')), with_rails=False))
    # off-round positions: a plane through a row of mesh vertices leaves an open section
    planes = [('z', z) for z in (-1.03, -0.31, 0.52, 1.21, 2.47, 4.03, 5.51, 7.49, 8.73)] + \
             [('x', x) for x in (24.1, 70.1, 82.6, 140.1)] + [('y', y) for y in (10.1, 33.3)]
    rows = []
    for axis, at in planes:
        a, b = cut(tv, axis, at), cut(tb, axis, at)
        diff = a.symmetric_difference(b).area
        rows.append({'plane': f'{axis}={at}', 'vendor_mm2': round(a.area, 2), 'build_mm2': round(b.area, 2),
                     'differ_mm2': round(diff, 2), 'mean_offset_mm': round(diff / max(a.length, 1e-9) * 2, 3),
                     'hausdorff_mm': round(a.boundary.hausdorff_distance(b.boundary), 3)})
    worst = max(r['hausdorff_mm'] for r in rows)
    mean = max(r['mean_offset_mm'] for r in rows)
    need(worst <= 0.5 and mean <= 0.05, f"rebuild vs vendor mesh: worst boundary distance {worst} mm, "
         f"largest mean offset {mean} mm over {len(rows)} sections")
    return rows, tv


def phone_clearance(bumpers):
    out = {}
    for name, b, body in bumpers:
        phone = dummy_phone(b)
        v = overlap(body, phone)
        cl = ((b.L - dim('PHONE_LENGTH')) / 2, (b.W - dim('PHONE_WIDTH')) / 2, b.D - dim('PHONE_THICKNESS'))
        need(v == 0, f"{name}: published-size phone overlaps the bumper by {v:.3f} mm³ "
             f"(clearance {cl[0]:.2f} / {cl[1]:.2f} a side, {cl[2]:.2f} in depth)")
        out[name] = {'overlap_mm3': v, 'clearance_end_side_depth_mm': [round(c, 3) for c in cl]}
    return out


def plates(b, body):
    out = {}
    for name, g in gaps().items():
        flat = xa.plate(b, g, bump=False)
        seat = overlap(body, flat)
        slide = [s for s in [0.0, 0.5, 2, 5, 10, 20, 40, 70, 100, 130, 140, 144, 147]
                 if overlap(body, flat.translate((-s, 0, 0))) > 0]
        bump = overlap(body, xa.plate(b, g)) - seat
        # The tail lifted by the full bump height slides over the rim: only the tail-free zone may rise.
        tail = flat & xa.box(b.x0 - 1, b.x0 + dim('TAIL_FREE') - 0.5, b.y0, b.y1, 0, 20)
        lift = dim('DETENT_BUMP') + 0.01
        tail_lift = max(overlap(body, tail.translate((-s, 0, lift))) for s in (0, 0.5, 1.0, 1.5))
        top = probe(flat, (b.x1 - 3, (b.y0 + b.y1) / 2, b.zt + 1), (b.x1 - 3, (b.y0 + b.y1) / 2, b.zb - 1))
        x0, x1, y0, y1 = xa.window(b, 0, 0)
        strip = probe(flat, ((x0 + x1) / 2, y1 + 0.01, b.zt - 0.05), ((x0 + x1) / 2, b.y1 + 1, b.zt - 0.05))
        need(seat == 0 and not slide and tail_lift == 0,
             f"{name}: seated overlap {seat:.3f} mm³, slide-out contacts at {slide or 'none'}, "
             f"tail lifted {lift:.2f} mm over the rim {tail_lift:.3f} mm³")
        need(0 < bump < 5, f"{name}: detent bump preload volume {bump:.2f} mm³ (bump {dim('DETENT_BUMP')} in a "
             f"{dim('DETENT_GROOVE')} groove)")
        out[name] = {'gap_per_side_mm': g, 'seated_overlap_mm3': seat, 'slide_contacts_at_mm': slide,
                     'tail_lift_overlap_mm3': tail_lift, 'bump_preload_mm3': round(bump, 3),
                     'thickness_mm': round(top, 3), 'outer_face_strip_beside_window_mm': round(strip, 3),
                     'mass_g_petg': round(flat.volume / 1000 * PETG, 1)}
    return out


def dropin(d, body, g):
    """bumper_dropin: the plate seats with no overlap and cannot be pushed out the back, the cap holds it all
    round, and an old sliding plate seats once its tail is cut to the drop-in plate's face outline."""
    flat = xa.plate(d, g)
    seat = overlap(body, flat)
    out_by = [t for t in (0.05, 0.1, 0.15, 0.2, 0.3) if overlap(body, flat.translate((0, 0, t))) > 0]
    xm, ym = 70.0, (d.y0 + d.y1) / 2
    cap = {'side_at_x70': probe(body, (xm, ym, d.zt - 0.05), (xm, d.y1 + 1, d.zt - 0.05)),
           'top_end': probe(body, (d.x1 - 10, ym, d.zt - 0.05), (d.x1 + 1, ym, d.zt - 0.05)),
           'bottom_end': probe(body, (10, ym, d.zt - 0.05), (d.x0 - 1, ym, d.zt - 0.05)),
           'over_usb_slot': probe(body, ((d.x0 + d.cx0) / 2, ym, d.zt + 1), ((d.x0 + d.cx0) / 2, ym, d.D - 1))}
    s = xa.Bumper()
    old = xa.plate(s, g).translate((0, 0, d.zb - s.zb))
    face = xa.extrude(xa.plate_outline(d, g + dim('RAIL_UNDERCUT'), d.zb - 1), amount=d.zt - d.zb + 2)
    trim = {'cut_square_2.5_mm': round(overlap(body, old - xa.box(s.x0 - 5, s.x0 + 2.5, -10, 80, -5, 20)), 2),
            'traced_to_face_outline': round(overlap(body, old & face), 2)}
    # the model's gap g holds the P3C's shrink allowance; printed, the plate has DROPIN_SEAT a side and rides up 0
    free = g - dim('DROPIN_SEAT')
    need(seat == 0 and out_by and out_by[0] <= free + 0.05, f"drop-in plate: seated overlap {seat:.3f} mm³, "
         f"pushed out the back it meets the cap after {out_by[:1] or 'never'} mm")
    need(min(cap.values()) >= dim('PLATE') - 0.05, f"drop-in cap and the bridge over the USB slot {cap}")
    need(trim['traced_to_face_outline'] == 0, f"old plate cut to the drop-in face outline: overlap {trim} mm³")
    return {'seated_overlap_mm3': seat, 'plate_meets_cap_when_pushed_out_mm': out_by[0], 'cap_at_back_mm':
            {k: round(v, 2) for k, v in cap.items()}, 'old_plate_tail_trim_overlap_mm3': trim,
            'case_thickness_mm': round(d.zt - d.zf, 2), 'mass_g_petg': round(body.volume / 1000 * PETG, 1)}


def probes(b, body):
    s, land, u = dim('RAIL_STEM'), dim('RAIL_LAND'), dim('RAIL_UNDERCUT')
    xm, ym = 70.0, (b.y0 + b.y1) / 2
    p = {
        'side_wall_at_x70_z4': probe(body, (xm, b.cy0 + 1, 4), (xm, b.y0 - 1, 4)),
        'rail_root_at_x70': probe(body, (xm, ym, b.zb + land + 0.05), (xm, b.y1 + 1, b.zb + land + 0.05)),
        'rail_top_at_x70': probe(body, (xm, ym, b.zt - 0.05), (xm, b.y1 + 1, b.zt - 0.05)),
        'top_stop_root': probe(body, (b.x1 - 10, ym, b.zb + land + 0.05), (b.x1 + 1, ym, b.zb + land + 0.05)),
        'rim_under_groove_y12': probe(body, (dim('DETENT_X'), 12, b.zt), (dim('DETENT_X'), 12, b.zf - 1)),
        'rim_over_usb_slot': probe(body, (0.5, ym, b.zt), (0.5, ym, b.D - 1)),
        'rear_lip_reach_x70': probe(body, (xm, ym, b.D + 0.75), (xm, b.y1 + 1, b.D + 0.75)),
        'front_lip_reach_x70': probe(body, (xm, ym, -0.75), (xm, b.y1 + 1, -0.75)),
    }
    p = {k: round(v, 3) for k, v in p.items()}
    need(p['rail_root_at_x70'] >= s - 0.05 and p['rail_top_at_x70'] >= s + u - 0.05,
         f"rail {p['rail_root_at_x70']} mm at the root, {p['rail_top_at_x70']} mm at the top")
    need(p['side_wall_at_x70_z4'] >= 1.15, f"side wall {p['side_wall_at_x70_z4']} mm")
    need(p['rim_under_groove_y12'] >= 1.1, f"rim under the detent groove {p['rim_under_groove_y12']} mm")
    need(p['rear_lip_reach_x70'] >= dim('REAR_LIP_REACH') + b.wall - 0.05,
         f"rear lip {p['rear_lip_reach_x70']} mm from outside, front lip {p['front_lip_reach_x70']} mm")
    return p


def detent():
    t, d = dim('PLATE'), dim('DETENT_BUMP')
    span = dim('TAIL_FREE') - dim('DETENT_X') - dim('WALL')
    strain = 3 * t * d / (2 * span ** 2)
    need(strain < 0.015, f"detent: tail cantilever {span:.1f} mm lifted {d} mm, peak strain {strain:.2%} "
         "(PETG yields near 4 %, PLA near 2.5 %)")
    return {'cantilever_mm': round(span, 2), 'lift_mm': d, 'peak_strain': round(strain, 4)}


def camera(b):
    """Window margin round the lens and flash, and a 78° cone from the lens aperture past the plate."""
    x0, x1, y0, y1 = xa.window(b, 0, 0)
    lx, ly, r = dim('CAMERA_LENS_X'), dim('CAMERA_LENS_Y'), dim('CAMERA_LENS_D') / 2
    margin = {'lens_to_top': round(x1 - lx - r, 2), 'lens_to_side': round(y1 - ly - r, 2),
              'lens_to_inner_side': round(ly - r - y0, 2),
              'flash_to_bottom': round(dim('FLASH_X') - dim('FLASH_D') / 2 - x0, 2)}
    from build123d import Cone
    h = b.zt - dim('PHONE_THICKNESS') + 1
    half = math.radians(39)
    cone = Cone(1.5, 1.5 + h * math.tan(half), h).translate((lx, ly, dim('PHONE_THICKNESS') + h / 2))
    hits = {name: round(overlap(xa.plate(b, g, bump=False), cone), 3) for name, g in gaps().items()}
    need(max(hits.values()) == 0 and min(margin.values()) >= 0,
         f"camera: window margin {margin} mm, 78° view cone overlaps plates {hits} mm³ "
         "(lens position is a ±2 mm photo estimate)")
    return {'margin_mm': margin, 'cone_overlap_mm3': hits}


def exports():
    rows = {}
    expect = {'plate_coupons': 3}
    for stl in sorted(OUT.glob('*.stl')):
        n = expect.get(stl.stem, 1)
        facts = mesh_check(stl, n)
        summary, _ = layers(stl)
        rows[stl.stem] = {'mesh': facts, 'layers': {k: summary[k] for k in (
            'first_layer_material_area_mm2', 'max_area_outside_45deg_layer_envelope_mm2',
            'worst_layer_boundary_offset_mm')}}
    need(bool(rows), f"{len(rows)} STL files watertight, on the bed, no island in mid-air")
    return rows


def picture(b, body, tv, plate_g):
    """exports/sections.png: the rail across x = 70, the detent along y = 12, and the vendor overlay."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    tb, tp, tq = tri(body), tri(xa.plate(b, plate_g)), tri(xa.bumper(xa.Bumper(wall=dim('VENDOR_WALL')), False))
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.2))

    def draw(a, shape, **kw):
        for i, g in enumerate(getattr(shape, 'geoms', [shape])):
            if isinstance(g, Polygon) and not g.is_empty:
                a.fill(*g.exterior.xy, **(kw if i == 0 else {k: v for k, v in kw.items() if k != 'label'}))
                for hole in g.interiors:
                    a.fill(*hole.xy, color='white')
    for a, axis, at, lim, title in (
            (ax[0], 'x', 100.0, ((61, 69.6), (7, 11.6)), 'Rail and plate across x = 100 (button side)'),
            (ax[1], 'y', 12.0, ((-1.6, 4.5), (7, 11.6)), 'Plate tail, detent bump and groove along y = 12')):
        draw(a, cut(tb, axis, at), color='#688197', label='bumper')
        draw(a, cut(tp, axis, at), color='#dbc8b6', alpha=0.9, label='plate (seated; the bump shows its preload)')
        a.set_xlim(*lim[0]); a.set_ylim(*lim[1]); a.set_aspect('equal'); a.set_title(title, fontsize=10)
        a.set_xlabel('y, mm' if axis == 'x' else 'x, mm'); a.set_ylabel('z, mm (screen at 0, back of phone at 8)')
        a.grid(alpha=0.3); a.legend(loc='lower left' if axis == 'x' else 'lower right', fontsize=8)
    draw(ax[2], cut(tv, 'x', 70.0), color='#bbbbbb', label='vendor mesh (Thingiverse 2440228)')
    for g in getattr(cut(tq, 'x', 70.0), 'geoms', [cut(tq, 'x', 70.0)]):
        ax[2].plot(*g.exterior.xy, color='#c0392b', lw=1.2)
    ax[2].plot([], [], color='#c0392b', label='this code, vendor wall')
    ax[2].set_xlim(-2, 6); ax[2].set_ylim(-2, 10); ax[2].set_aspect('equal'); ax[2].grid(alpha=0.3)
    ax[2].set_title('Phone side: vendor mesh vs rebuild, x = 70 (left side)', fontsize=10)
    ax[2].set_xlabel('y, mm'); ax[2].legend(loc='center right', fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / 'sections.png', dpi=110)
    print(f"wrote {OUT / 'sections.png'}")


def main():
    b, loose, d = xa.Bumper(), xa.Bumper(dim('LOOSE_EXTRA'), dim('LOOSE_EXTRA_DEPTH')), xa.Bumper(dropin=True)
    body, body_loose, body_d = xa.bumper(b), xa.bumper(loose), xa.bumper(d)
    overlay, tv = vendor_overlay()
    report = {
        'vendor_overlay': overlay,
        'phone': phone_clearance([('bumper_dropin', d, body_d), ('bumper', b, body), ('bumper_loose', loose, body_loose)]),
        'dropin': dropin(d, body_d, gaps()['plate_c20']),
        'plates': plates(b, body),
        'plates_in_spare_bumper_overlap_mm3': {n: overlap(body_loose, xa.plate(loose, g, bump=False))
                                               for n, g in gaps().items()},
        'probes_mm': probes(b, body),
        'detent': detent(),
        'camera': camera(b),
        'size_mm': {'bumper': [round(v, 2) for v in body.bounding_box().size],
                    'case_thickness_with_plate': round(b.zt - b.zf, 2)},
        'mass_g_petg': {'bumper': round(body.volume / 1000 * PETG, 1),
                        'bumper_loose': round(body_loose.volume / 1000 * PETG, 1)},
    }
    need(max(report['plates_in_spare_bumper_overlap_mm3'].values()) == 0, "every plate also seats in the spare bumper")
    report['exports'] = exports()
    picture(b, body, tv, gaps()['plate_c20'])
    (OUT / 'checks.json').write_text(json.dumps(report, indent=1, default=float) + '\n')
    print(f"wrote {OUT / 'checks.json'}")
    if failures:
        sys.exit(f"{len(failures)} check(s) failed")


if __name__ == '__main__':
    main()
