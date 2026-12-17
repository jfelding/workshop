"""Four short copies of the screw's threaded end, to try in the enclosure before printing the screw.

    uv run python cad/thread_gauges.py     # exports/thread_gauges.{stl,step,png}

Each has the screw's tip, thread and shoulder on a Ø16 grip disc. The notches count the size: 1 notch is
0.4 mm smaller across the thread than the screw, 2 notches is the screw's own thread, 3 and 4 notches are
0.4 and 0.8 mm larger (GAUGE_STEPS). Each also has a hex socket in its disc, 6.1 / 6.2 / 6.3 / 6.4 mm
across flats in the same order (GAUGE_HEX_AF), for the 6 mm key. Print them head-down like the screw.
"""
import json
import sys
from pathlib import Path

from build123d import Box, Pos, Rot

from workshop.cad.checks import overhangs, probe
from workshop.cad.export import export_many
from workshop.cad.printability import layers, mesh_check
from workshop.measure import dims

sys.path.insert(0, str(Path(__file__).parent))
import measurements as m                                      # noqa: E402
from threaded_end import revolved              # noqa: E402
from screw import MAJOR, MINOR, R_SHANK, end, hex_socket, thread_area_error                             # noqa: E402

dim = dims(m)
OUT = Path(__file__).parents[1] / 'exports'
GRIP_R, GRIP_H, NECK = 8.0, 5.0, 3.0      # choices: a disc to turn by hand, a short shank above it
HEX_TEST_DEPTH = 3.0                      # flats deep enough to feel the key's fit; the 45° point rises into the neck
THREADED = dim('OVERALL_L') - dim('THREAD_END_Z')     # the screw's own shoulder-to-tip length


def gauge(step, notches, hex_af):
    z_sh = GRIP_H + NECK
    body = revolved([(GRIP_R - 0.6, 0), (GRIP_R, 0.6), (GRIP_R, GRIP_H), (R_SHANK, GRIP_H), (R_SHANK, z_sh)])
    body += end(z_sh, z_sh + THREADED, MAJOR + step, MINOR + step)
    for i in range(notches):
        body -= Rot(0, 0, 36 * i) * Pos(GRIP_R, 0, GRIP_H / 2) * Box(2.4, 1.6, GRIP_H + 2)
    return body - hex_socket(hex_af, HEX_TEST_DEPTH)[0]


if __name__ == '__main__':
    solids = [Pos(20 * i, 0, 0) * gauge(s, i + 1, af)
              for i, (s, af) in enumerate(zip(dim('GAUGE_STEPS'), dim('GAUGE_HEX_AF'), strict=True))]
    stl = export_many('thread_gauges', solids, OUT, tolerance=0.01, angular_tolerance=0.1)
    report = {'part': 'thread_gauges', 'thread_major_modelled': [round(MAJOR + s, 2) for s in dim('GAUGE_STEPS')],
              'hex_socket_af_modelled': list(dim('GAUGE_HEX_AF')),
              # the largest socket's point where the disc ends and the neck begins: the thinnest wall
              'wall_neck_beside_hex_point_mm': round(probe(solids[-1], (60, 0, GRIP_H + 0.01),
                                                           (60 + R_SHANK + 1, 0, GRIP_H + 0.01)), 2),
              'overhangs': [{k: round(v, 2) for k, v in overhangs(s).items()} for s in solids],
              'mesh': mesh_check(stl, expected_parts=len(solids)), 'layers': layers(stl)[0]}
    z_sh = GRIP_H + NECK
    report['thread_section_area_error'] = round(thread_area_error(
        stl, z_sh, z_sh + THREADED, [MAJOR + s for s in dim('GAUGE_STEPS')],
        [MINOR + s for s in dim('GAUGE_STEPS')]), 4)
    assert report['thread_section_area_error'] < 0.01, report['thread_section_area_error']
    (OUT / 'checks-thread_gauges.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report['thread_major_modelled'], report['overhangs'])
