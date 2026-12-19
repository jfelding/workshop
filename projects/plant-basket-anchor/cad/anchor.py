"""The anchor: a curved plate that sits on the basket's inside wall, a cord hitched round a bar between two
slots, and a V-shaped clip at the top that pinches the edge of the bag lining.

    uv run python cad/anchor.py      # writes exports/anchor.{stl,step,png}, preview.png, checks.json

Built in use position (basket axis = z, rim side up, plate centred on +x), then laid on one end face to print.
"""
import json
import math
import sys
from pathlib import Path

from build123d import Axis, Plane, Polyline, Pos, Rot, extrude, make_face, revolve

from workshop.cad.checks import fits_bed, overhangs, probe
from workshop.cad.export import export
from workshop.cad.preview import preview
from workshop.cad.printability import layers, mesh_check
from workshop.measure import dims

sys.path.insert(0, str(Path(__file__).parent))
import measurements as m  # noqa: E402

dim = dims(m)
OUT = Path(__file__).parents[1] / "exports"
# Bambu Lab P3C in PETG. No fit on this part depends on the printer: nothing mates with a printed size.
BED = (256, 256, 260)   # equipment/bambulab-p3c

R = dim("RIM_OD") / 2                    # back of the plate, against the wall
T = dim("PLATE_THICKNESS")
F = R - T                                # front face (towards the plant)
H = dim("PLATE_HEIGHT")
LV, G, TT, ROOT = dim("CLIP_LENGTH"), dim("CLIP_MOUTH"), dim("CLIP_THICKNESS"), dim("CLIP_ROOT")
SLOT_L, SLOT_H, BAR = dim("CORD_SLOT_LENGTH"), dim("CORD_SLOT_HEIGHT"), dim("CORD_BAR")
ARC = math.degrees(dim("PLATE_WIDTH") / R)

# Side profile in the x-z plane (x = radius from the basket's axis, z = 0 at the plate's top edge).
# The V: the tongue's back runs from the cusp on the plate face (F, -LV) out to (F - G, 0); its front is
# parallel, TT further in, and ramps back into the plate over ROOT below the cusp.
slope = G / LV
profile = [
    (R, 0), (R, -H), (F, -H), (F, -LV - ROOT),
    (F - TT, -LV),                                   # tongue front at the cusp's height
    (F - TT - G + 0.6 * slope, -0.6),                # tongue front, just under the top
    (F - TT - G + 0.6, 0),                           # 0.6 chamfer on the tongue's front top edge (the film runs over it)
    (F - G, 0), (F, -LV), (F, 0),                    # tongue top, down the V to the cusp, up the plate face
]
side = make_face(Polyline(*[(x, 0, z) for x, z in profile], close=True))
anchor = revolve(side, Axis.Z, ARC).rotate(Axis.Z, -ARC / 2)

# Cord slots: elongated hexagons through the plate, pointed at 45° at both ends along the wall. Printed on its
# end, "along the wall" is up, so the pointed ends are the roofs and need no support.
z_up = -LV - ROOT - dim("SLOT_GAP_BELOW_CLIP") - SLOT_H / 2
z_lo = z_up - SLOT_H - BAR
assert z_lo - SLOT_H / 2 >= -H + 3.0, "slots run off the bottom of the plate"
h = SLOT_H / 2
hexagon = [(-SLOT_L / 2, 0), (-SLOT_L / 2 + h, -h), (SLOT_L / 2 - h, -h), (SLOT_L / 2, 0), (SLOT_L / 2 - h, h),
           (-SLOT_L / 2 + h, h)]
for zc in (z_up, z_lo):
    face = make_face(Polyline(*[(y, zc + z) for y, z in hexagon], close=True))
    anchor -= extrude(Plane.YZ.offset(F - 2) * face, amount=T + 4)

assert len(anchor.solids()) == 1 and anchor.is_valid

# --- checks in use position ------------------------------------------------------------------
probes = {
    "plate at the bar's centre, through the wall (mm)": probe(anchor, (F - 1, 0, (z_up + z_lo) / 2), (R + 1, 0, (z_up + z_lo) / 2)),
    "cord bar, slot to slot (mm)": probe(anchor, (F + T / 2, 0, z_up - h + 0.01), (F + T / 2, 0, z_lo)),
    "plate beside the slots, slot end to plate edge (mm)":
        probe(anchor, (F + T / 2, SLOT_L / 2 - 0.01, z_up), (F + T / 2, R, z_up)),
    "plate under the lower slot (mm)": probe(anchor, (F + T / 2, 0, z_lo - h - 0.01), (F + T / 2, 0, -H - 1)),
    "tongue at mid-depth, square to its face (mm)": probe(anchor, (F - G / 2 - TT - 1, 0, -LV / 2), (F - G / 2 + 0.1, 0, -LV / 2)),
}
gap_mouth = (F) - (F - G)   # by construction; probed below as the empty run between tongue and plate
assert probe(anchor, (F - G + 0.01, 0, -0.01), (F - 0.01, 0, -0.01)) == 0.0, "the V is not open at its mouth"
for k, v in probes.items():
    print(f"  {k}: {v:.2f}")
assert probes["cord bar, slot to slot (mm)"] >= BAR - 0.05
assert min(probes.values()) >= 1.6, "a wall under 1.6 mm (four lines)"

# --- print orientation: lie on the end face at -ARC/2 ---------------------------------------
part = anchor.rotate(Axis.Z, ARC / 2).rotate(Axis.X, 90)
part = Pos(0, 0, -part.bounding_box().min.Z) * part
bb = part.bounding_box()
part = Pos(-bb.center().X, -bb.center().Y, 0) * part
assert fits_bed(part, BED)
oh = overhangs(part)
print(f"  overhang steeper than 45°: {oh['steeper_than_45_mm2']:.1f} mm², flat ceilings {oh['flat_ceilings_mm2']:.1f} mm²")

stl = export("anchor", part, OUT)
mesh = mesh_check(stl)
lay, _ = layers(stl)

# The whole set: three anchors at 120°, as they sit in the basket (picture only).
trio = OUT / "three_anchors_as_in_the_basket.stl"
from build123d import Compound, export_stl  # noqa: E402
export_stl(Compound(children=[Rot(0, 0, a) * anchor for a in (0, 120, 240)]), trio)
preview(trio, OUT / "preview.png")
trio.unlink()

checks = {
    "probes_mm": {k: round(v, 2) for k, v in probes.items()},
    "clip_mouth_mm": round(gap_mouth, 2),
    "overhangs_mm2": {k: round(v, 1) for k, v in oh.items()},
    "print_size_mm": [round(v, 1) for v in (bb.size.X, bb.size.Y, bb.size.Z)],
    "volume_cm3": round(part.volume / 1000, 2),
    "mesh": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in mesh.items()} if isinstance(mesh, dict) else str(mesh),
    "layers": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in lay.items()},
}
(OUT / "checks.json").write_text(json.dumps(checks, indent=2, default=str) + "\n")
print(json.dumps(checks["layers"], default=str))
