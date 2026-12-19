# Journal

## 2026-12-19 Project started

From the workshop repo's templates/project.

## 2026-12-19 First design

The owner's brief: a minimal PETG interface between the basket, hanging cords and a bag liner, printed on the P3C,
nothing visible outside, no more measurements. Photos in images/. The calipers read the rim at just over 140 mm
outside (display not legible in the photo); recorded as 141 ± 2 and used only for the plate's curvature.

Anchor built and checked (exports/checks.json): plate 3.00 mm, cord bar 4.00, plate beside the slots 7.89,
under the lower slot 2.99, tongue 1.80. Overhang 0 mm², one first-layer region, no unsupported islands.
3.4 cm³. Not printed yet.

## 2026-12-19 Second design: horizontal plate, two holes, two J-hooks

The owner compared the first design with another agent's brief ("Twin Stitch": horizontal plate, two holes, two
downward pen clips, 0-0.2 mm gap) and asked for the best of both. Rebuilt as a 44 × 14 × 3 mm plate, two Ø3.5
holes 22 mm apart, two upward J-hooks (2.2 mm thick, 2 mm pocket, 1 mm entrance). Checks (exports/checks.json):
plate 3.00, above a hole 4.52, hook 2.19, floor under the pocket 2.50; pocket and entrance open. One first-layer
region, no islands in mid-air, nothing outside the 45° envelope in the mesh. overhangs() reports 9.2 mm² past 45°:
the holes' 45° roofs, tessellated on the boundary. 1.9 cm³. Not printed yet.

## 2026-12-19 Fix: plate ends were shaved to a 0.5 mm wedge

The owner spotted in Bambu Studio's preview that the hooks looked detached. The straight prism that trims the
plate's outline started 1 mm in front of the curve's middle, but the curve sags 3.5 mm forward at its ends, so
the prism shaved the plate's front off toward each end: 0.5 mm thick at the tip, and each hook joined the plate
through a sliver. The wall probes all sat near the middle and missed it. The prism now starts in front of the
sag, and three probes were added at the plate's end and behind a pocket: all 3.00 mm. 1.9 → 2.2 cm³.
Lesson for probes: probe a curved part at its extremes, not only at its features.
