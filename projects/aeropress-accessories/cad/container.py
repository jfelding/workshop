"""Bean containers and cap: one-scoop, two-scoop and cap for one AeroPress model.

    uv run python cad/container.py classic      # or: go

Every piece has the same joint, a jam-jar closure. Below the floor of each container (and under the cap) is a
narrower spigot with three sloping lugs. It drops into the mouth of the piece below, between three lugs there, and a
sixth of a turn pulls it down onto a 45 degree seat. So a container's floor is the lid of the one below.

Heights here are measured from a container's rim, z = 0, upwards. In that frame the piece above sits seated.
"""
import json
import math
import sys
from pathlib import Path

from build123d import (Axis, BuildLine, BuildSketch, Compound, Plane, Polyline, Pos, Rot, Solid, Wire,
                       export_stl, make_face, revolve)

from workshop.cad.checks import fits_bed, overhangs, overlap, probe
from workshop.cad.export import export
from workshop.cad.geometry import box, cylinder
from workshop.cad.preview import preview
from workshop.cad.printability import layers, mesh_check
from workshop.measure import dims

import measurements as m

dim = dims(m)
ROOT = Path(__file__).parents[1]
OUT = ROOT / "exports"
BED = (256, 256, 260)                       # equipment/bambulab-p3c
LAYER = 0.2
STACKS = {"classic": (2, 2, 1), "go": (2, 2)}      # scoops, bottom to top; the Go is too shallow for a fifth

wall, floor = dim("WALL"), dim("FLOOR")
lug, crest, gap = dim("LUG_DEPTH"), dim("LUG_CREST") / 2, dim("JOINT_GAP")
rise = dim("LUG_LEAD") * dim("LUG_ARC") / 360 / 2       # a lug's centre line climbs this much either side
SEAT = wall - 0.4                           # bevel inside the rim; leaves a 0.4 mm flat on top


class Shape:
    """Radii and joint heights for one bore."""

    def __init__(self, bore):
        self.bore = bore
        self.outer = (bore - dim("BORE_GAP")) / 2
        self.inner = self.outer - wall
        self.core = self.inner - gap - lug                 # outside of the spigot
        self.spigot_in = self.core - wall
        self.seat_r = self.inner + SEAT                    # where the 45 degree seat meets z = 0
        self.cone_z = self.core - self.seat_r              # the spigot's cone starts here (negative)
        # The mouth's lugs clear the cone by the joint gap; the spigot's lugs sit one lug below them.
        self.mouth_z = (self.inner - lug) - self.seat_r - gap * math.sqrt(2) - rise - crest
        self.spigot_z = self.mouth_z - (2 * crest + (lug - gap)) - dim("LUG_PLAY")
        self.bottom = round(self.spigot_z - rise - crest - lug - 0.4, 1)   # underside of the floor above


def ring(points):
    """Revolve an (r, z) outline about Z."""
    with BuildSketch(Plane.XZ) as s:
        with BuildLine():
            Polyline(*points, close=True)
        make_face()
    return revolve(s.sketch, Axis.Z)


def lugs(base_r, tip_r, z):
    """Three sloping lugs from the wall at base_r to tip_r, centred on height z, right-handed, tapered at the ends."""
    out = 1 if tip_r > base_r else -1
    half, steps, sections = dim("LUG_ARC") / 2, 20, []
    for i in range(steps + 1):
        a = -half + 2 * half * i / steps
        d = abs(tip_r - base_r) * min(1, 0.3 + 0.7 * (half - abs(a)) / 8)
        zc = z + dim("LUG_LEAD") * a / 360
        profile = [(base_r - out * 0.5, crest + d), (base_r, crest + d), (base_r + out * d, crest),
                   (base_r + out * d, -crest), (base_r, -crest - d), (base_r - out * 0.5, -crest - d)]
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        sections.append(Wire.make_polygon([(r * c, r * s, zc + h) for r, h in profile], close=True))
    one = Solid.loft(sections, ruled=True)
    if one.volume < 0:
        one = -one
    return [Rot(0, 0, k * 120) * one for k in range(3)]


def add(part, pieces):
    for p in pieces:
        before = part.volume
        part = part + p
        assert part.volume > before + 1, "a lug vanished in the union"
    return part


def container(s, pitch):
    """A container whose rim is `pitch` above the rim of the one below. Rim at z = 0, floor at s.bottom - pitch."""
    base, cone = s.bottom - pitch, s.cone_z - pitch
    t = wall * math.sqrt(2)                              # keeps the sloping wall as thick as the straight one
    body = ring([(0, base), (s.core - 0.4, base), (s.core, base + 0.4), (s.core, cone),
                 (s.outer, cone + s.outer - s.core), (s.outer, 0), (s.seat_r, 0), (s.inner, -SEAT),
                 (s.inner, cone + s.inner - s.core + t), (s.spigot_in, cone + s.spigot_in - s.core + t),
                 (s.spigot_in, base + floor), (0, base + floor)])
    return add(body, lugs(s.core, s.core + lug, s.spigot_z - pitch) + lugs(s.inner, s.inner - lug, s.mouth_z))


def cap(s):
    """Seated on a rim at z = 0."""
    R, under = dim("CAP_DIAMETER") / 2, s.outer - s.seat_r      # the cap's underside, resting on the plunger
    top, cut = under + dim("CAP_THICKNESS"), dim("CAP_UNDERCUT")
    body = ring([(0, top), (R - 0.6, top), (R, top - 0.6), (R, under + cut), (R - cut, under), (s.outer, under),
                 (s.core, s.cone_z), (s.core, s.bottom), (s.spigot_in, s.bottom), (s.spigot_in, top - floor),
                 (0, top - floor)])
    body = add(body, lugs(s.core, s.core + lug, s.spigot_z))
    for k in range(15):                                         # grip
        body -= Rot(0, 0, k * 24) * cylinder(4, 20, "z", (R + 3, 0, under))
    for k in range(3):                                          # air in under the rim
        body -= Rot(0, 0, k * 120 + 12) * box(s.outer + 0.2, R + 1, -2, 2, under - 0.01, under + 1)
    return body


def cavity(s, pitch, top):
    """ml, by revolving the empty outline. Ignores the lugs, which take about 0.3 ml."""
    base, cone, t = s.bottom - pitch, s.cone_z - pitch, wall * math.sqrt(2)
    space = ring([(0, base + floor), (s.spigot_in, base + floor), (s.spigot_in, cone + s.spigot_in - s.core + t),
                  (s.inner, cone + s.inner - s.core + t), (s.inner, s.bottom), (0, s.bottom)])
    lug_ml = 0.0
    for shape in lugs(s.inner, s.inner - lug, s.mouth_z):
        lug_ml += overlap(space, shape)
    ml = (space.volume - lug_ml) / 1000
    if top:                                                      # the cap's hollow counts too
        ml += math.pi * s.spigot_in ** 2 * (s.outer - s.seat_r + dim("CAP_THICKNESS") - floor - s.bottom) / 1000
    return ml


def pitch_for(s, scoops):
    """Rim-to-rim height that holds this many scoops under another container, up to a whole layer."""
    want, trial = scoops * dim("SCOOP_ML"), 30.0
    per_mm = math.pi * s.inner ** 2 / 1000
    return round(math.ceil((trial + (want - cavity(s, trial, False)) / per_mm) / LAYER - 1e-6) * LAYER, 1)


def checks(s, model, one, two, lid, pitches):
    """Numbers for exports/checks_<model>.json. Raises on failure."""
    r = {"tube_outside_diameter": round(2 * s.outer, 2), "mouth_diameter": round(2 * (s.inner - lug), 2)}
    for name, above in (("cap", lid), ("container", Pos(0, 0, pitches[1]) * one)):
        turn = {a: overlap(one, Rot(0, 0, a) * above) for a in range(0, 61, 5)}
        assert max(turn.values()) < 0.05, (name, "binds while turning", turn)
        lift = [overlap(one, Pos(0, 0, z) * Rot(0, 0, 60) * above) for z in (1, 2, 3, 5, 7)]
        assert max(lift) < 0.05, (name, "will not lift off when turned open", lift)
        held = overlap(one, Pos(0, 0, 0.6) * above)
        assert held > 2, (name, "not held when shut", held)
        r[f"{name}_overlap_turning_mm3"] = round(max(turn.values()), 3)
        r[f"{name}_overlap_if_pulled_0.6mm_shut_mm3"] = round(held, 1)
    height = sum(pitches[n] for n in STACKS[model]) - s.bottom + (s.outer - s.seat_r)
    room_left = dim(f"{model.upper()}_DEPTH") - height
    assert room_left >= dim("DEPTH_MARGIN"), ("stack too tall", height)
    assert dim("CAP_DIAMETER") > s.bore + 6
    mid = -pitches[1] / 2 + 2
    r["tube_wall"] = round(probe(one, (s.inner - 1, 0, mid), (s.outer + 1, 0, mid)), 2)
    low = s.bottom - pitches[1]
    r["floor"] = round(probe(one, (0, 0, low - 1), (0, 0, low + 4)), 2)
    assert min(r["tube_wall"], r["floor"]) > 1.05
    r.update(stack="+".join(map(str, STACKS[model])), stack_below_plunger_rim=round(height, 1),
             room_left_below=round(room_left, 1),
             ml_one=round(cavity(s, pitches[1], False), 1), ml_two=round(cavity(s, pitches[2], False), 1),
             ml_one_under_cap=round(cavity(s, pitches[1], True), 1),
             ml_two_under_cap=round(cavity(s, pitches[2], True), 1),
             ml_stack=round(sum(cavity(s, pitches[n], i == len(STACKS[model]) - 1)
                                for i, n in enumerate(STACKS[model])), 1))
    return r


def pictures(model, s, one, two, lid, pitches):
    """The stack pulled apart, and cut in half while shut."""
    tmp = ROOT / "scratch"
    tmp.mkdir(exist_ok=True)
    z, shut, apart = 0.0, [], []
    for i, n in enumerate(STACKS[model]):
        z += pitches[n]
        shut.append(Pos(0, 0, z) * (one if n == 1 else two))
        apart.append(Pos(0, 0, z + 14 * i) * (one if n == 1 else two))
    shut.append(Pos(0, 0, z) * lid)
    apart.append(Pos(0, 0, z + 14 * len(STACKS[model])) * lid)
    half = [p - box(-100, 100, -100, 0, -100, 300) for p in shut]
    for name, items in ((f"stack_{model}", apart), (f"section_{model}", half)):
        export_stl(Compound(children=[x for p in items for x in p.solids()]), tmp / f"{name}.stl")
        preview(tmp / f"{name}.stl", OUT / f"{name}.png")


def main(model):
    s = Shape(dim(f"{model.upper()}_BORE"))
    pitches = {n: pitch_for(s, n) for n in (1, 2)}
    one, two, lid = container(s, pitches[1]), container(s, pitches[2]), cap(s)
    result = checks(s, model, one, two, lid, pitches)
    for name, part, flip in (("one_scoop", one, 0), ("two_scoop", two, 0), ("cap", lid, 180)):
        part = Rot(flip, 0, 0) * part
        part = Pos(0, 0, -part.bounding_box().min.Z) * part
        assert fits_bed(part, BED)
        stl = export(f"{name}_{model}", part, OUT)
        mesh_check(stl)
        summary, _ = layers(stl)
        result[name] = {"height": round(part.bounding_box().size.Z, 1), "plastic_cm3": round(part.volume / 1000, 1),
                        "steeper_than_45_mm2": round(overhangs(part)["steeper_than_45_mm2"], 1),
                        "worst_layer_step_mm": summary["worst_layer_boundary_offset_mm"]}
    pictures(model, s, one, two, lid, pitches)
    (OUT / f"checks_{model}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] not in (["classic"], ["go"]):
        sys.exit("usage: container.py classic|go")
    main(sys.argv[1])
