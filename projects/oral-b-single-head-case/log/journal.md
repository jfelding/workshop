# Journal

## 2026-11-27 Project started

From the workshop repo's templates/project.

## 2026-11-27 Single case cut from oralbox2

Source: DrJones's oralbox2.stl and oralbox2-widetol.3mf from Printables, CC BY 4.0 (vendor/oralbox2/).
Read from the mesh: the halves lie open with the hinge along X at y = 0; the clip half has two clips centred at
y = −10.0 and −25.0 (lane pitch 15.0), the other half two pegs (footprint y 12.5–22.0, 16.5 mm tall) and vent
slots y 6.5–28.5. Both rims at z = 9.5; folding the original about that line overlaps 2.53 mm³ (knuckles only),
the smallest of a scan over z 4–12.
Built stepped: full width to a copied end wall at x 26–28, strips y −31.5…−16.5 and 10…25 removed after it.
Result 100.0 × 69.0 × 16.0 mm open, 14.5 cm³ (original 18.7), each half one watertight solid; folded overlap
2.53 mm³, unchanged. Widetol identical except the hinge. Mesh lesson: a cut placed exactly on an existing face
(the clip's end at x 26.5) left a zero-volume sliver in the union; cuts now sit 0.5 mm off any face.

## 2026-11-27 Hinge clearance from the original's comments

Gap between the halves near the hinge, from surface samples: normal 0.14 min / ~0.16–0.18 typical, widetol 0.21 /
~0.22–0.25 mm. Printables comments on model 272148: normal fine on Prusa MK3S (PLA+) and Mini (DrJones, 0.15 and
0.2 mm layers; first move takes some force); fused on an Ender with ecoPLA+, in PLA at 0.2 mm, and with a 0.6
nozzle. Widetol fine in PLA on Bambu P1S and P1P; Ender 3 PLA widetol had a quarter of the knuckles stuck but
worked. PETG reported fine on Prusa MK3S/MK4 and Bambu X1; Ender 3 Pro PETG snapped a few knuckles freeing them.

## 2026-11-27 Sliced single_case_widetol in PETG

Job `scratch/single-case-widetol-petg-20261127/`, profile `petg-smooth-pei-0.4-adaptive-purge` (smooth PEI + glue
haze, bed 85/80 °C, nozzle 240/235 °C, layer 1 at 0.95 flow, retract on every travel), OrcaSlicer 2.4.2, stock
speeds, 4 walls, 20 % infill, no supports, no brim. 80 layers to Z 16, 1 h 25 min, 17.6 g. G-code checked:
`M190 S85`, `G28`, `M420 S1`, `M109 S240`, then `M104 S235`/`M140 S80` at layer 2; purge X 65–165 at Y 69.4,
10 mm in front of the part; all extrusion inside X 65–165, Y 69–150; heaters and fan off at the end. File for the
SD card: `oralb_case_petg.gcode`. A test of the new PETG routine as well as of the hinge.

## 2026-12-19 The widetol case, printed in PETG on the Neptune: fits, snaps, too big

The owner's verdict on the print (photo in chat, 2026-12-06): the head fits well and the hinge and latch snap
well, but the case is far too large for travel. Next: a snug v2 printed on the P3C, cut down to the head's
measured size. The first version deliberately measured no head (it gives the head all the original's room), so
v2 needs three numbers from a head (inventory/to-measure.md).

## 2026-12-19 Snug v2 from photo estimates

No head to measure, and the owner asked to go on with estimates and accept a reprint. From the 2026-12-06 photo
(head lying in the printed case, axis about 20° off vertical), scaled by the case's 15 mm step between its narrow
and full outer wall (11.3 px/mm) and its 100 mm length (11.8 px/mm): head about 72 mm long, which agrees with the
72-73 mm resellers list; its disc's far edge about 2 mm from the end wall; bristle tips 7.6 mm short of the full
outer wall. The tube and its collar fill the narrow lane already (17.75 mm of floor, the neck held at y = -10 by
the clip), so the lane stays.

The cuts: 20 mm out of the length at x 64.2-84.2 (between the latch, 39.6-60.4, and the vent slots, 82-94; 20 is
two knuckle pitches, and both cut lines sit in the same knuckle phase on plain floor), 5 mm out of each half's
bristle step at |y| 20-25. Result 80 × 59 × 16 mm open (was 100 × 69 × 16), 11.6 cm³; closes with the original's
2.53 mm³ knuckle overlap; about 2 mm left past the head's end and 2.3 mm past the bristle tips. A non-square
outline (rounded to the head) would need the case rebuilt in CAD rather than cut from DrJones's mesh, and the hinge
and latch redesigned with it: not worth it before this one shows the head's real size.

## 2026-12-19 The snug case, printed on the P3C: perfectly good

Sliced with `workshop-print slice` and the `petg-basic-4wall-20-0.4` profile (Bambu's `0.20mm Standard @BBL P3C`
and `Bambu PETG Basic @BBL P3C`, with 4 walls and 20 % infill), Textured PEI, no supports, 14.2 g. Sent with
`workshop-print send` from feeder slot 3: 5 min 55 s of start routine, then 30 min 10 s of printing (the slicer said
29 min 22 s). The owner's verdict: "perfectly good", ready to publish. Photos
open on the plate and shut: `images/snug-open.jpg`, `images/snug-closed.jpg`. So the photo estimates of the head
held; they stay estimates until a head is measured.

## 2026-12-19 Submitted to MakerWorld

Published as a remix of DrJones's MakerWorld model 380416, licence CC BY, Global only (no China sync). Files: the
P3C PETG 3MF as print profile and `snug_case_widetol.stl` only; the tight-hinge `snug_case.stl` is left off on
purpose. Description is the owner's own (listing.md). In MakerWorld's review ("Verifying") at submission.
MakerWorld needs at least three real photos, and takes only a 3MF as the model file.

Live on MakerWorld the same day: https://makerworld.com/en/models/3857907-oral-b-single-brush-head-travel-case
(remix credit to DrJones shown, licence Creative Commons Attribution, one print profile, the owner's description).
