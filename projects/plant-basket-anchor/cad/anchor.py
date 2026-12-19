"""The anchor: a curved plate that sits horizontally on the basket's inside wall. The cord comes in through
the weave and passes through two holes; two short, thick J-hooks rise from the plate's bottom edge. The bag
is folded outwards over the hooks, and its edge is tucked down between hook and plate.

    uv run python cad/anchor.py      # writes exports/anchor.{stl,step,png}, preview.png, checks.json

Built as it hangs (basket axis = z, plate centred on +x, z = 0 at the plate's top edge) and printed the same
way up, standing on its bottom edge: every layer is the same curved strip, so nothing overhangs.
"""
import json
import math
import sys
from pathlib import Path

from build123d import Axis, Compound, Plane, Polyline, Pos, Rot, export_stl, extrude, make_face, revolve

from workshop.cad.checks import fits_bed, overhangs, probe
from workshop.cad.export import export
from workshop.cad.geometry import teardrop
from workshop.cad.preview import preview
from workshop.cad.printability import layers, mesh_check
from workshop.measure import dims

sys.path.insert(0, str(Path(__file__).parent))
import measurements as m  # noqa: E402

dim = dims(m)
OUT = Path(__file__).parents[1] / "exports"
# Bambu Lab P3C in PETG. No fit on this part depends on the printer: nothing mates with a printed size.
BED = (256, 256, 260)   # equipment/bambulab-p3c

R = dim("RIM_OD") / 2           # back of the plate, against the wall
T = dim("PLATE_THICKNESS")
F = R - T                       # front face, towards the plant
H = dim("PLATE_HEIGHT")
W = dim("PLATE_WIDTH")
deg = lambda s: math.degrees(s / R)      # arc length along the back -> angle about the basket's axis


def arc(cu, cz, r, a0, a1, n=10):
    return [(cu + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def ring(profile_uz, a0, a1):
    """Revolve a side profile given as (u = distance in from the plate's front face, z) between two angles."""
    face = make_face(Polyline(*[(F - u, 0, z) for u, z in profile_uz], close=True))
    return revolve(face, Axis.Z, a1 - a0).rotate(Axis.Z, a0)


# --- plate: revolved, then trimmed to a front outline with rounded top corners ----------------
plate = ring([(0, -H), (0, 0), (-T, 0), (-T, -H)], -deg(W / 2) - 1, deg(W / 2) + 1)
c = dim("PLATE_CORNER")
y0 = W / 2 - c
outline = ([(-W / 2, -H), (W / 2, -H)] + arc(y0, -c, c, 0, 90) + arc(-y0, -c, c, 90, 180))
# The trim is a straight prism along x, so its width is measured on the chord; at this radius the
# difference from the arc is under 0.1 mm.
# the trimming prism must start in front of the plate's curve at its ends (sag W²/8R ≈ 3.5 mm), or it shaves them
sag = F - math.sqrt(F**2 - (W / 2) ** 2)
plate &= extrude(Plane.YZ.offset(F - sag - 1) * make_face(Polyline(*outline, close=True)), amount=T + sag + 2)

# --- hooks: a J in side view. Pocket at the bottom, narrowed entrance, rounded top ---------------
P, E, TH = dim("HOOK_POCKET"), dim("HOOK_ENTRANCE"), dim("HOOK_THICKNESS")
zt = -dim("HOOK_TOP_BELOW_PLATE")
zb = -H + dim("HOOK_POCKET_FLOOR")
rt = (P + TH - E) / 2                    # radius of the rounded top, from the entrance lip to the front face
lip_rise = (P - E) / math.tan(math.radians(40))     # the lip leans in at 40° from vertical (prints unsupported)
hook_side = ([(-0.5, -H), (P + TH, -H)] + arc(E + rt, zt - rt, rt, 0, 180)
             + [(E, zt - rt - 0.01), (P, zt - rt - lip_rise)] + arc(P / 2, zb + P / 2, P / 2, 0, -180)
             + [(-0.5, zb + P / 2)])   # 0.5 into the plate, so the union is one solid
assert zt - rt - lip_rise > zb + P / 2 + 1, "no straight pocket left under the lip"
hw, ins = dim("HOOK_WIDTH"), dim("HOOK_INSET")
part = plate
for side in (1, -1):
    a_out, a_in = deg(W / 2 - ins), deg(W / 2 - ins - hw)
    part += ring(hook_side, *sorted((side * a_in, side * a_out)))

# --- cord holes: radial, with a 45° roof so they print without support. Cut last ---------------
d, s = dim("CORD_HOLE"), dim("CORD_HOLE_SPACING")
zh = -H / 2
for side in (1, -1):
    part -= teardrop(d, T + 4, "x", (R - T / 2, 0, zh)).rotate(Axis.Z, side * deg(s / 2))
assert s / 2 + d / 2 + 0.5 < W / 2 - ins - hw, "a cord hole runs into a hook"
assert len(part.solids()) == 1 and part.is_valid

# --- checks, as it hangs ------------------------------------------------------------------------
yh = W / 2 - ins - hw / 2                 # middle of a hook, along the wall
a = yh / R
at = lambda u, z: ((F - u) * math.cos(a), (F - u) * math.sin(a), z)
xh, ah = R - T / 2, math.radians(deg(s / 2))
empty = lambda p0, p1: probe(part, p0, p1) == 0.0
radial = lambda ang, z, r0: probe(part, (r0 * math.cos(ang), r0 * math.sin(ang), z), ((R + 1) * math.cos(ang), (R + 1) * math.sin(ang), z))
a_end = (W / 2 - 0.3) / R                 # 0.3 mm in from the plate's end
probes = {
    "plate at its very end, bottom edge (mm)": radial(a_end, -H + 0.5, F - 1),
    "plate at its very end, mid-height (mm)": radial(a_end, -H / 2, F - 1),
    "plate behind a hook's pocket (mm)": radial(a, (zb + zt) / 2, F - 0.05),
    "plate, through the wall at a cord hole's side (mm)": probe(part, (F - 1, 0, zh + d), (R + 1, 0, zh + d)),
    "plate above a cord hole (mm)": probe(part, *[(xh * math.cos(ah), xh * math.sin(ah), z)
                                                  for z in (zh + d / math.sqrt(2) + 0.01, 1)]),
    "hook, front to back at mid-pocket (mm)": probe(part, at(P + TH + 1, (zb + zt) / 2 - 1), at(P + 0.01, (zb + zt) / 2 - 1)),
    "floor under the pocket (mm)": probe(part, at(P / 2, zb + 0.01), at(P / 2, -H - 1)),
}
gaps = {"pocket (mm)": P, "entrance (mm)": E}
assert empty(at(0.05, zb + P / 2 + 0.5), at(P - 0.05, zb + P / 2 + 0.5)), "the pocket is not open"
assert empty(at(0.05, zt - rt), at(E - 0.05, zt - rt)), "the entrance is closed"
for k, v in probes.items():
    print(f"  {k}: {v:.2f}")
assert min(probes.values()) >= 1.6, "a wall under 1.6 mm (four lines)"

# --- print orientation: as it hangs, bottom edge on the bed --------------------------------------
part = Pos(0, 0, H) * part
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
export_stl(Compound(children=[Rot(0, 0, ang) * Pos(bb.center().X, bb.center().Y, -H) * part for ang in (0, 120, 240)]), trio)
preview(trio, OUT / "preview.png")
trio.unlink()

checks = {
    "probes_mm": {k: round(v, 2) for k, v in probes.items()},
    "gaps_mm": gaps,
    "overhangs_mm2": {k: round(v, 1) for k, v in oh.items()},
    "print_size_mm": [round(v, 1) for v in (bb.size.X, bb.size.Y, bb.size.Z)],
    "volume_cm3": round(part.volume / 1000, 2),
    "mesh": mesh,
    "layers": lay,
}
(OUT / "checks.json").write_text(json.dumps(checks, indent=2, default=str) + "\n")
print(f"  first layer: {lay['first_layer_connected_regions']} region(s), {lay['first_layer_material_area_mm2']:.0f} mm²; "
      f"islands in mid-air: {lay['new_islands_without_previous_layer_overlap']}; "
      f"outside the 45° envelope: {lay['max_area_outside_45deg_layer_envelope_mm2']} mm²")

# --- side cut through a hook, as it hangs, with the bag and cord drawn in (picture for the README) -----
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

fig, ax = plt.subplots(figsize=(5.2, 6))
ax.add_patch(Rectangle((2 * T, -40), 9, 45, color="#d9c39a", label="basket wall (thickness not to scale)"))
ax.add_patch(Polygon([(-u + T, z) for u, z in [(0, -H), (0, 0), (-T, 0), (-T, -H)]], color="#7d93b0", label="anchor (PETG)"))
ax.add_patch(Polygon([(T - u, z) for u, z in hook_side], color="#7d93b0"))
ax.add_patch(Rectangle((T, zh - d / 2), T, d, fill=False, ls="--", ec="#444", lw=0.8))
ax.text(-1.2, zh - 0.6, "cord hole\n(beside the hook)", fontsize=7, ha="right")
bx = T - (P + TH) - 0.9                                     # the bag: up the inside, over the hook, tucked into the pocket
bag = [(bx, -40), (bx, zt - rt)] + [(T - u, z) for u, z in arc(E + rt, zt - rt, rt + 0.6, 0, 180, 12)] + \
      [(T - E / 2 - 0.1, zt - rt - lip_rise), (T - P / 2, zb + P / 2 + 0.3)]
ax.plot(*zip(*bag), color="#2e7d32", lw=1.6, label="bag liner, edge tucked into the pocket")
ax.axhline(6, color="gray", ls=":", lw=1)
ax.text(-12, 6.4, "rim, about here", color="gray", fontsize=8)
ax.text(-12, -38, "inside (plant)", fontsize=8)
ax.text(2 * T + 1, -38, "wall", fontsize=8)
ax.set_xlim(-13, 16)
ax.set_ylim(-40, 9)
ax.set_aspect("equal")
ax.set_xlabel("mm")
ax.legend(loc="lower left", bbox_to_anchor=(0, 0.06), fontsize=7)
ax.set_title(f"Side cut through a hook: pocket {P:g} mm, entrance {E:g} mm", fontsize=9)
plt.tight_layout()
plt.savefig(OUT / "side_cut.png", dpi=130)
print(f"wrote {OUT / 'side_cut.png'}")
