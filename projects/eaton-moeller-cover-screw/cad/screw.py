"""The cover screw, printed head-down: head on the bed, tip up.

    uv run python cad/screw.py      # exports/screw.{stl,step,png}, exports/checks.json (screw)

A plain round shank replaces the original's fluted one. The flutes only keep a moulding's walls even;
on a print they would take away torsional strength where a printed screw is weakest.
"""
import json
import sys
from pathlib import Path

from build123d import Box, Cone, Pos

from workshop.cad.checks import fits_bed, overhangs, probe
from workshop.cad.export import export
from workshop.cad.preview import preview
from workshop.cad.printability import layers, mesh_check
from workshop.measure import dims

sys.path.insert(0, str(Path(__file__).parent))
import measurements as m                                      # noqa: E402
from threaded_end import revolved, threaded_end              # noqa: E402

dim = dims(m)
OUT = Path(__file__).parents[1] / 'exports'
BED = (220, 220, 270)   # Neptune 3 Pro, equipment/neptune-3-pro

R_HEAD = dim('HEAD_D') / 2
Z_HEAD = dim('HEAD_L')
Z_COLLAR = Z_HEAD + dim('COLLAR_L')
R_SHANK = dim('SHANK_D') / 2
MAJOR = dim('THREAD_MAJOR') - dim('THREAD_CLEARANCE')
MINOR = round(MAJOR - 2 * dim('THREAD_DEPTH'), 3)
EDGE = 0.6              # head chamfer on the bed: rounds the head as on the original, absorbs elephant foot


def head_and_shank(z_shoulder):
    return revolved([(R_HEAD - EDGE, 0), (R_HEAD, EDGE), (R_HEAD, Z_HEAD - 0.3), (R_HEAD - 0.3, Z_HEAD),
                     (dim('COLLAR_D') / 2, Z_HEAD), (dim('COLLAR_D') / 2, Z_COLLAR),
                     (R_SHANK, Z_COLLAR), (R_SHANK, z_shoulder)])


def cross_recess():
    """Combination cross: two slots for a flat blade, a cone in the middle for a PH2 point."""
    d, span, w = dim('CROSS_DEPTH'), dim('CROSS_SPAN'), dim('CROSS_W')
    arms = Box(span, w, d * 2) + Box(w, span, d * 2)               # from z = -d to d; the head starts at 0
    centre = Pos(0, 0, d / 2) * Cone(1.9, 0.6, d)                  # Ø3.8 at the face to Ø1.2 at the floor
    return arms + centre, d


def build():
    z_shoulder = dim('THREAD_END_Z')
    body = head_and_shank(z_shoulder) + threaded_end(
        z_shoulder, dim('OVERALL_L'), R_SHANK, MAJOR, MINOR, dim('THREAD_PITCH'),
        dim('TIP_D'), dim('TIP_CONE_HALF_ANGLE'), dim('SHOULDER_CHAMFER'))
    recess, d = cross_recess()
    return body - recess, d


if __name__ == '__main__':
    part, depth = build()
    assert fits_bed(part, BED)
    span = dim('CROSS_SPAN')
    report = {
        'part': 'screw', 'overall_mm': round(part.bounding_box().size.Z, 2), 'volume_mm3': round(part.volume, 1),
        'thread_major_modelled': MAJOR, 'thread_minor_modelled': MINOR,
        'wall_head_beyond_cross_arm_mm': round(probe(part, (span / 2 - 0.01, 0, 1), (R_HEAD + 1, 0, 1)), 2),
        'floor_under_cross_mm': round(probe(part, (0, 0, depth - 0.01), (0, 0, Z_HEAD + 1)), 2),
        'overhangs': {k: round(v, 2) for k, v in overhangs(part).items()},
    }
    stl = export('screw', part, OUT, tolerance=0.01, angular_tolerance=0.1)
    report['mesh'] = mesh_check(stl)
    report['layers'] = layers(stl)[0]
    (OUT / 'checks.json').write_text(json.dumps(report, indent=2) + '\n')
    preview(stl, OUT / 'preview.png')
    print(json.dumps({k: v for k, v in report.items() if k not in ('mesh', 'layers')}, indent=1))
    print('layers:', {k: report['layers'][k] for k in ('max_area_outside_45deg_layer_envelope_mm2',
                                                       'new_islands_without_previous_layer_overlap',
                                                       'max_downward_surface_angle_from_vertical_deg')})
