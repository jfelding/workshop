"""Four short copies of the screw's threaded end, to try in the enclosure before printing the screw.

    uv run python cad/thread_gauges.py     # exports/thread_gauges.{stl,step,png}

Each has the screw's tip, thread and shoulder on a Ø16 grip disc. The notches count the size: 1 notch is
0.4 mm smaller across the thread than the screw, 2 notches is the screw's own thread, 3 and 4 notches are
0.4 and 0.8 mm larger (GAUGE_STEPS). Print them head-down like the screw.
"""
import json
import sys
from pathlib import Path

from build123d import Box, Pos, Rot

from workshop.cad.checks import overhangs
from workshop.cad.export import export_many
from workshop.cad.printability import layers, mesh_check
from workshop.measure import dims

sys.path.insert(0, str(Path(__file__).parent))
import measurements as m                                      # noqa: E402
from threaded_end import revolved, threaded_end              # noqa: E402
from screw import MAJOR, R_SHANK                              # noqa: E402

dim = dims(m)
OUT = Path(__file__).parents[1] / 'exports'
GRIP_R, GRIP_H, NECK = 8.0, 4.0, 3.0      # choices: a disc to turn by hand, a short shank above it
THREADED = dim('OVERALL_L') - dim('THREAD_END_Z')     # the screw's own shoulder-to-tip length


def gauge(step, notches):
    z_sh = GRIP_H + NECK
    body = revolved([(GRIP_R - 0.6, 0), (GRIP_R, 0.6), (GRIP_R, GRIP_H), (R_SHANK, GRIP_H), (R_SHANK, z_sh)])
    major = MAJOR + step
    body += threaded_end(z_sh, z_sh + THREADED, R_SHANK, major, major - 2 * dim('THREAD_DEPTH'),
                         dim('THREAD_PITCH'), dim('TIP_D'), dim('TIP_CONE_HALF_ANGLE'), dim('SHOULDER_CHAMFER'))
    for i in range(notches):
        body -= Rot(0, 0, 36 * i) * Pos(GRIP_R, 0, GRIP_H / 2) * Box(2.4, 1.6, GRIP_H + 2)
    return body


if __name__ == '__main__':
    solids = [Pos(20 * i, 0, 0) * gauge(s, i + 1) for i, s in enumerate(dim('GAUGE_STEPS'))]
    stl = export_many('thread_gauges', solids, OUT, tolerance=0.01, angular_tolerance=0.1)
    report = {'part': 'thread_gauges', 'thread_major_modelled': [round(MAJOR + s, 2) for s in dim('GAUGE_STEPS')],
              'overhangs': [{k: round(v, 2) for k, v in overhangs(s).items()} for s in solids],
              'mesh': mesh_check(stl, expected_parts=len(solids)), 'layers': layers(stl)[0]}
    (OUT / 'checks-thread_gauges.json').write_text(json.dumps(report, indent=2) + '\n')
    print(report['thread_major_modelled'], report['overhangs'])
