"""The cover screw, printed head-down: head on the bed, tip up.

    uv run python cad/screw.py      # exports/screw.{stl,step,png}, exports/checks.json (screw)

A plain round shank replaces the original's fluted one. The flutes only keep a moulding's walls even;
on a print they would take away torsional strength where a printed screw is weakest.
"""
import json
import sys
from pathlib import Path

import math

from build123d import Cone, Cylinder, Pos, RegularPolygon, extrude

from workshop.cad.checks import fits_bed, overhangs, probe
from workshop.cad.export import export
from workshop.fits import process, slot_for
from workshop.cad.preview import preview
from workshop.cad.printability import footprint, layers, load, mesh_check
from workshop.measure import dims

sys.path.insert(0, str(Path(__file__).parent))
import measurements as m                                      # noqa: E402
from threaded_end import flank_angle, revolved, section_area, threaded_end              # noqa: E402

dim = dims(m)
OUT = Path(__file__).parents[1] / 'exports'
BED = (256, 256, 260)   # Bambu Lab P3C, equipment/bambulab-p3c
# Target printer; only the hex socket takes its allowance from workshop.fits. The thread and shank use what
# the first printed screw itself lost (measurements.py, "print 1"), which is a third to a half of the table's 0.3.
PROCESS = process('bambulab-p3c', 'petg', 0.4)

R_HEAD = dim('HEAD_D') / 2
Z_HEAD = dim('HEAD_L')
Z_COLLAR = Z_HEAD + dim('COLLAR_L')
R_SHANK = (dim('SHANK_D') + dim('SHANK_PRINT_LOSS')) / 2
MAJOR = round(dim('THREAD_MAJOR') - dim('THREAD_CLEARANCE') + dim('THREAD_CREST_PRINT_LOSS'), 3)
MINOR = round(dim('THREAD_MINOR') - dim('THREAD_CLEARANCE'), 3)
EDGE = 0.6              # head chamfer on the bed: rounds the head as on the original, absorbs elephant foot


def head_and_shank(z_shoulder):
    return revolved([(R_HEAD - EDGE, 0), (R_HEAD, EDGE), (R_HEAD, Z_HEAD - 0.3), (R_HEAD - 0.3, Z_HEAD),
                     (dim('COLLAR_D_HEAD') / 2, Z_HEAD), (dim('COLLAR_D_TOP') / 2, Z_COLLAR),
                     (R_SHANK, Z_COLLAR), (R_SHANK, z_shoulder)])


HEX_AF = slot_for(dim('HEX_KEY_AF'), dim('HEX_KEY_CLEARANCE'), PROCESS)
HEX_RC = HEX_AF / math.sqrt(3)          # centre to corner


def hex_socket(af=HEX_AF, d=None):
    """Hex socket opening onto the bed: full flats to HEX_FLAT_DEPTH, then a 45° point (blunted to Ø0.6: a sharp apex
    tessellates into a degenerate triangle), so the roof prints without a bridge. A 0.4 mm 45° chamfer at the mouth takes the elephant foot."""
    d = dim('HEX_FLAT_DEPTH') if d is None else d
    rc = af / math.sqrt(3)
    prism = extrude(RegularPolygon(af / 2, 6, major_radius=False), amount=d + rc + 2).moved(Pos(0, 0, -1))
    shape = Pos(0, 0, (d - 1) / 2) * Cylinder(rc + 1, d + 1) + Pos(0, 0, d + (rc - 0.3) / 2) * Cone(rc, 0.3, rc - 0.3)
    mouth = Pos(0, 0, -0.5) * Cone(rc + 0.9, rc - 0.1, 1.0)    # 45°: 0.4 wider than the corners at z = 0
    return (prism & shape) + mouth, d


def end(z_shoulder, z_tip, major=MAJOR, minor=MINOR):
    """The screw's threaded end between two heights; the gauges use it with other diameters."""
    return threaded_end(
        z_shoulder, z_tip, R_SHANK, major, minor, dim('THREAD_PITCH'), dim('THREAD_CREST_FLAT'),
        dim('THREAD_ROOT_FLAT'), dim('TIP_D'), dim('TIP_CONE_HALF_ANGLE'), dim('TIP_CONE_L'),
        dim('THREAD_RUN_IN'), dim('TIP_EDGE'), dim('SHOULDER_CHAMFER'))


def thread_area_error(stl, z_shoulder, z_tip, majors=(MAJOR,), minors=(MINOR,)):
    """Largest relative difference between level cuts of the exported mesh and the drawn thread, over the
    heights where the thread is full. The broken thread of print 2 would have read about 0.1 here."""
    want = sum(section_area(a, b, dim('THREAD_PITCH'), dim('THREAD_CREST_FLAT'), dim('THREAD_ROOT_FLAT'))
               for a, b in zip(majors, minors, strict=True))
    z0 = z_shoulder + max(majors) / 2 - R_SHANK + 0.3
    z1 = z_tip - dim('TIP_CONE_L') - dim('THREAD_RUN_IN') - 0.3
    tris = load(stl)
    return max(abs(footprint(tris, z0 + (z1 - z0) * i / 12).area / want - 1) for i in range(13))


def build():
    z_shoulder = dim('THREAD_END_Z')
    body = head_and_shank(z_shoulder) + end(z_shoulder, dim('OVERALL_L'))
    recess, d = hex_socket()
    return body - recess, d


if __name__ == '__main__':
    part, depth = build()
    assert fits_bed(part, BED)
    report = {
        'part': 'screw', 'overall_mm': round(part.bounding_box().size.Z, 2), 'volume_mm3': round(part.volume, 1),
        'thread_major_modelled': MAJOR, 'thread_minor_modelled': MINOR,
        'thread_flank_deg_from_axis': round(flank_angle(MAJOR, MINOR, dim('THREAD_PITCH'), dim('THREAD_CREST_FLAT'),
                                                        dim('THREAD_ROOT_FLAT')), 1),
        'shank_d_modelled': round(2 * R_SHANK, 2),
        'hex_socket_af_modelled': round(HEX_AF, 2),
        'wall_head_at_hex_corner_mm': round(min(
            probe(part, (0.99 * HEX_RC * math.cos(a), 0.99 * HEX_RC * math.sin(a), 2),
                  ((R_HEAD + 1) * math.cos(a), (R_HEAD + 1) * math.sin(a), 2))
            for a in [math.radians(15 * i) for i in range(24)]), 2),
        'material_above_socket_point_mm': round(probe(part, (0, 0, depth + HEX_RC - 0.01), (0, 0, Z_HEAD + 1)), 2),
        'overhangs': {k: round(v, 2) for k, v in overhangs(part).items()},
    }
    stl = export('screw', part, OUT, tolerance=0.01, angular_tolerance=0.1)
    report['mesh'] = mesh_check(stl)
    report['thread_section_area_error'] = round(thread_area_error(stl, dim('THREAD_END_Z'), dim('OVERALL_L')), 4)
    assert report['thread_section_area_error'] < 0.01, report['thread_section_area_error']
    report['layers'] = layers(stl)[0]
    (OUT / 'checks.json').write_text(json.dumps(report, indent=2) + '\n')
    preview(stl, OUT / 'preview.png')
    print(json.dumps({k: v for k, v in report.items() if k not in ('mesh', 'layers')}, indent=1))
    print('layers:', {k: report['layers'][k] for k in ('max_area_outside_45deg_layer_envelope_mm2',
                                                       'new_islands_without_previous_layer_overlap',
                                                       'max_downward_surface_angle_from_vertical_deg')})
