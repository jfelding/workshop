"""Grinder adapter: screws into the 1Zpresso Q Air where its catch cup goes, and stands on the AeroPress chamber.

    uv run python cad/grinder_adapter.py [donors]     # donors: folder with cup35.npy and c2.npy, to compare against

Printed as it stands: skirt on the bed, thread up. z = 0 is the bottom of the skirt.
"""
import json
import math
import sys
from pathlib import Path

from build123d import Compound, Pos, Rot, Solid, Wire, export_stl

from workshop.cad.checks import fits_bed, overhangs, overlap, probe
from workshop.cad.export import export
from workshop.cad.geometry import box
from workshop.cad.preview import preview
from workshop.cad.printability import footprint, layers, load, mesh_check
from workshop.measure import dims

import measurements as m
from container import BED, OUT, ROOT, ring

dim = dims(m)
bore, neck, crest = dim("CUP_BORE") / 2, dim("CUP_NECK") / 2, dim("CUP_THREAD_OD") / 2
socket, skirt, deep = dim("C2_SOCKET") / 2, dim("C2_SKIRT") / 2, dim("C2_SKIRT_DEPTH")
edge = dim("CUP_SHOULDER") / 2
OUTSIDE = deep + socket + dim("ADAPTER_CONE") * math.sqrt(2)      # r + z along the cone's outside
SHOULDER = round((OUTSIDE - edge + 0.8) / 0.2) * 0.2              # on a whole layer; a 0.8 mm band below it
TOP = SHOULDER + dim("CUP_NECK_HEIGHT")


def thread():
    """The cup's thread: one tooth, about a turn and a half, blunt ends."""
    root, tip, sections = dim("CUP_THREAD_ROOT") / 2, dim("CUP_THREAD_CREST") / 2, []
    slope = (root - tip) / (crest - neck)
    n = 108
    for i in range(n + 1):
        a = dim("CUP_THREAD_DEGREES") * i / n
        z = SHOULDER + dim("CUP_THREAD_FROM") + dim("CUP_THREAD_PITCH") * a / 360
        inner = neck - 0.5                                        # sunk into the neck so the union is clean
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        half = root + 0.5 * slope
        sections.append(Wire.make_polygon([(r * c, r * s, z + h) for r, h in
                                           ((inner, half), (crest, tip), (crest, -tip), (inner, -half))], close=True))
    t = Solid.loft(sections, ruled=True)
    return t if t.volume > 0 else -t


def foot_lugs():
    """Four lugs at the bottom of the skirt, rising the way the filter cap's do."""
    half, r1, out = dim("C2_LUG_ARC") / 2, dim("C2_LUG_OD") / 2, []
    sections = []
    for i in range(17):
        f = i / 16
        a = math.radians(-half + 2 * half * f)
        h = dim("C2_LUG_LOW") + (dim("C2_LUG_HIGH") - dim("C2_LUG_LOW")) * f
        c, s = math.cos(a), math.sin(a)
        sections.append(Wire.make_polygon([(r * c, r * s, z) for r, z in
                                           ((skirt - 0.5, 0), (r1, 0), (r1, h), (skirt - 0.5, h))], close=True))
    one = Solid.loft(sections, ruled=True)
    one = one if one.volume > 0 else -one
    return [Rot(0, 0, 90 * k) * one for k in range(4)]


def adapter():
    body = ring([(socket + 0.4, 0), (skirt, 0), (skirt, OUTSIDE - skirt), (edge, OUTSIDE - edge), (edge, SHOULDER),
                 (neck, SHOULDER), (neck, TOP - 0.35), (neck - 0.35, TOP), (bore + 0.4, TOP), (bore, TOP - 0.4),
                 (bore, deep + socket - bore), (socket, deep), (socket, 0.4)])
    for piece in [thread(), *foot_lugs()]:
        before = body.volume
        body = body + piece
        assert body.volume > before + 20, "a tooth or lug vanished in the union"
    assert len(body.solids()) == 1
    return body


def donor_match(stl, folder):
    """Largest area (mm2) by which level cuts differ from the donors' own meshes, where the geometry is copied."""
    import numpy as np
    from shapely.affinity import rotate
    ours, cup, c2 = load(stl), np.load(folder / "cup35.npy"), np.load(folder / "c2.npy")
    start = -90 + (dim("CUP_THREAD_FROM") - 2.4) * 90             # where the cup's thread begins, degrees
    worst = {}
    for name, donor, shift, turn, heights in (("neck", cup, 80 - SHOULDER, start, (1.07, 2.63, 4.13, 6.37, 8.09, 9.71)),
                                              ("skirt", c2, 0, 0, (1.03, 2.51, 5.07, 11.03))):
        base = SHOULDER if name == "neck" else 0
        for h in heights:
            a = rotate(footprint(ours, base + h), turn, origin=(0, 0))
            b = footprint(donor, base + h + shift)
            assert not a.is_empty and not b.is_empty
            worst[name] = max(worst.get(name, 0), a.symmetric_difference(b).area)
            assert a.symmetric_difference(b).area < 0.05 * b.area, (name, h, a.area, b.area)
    return {f"{k}_worst_difference_mm2": round(v, 2) for k, v in worst.items()}


def main(folder=None):
    part = adapter()
    chamber = ring([(dim("CHAMBER_OD") / 2 - dim("CHAMBER_WALL"), -40), (dim("CHAMBER_OD") / 2, -40),
                    (dim("CHAMBER_OD") / 2, 0), (dim("CHAMBER_OD") / 2 - dim("CHAMBER_WALL"), 0)])
    rests = deep + socket - dim("CHAMBER_OD") / 2                  # the chamber's rim touches the cone here
    assert overlap(part, Pos(0, 0, rests - 0.02) * chamber) < 0.05
    assert overlap(part, Pos(0, 0, rests + 0.3) * chamber) > 1, "the chamber should stop on the cone"
    path = ring([(0, -1), (bore - 0.02, -1), (bore - 0.02, TOP + 1), (0, TOP + 1)])
    assert overlap(part, path) < 0.01, "something stands in the way of the grounds"
    mid = (SHOULDER + deep + socket - bore) / 2
    r = {"height": round(TOP, 1), "widest": dim("C2_LUG_OD"), "shoulder_z": round(SHOULDER, 2),
         "chamber_goes_in": round(rests, 1), "gap_round_chamber_per_side": (dim("C2_SOCKET") - dim("CHAMBER_OD")) / 2,
         "clear_bore": dim("CUP_BORE"),
         "skirt_wall": round(probe(part, (socket - 1, 0.01, 8), (skirt + 1, 0.01, 8)), 2),
         "neck_wall": round(probe(part, (bore - 1, 0.01, TOP - 1), (crest + 1, 0.01, TOP - 1)), 2),
         "cone_wall_level": round(probe(part, (bore - 1, 0.01, 18), (skirt + 1, 0.01, 18)), 2)}
    assert min(r["skirt_wall"], r["neck_wall"]) > 1.7 and mid > deep
    assert fits_bed(part, BED)
    stl = export("grinder_adapter", part, OUT)
    mesh_check(stl)
    summary, _ = layers(stl)
    r.update(plastic_cm3=round(part.volume / 1000, 1),
             steeper_than_45_mm2=round(overhangs(part)["steeper_than_45_mm2"], 1),
             worst_layer_step_mm=summary["worst_layer_boundary_offset_mm"])
    if folder:
        r["against_donors"] = donor_match(stl, Path(folder))
    tmp = ROOT / "scratch"
    tmp.mkdir(exist_ok=True)
    cut = box(-100, 100, -100, 0, -100, 100)
    half = [part - cut, Pos(0, 0, rests - 0.02) * chamber - cut]
    export_stl(Compound(children=[s for p in half for s in p.solids()]), tmp / "section_grinder_adapter.stl")
    preview(tmp / "section_grinder_adapter.stl", OUT / "section_grinder_adapter.png")
    if folder:
        (OUT / "checks_grinder_adapter.json").write_text(json.dumps(r, indent=2) + "\n")
    print(json.dumps(r, indent=2))


if __name__ == "__main__":
    main(*sys.argv[1:2])
