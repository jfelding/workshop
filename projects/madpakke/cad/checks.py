"""Everything the rig must satisfy, measured on the solids and on the STL files. Exits non-zero on failure."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

from build123d import Axis, Pos
from workshop.cad.checks import fits_bed, overhangs, overlap, probe
from workshop.cad.geometry import box, cylinder
from workshop.cad.printability import layers, mesh_check

import measurements as m
from rig import *

# general figures, not measured here; only used to compare floors
E_PLA, WEIGHT = 3000.0, 5.0


def screws(t):
    """Screw envelopes that ride with the slide: heads 5.5 x 3, washers 7 x 0.5 with a head behind."""
    out = {}
    for k in (-1, 1):
        for y in FLOOR_SCREWS: out[f"floor screw {k} {y}"] = cylinder(2.75, 3, "z", (k * SX, y, 1.5))
        for y in CUT_SCREWS: out[f"cutter screw {k} {y}"] = cylinder(2.75, 3, "z", (k * SX, y, t + m.RAMP + 1.5))
        out[f"wire clamp {k}"] = cylinder(3.5, 4, "y", (k * CLAMP_X, R1 + 2.1, clamp_z(t)))
    return out


def motion(name):
    t = m.SLICES[name]
    mov = slide(t); bad = [(a, b, v) for a, b in combinations(mov, 2) if (v := overlap(mov[a], mov[b])) > 0]
    mov |= screws(t)
    wire = box(-FOOT[0], FOOT[0], WIRE_Y - .35, WIRE_Y + .35, t - .35, t + .35)     # any wire up to 0.7
    if (v := overlap(wire, mov["cutter"])) > 0: bad.append(("wire", "cutter", v))
    mov["wire"] = wire
    fix = fixed()
    for k in (-1, 1):                 # M3x12 stop screws, held in the legs, tips in the runner slots
        fix[f"stop {k}"] = cylinder(1.5, 12, "x", (k * (WALL1 - 6), STOP_Y, STOP_Z))
    fix["food"] = box(-39, 39, -31, 31, t + m.RAMP, 40)       # resting on the plate after the cut
    bread = box(-49, 49, -49, 49, -FL - 12, -FL - .01)
    gap, n = 9., 0
    for i in range(int(STROKE) + 1):
        for a, p in mov.items():
            q = Pos(0, -i, 0) * p
            for b, f in {**fix, "bread": bread}.items():
                if b == "food" and a == "wire": continue
                n += 1
                if (v := overlap(q, f)) > 0: bad.append((a, b, i, round(v, 3)))
            # the part of the slice already cut has dropped onto the bread
            y0 = max(-31, WIRE_Y - i + 1.5)
            if y0 < 31 and a != "wire":
                n += 1
                if (v := overlap(q, box(-39, 39, y0 + 3.2, 34, -FL, -FL + t))) > 0 and y0 + 3.2 < 31: bad.append((a, "fallen slice", i, round(v, 3)))
            if i % 12 == 0 and a in ("cutter", "wire"): gap = min(gap, q.distance_to(fix["frame"]))
    # the stops must stop it: one millimetre past either end has to collide
    for d in (3., -STROKE - 3.):
        if overlap(Pos(0, d, 0) * mov["runner L"], fix["stop -1"]) == 0: bad.append(("no stop", d))
    end = WIRE_Y - STROKE
    if end > -HY: bad.append(("wire does not leave the food", end))
    return name, dict(tests=n, cutter_to_frame_mm=round(gap, 2), wire_past_well_mm=round(-HY - end, 2)), bad


def part(name):
    p, _ = printable()[name]
    row = mesh_check(OUT / f"{name}.stl"); s, _ = layers(OUT / f"{name}.stl")
    return name, dict(fits_bed=fits_bed(p, BED), volume_cm3=round(p.volume / 1000, 1),
                      overhang_mm2=round(overhangs(p)["steeper_than_45_mm2"], 1), watertight=row["watertight"],
                      worst_area_outside_45_mm2=round(s["max_area_outside_45deg_layer_envelope_mm2"], 2))


def walls():
    c = cutter(m.SLICES["butter"]); r = runner(1); zc = clamp_z(m.SLICES["butter"])
    return {"runner, slot to screw hole": probe(r, (SX, 26, STOP_Z), (62, 26, STOP_Z)),
            "runner, above slot": probe(r, (59, 40, STOP_Z), (59, 40, 0)),
            "butter cutter, under wire screw": probe(c, (CLAMP_X, 100, zc), (CLAMP_X, 100, -9)),
            "butter cutter, over wire screw": probe(c, (CLAMP_X, 100, zc), (CLAMP_X, 100, 9)),
            "wire screw to side slot": probe(c, (CLAMP_X, 100, m.SLICES["butter"] - .3), (60, 100, m.SLICES["butter"] - .3)),
            "cutter, screw hole to inside": probe(c, (SX, 48, -1.5), (SX - 40, 48, -1.5)),
            "leg lip": probe(leg(1), (59, 0, -9), (59, 0, 20))}


def sag(b, h, span): return 5 * WEIGHT * span ** 3 / (384 * E_PLA * b * h ** 3 / 12)


if __name__ == "__main__":
    ja, jb = crimp_jaw(), crimp_jaw().rotate(Axis.Z, 180)
    # closed on paper: 0.1 apart they must mesh, half a pitch out they must not
    jaw = dict(meshed=overlap(ja, Pos(.1, 0, 0) * jb), shifted=overlap(ja, Pos(.1, m.RIDGE[0] / 2, 0) * jb))
    res, fail = {"motion": {}, "parts": {}}, []
    static = fixed()
    fail += [(a, b, v) for a, b in combinations(static, 2) if (v := overlap(static[a], static[b])) > 0]
    with ProcessPoolExecutor(5) as ex:
        jobs = [ex.submit(motion, n) for n in m.SLICES] + [ex.submit(part, n) for n in printable()]
        for j in jobs:
            r = j.result()
            if len(r) == 3: res["motion"][r[0]] = r[1]; fail += [(r[0], *b) for b in r[2]]
            else:
                res["parts"][r[0]] = r[1]
                if not r[1]["fits_bed"]: fail.append((r[0], "bed"))
    res["walls_mm"] = {k: round(v, 2) for k, v in walls().items()}
    fail += [(k, v) for k, v in res["walls_mm"].items() if v < 0.8]
    res["crimp_overlap_mm3"] = {k: round(v, 2) for k, v in jaw.items()}
    if jaw["meshed"] > 0 or jaw["shifted"] < 1: fail.append(("crimp", jaw))
    res["floor_sag_mm_5N_PLA"] = {"machine 2.0 thick": round(sag(64, 2, 84.6), 2), "rig 3.0 thick": round(sag(64, 3, 2 * SX), 2)}
    res["failures"] = [str(f) for f in fail]
    (OUT / "checks.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1)[:6000]); sys.exit(bool(fail))
