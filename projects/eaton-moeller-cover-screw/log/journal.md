# Journal

## 2026-12-12 Project started

From the workshop repo's templates/project.

## 2026-12-12 First design from photos

Five photos: four of my screw on the tablecloth, plus an eBay listing photo of the same part beside a cloth
tape in cm. Eaton publishes no drawing (searched Eaton catalogues, dealers and eBay). The CI-K catalogue
(CA08103002Z-EN p. 20/92) confirms captive cover screws but lists no spare.

Two independent reads of the side photo, one by hand on a grid overlay and one by a subagent, agreed within
2–3 % on every ratio: thread 522/523 px, pitch 97/100 px, length 3250/3230 px. They differed only in
scale. I had taken the head as Ø12.0 off the tape. The subagent took L = 55 and showed the tape reads long
by 3–6 %. Went with L = 55 (see decisions).

OCCT returned an empty `tooth & envelope` without an error for the Ø9.4 gauge, when the helix started exactly
one pitch below the shoulder. Starting it 1.37 pitches below fixed it. `threaded_end` now retries other
offsets and raises if the thread is ever missing. The gauge picture showed it; the volume alone would not
have.

## 2026-12-12 Rescaled to 56 mm

Owner: "it may be closer to 9 mm and 56 mm, not sure". Overall / thread major is 6.2 on the side photo, and
56 / 9 = 6.2, so the two readings agree with each other and with the photo. Rescaled by 56/55 (+1.8 %).
`measurements.py` now stores the pixel counts and derives mm from `OVERALL_L`. Thread estimate 9.05
(modelled 8.75); gauges 8.35 / 8.75 / 9.15 / 9.55.

## 2026-12-13 Hex socket instead of the cross

The owner does not need the original drive. Compared orientations and drives for printing. Head-down
stays: it gives the best thread and needs no support. Lying or tilted is stronger in twisting but puts
support scars on the thread. Chose a 6 mm hex socket, modelled 6.25 AF (PETG hole shrink 0.15 + 0.1), with
flats 6 mm deep and a 45° pointed roof. Bridged area went from 21 to 0.3 mm². The worst layer overhang
outside the 45° rule went from 15.8 to 0.1 mm². Head wall at the corners is 2.2 mm. A sharp cone apex
tessellated into a degenerate triangle (mesh_check caught it), so the point is blunted to Ø0.6.

## 2026-12-16 Moved to the P3C

The owner: print on the P3C, not the Neptune; PETG works well there. Rebased onto main, which made the P3C
the primary printer. `workshop.fits` has no P3C PETG numbers (`process()` raises `Uncharacterised`), so the
hex socket no longer takes the Neptune's 0.15 hole shrink: it is 6.2 AF provisional, and the thread gauges now
carry 6.1 / 6.2 / 6.3 / 6.4 sockets (disc raised to 5 mm; 2.05 mm of neck wall beside the largest
socket's point). The gauge print is also the P3C's first PETG fit measurement. Profile
`petg-generic-4wall-40-0.4` instead of 100 % infill: 4 walls carry over 90 % of a solid shank's torsion.
Reconsidered a lying print with a PLA support interface; stayed head-down. Bambu Studio is not installed on
this Mac, so nothing was sliced.

## 2026-12-17 — Sized from the P3C's first PETG numbers; gauges become a fallback

The owner calipered a PETG part just printed on the P3C (enrolment-rig LED board carrier): Ø14.00 bore 13.85,
10.00 × 16.00 window 9.7 × 15.7, Ø6.00 boss 5.7. Now in `workshop.fits` (`bambulab-p3c`, `petg`, 0.4). `screw.py`
takes its allowances from there: socket 6.4 modelled (6.0 key + 0.1 + 0.3), thread Ø9.05 modelled to print about
Ø8.75. Head wall at the hex corners 2.08 mm. The boss reading is one small boss; the screw's own thread crest
is the check. Gauges re-exported (they follow the screw's thread) but need not be printed first.

## 2026-12-17 — First screw sent to the P3C

Owner asked for the print and said the plate was clear; live camera agreed. Sent `scratch/screw-20261217-093315/job.3mf`
through Bambu Studio (Open Project; 4 walls / 40 % flagged as changed; re-slice 33 min 8 s model + 7 min 14 s
prepare, 3.51 g, 280 layers) to slot 0, untagged black PETG, Textured PEI. Auto Bed Leveling and Flow Dynamics
Calibration left Off as the dialog showed. Layer 1 printing with no alert at 09:47; finish estimated 10:25.
Why 40 min for 3.5 g: the thin shaft's layers hit Generic PETG's layer-cooling slowdown (12 s target, 20 mm/s
floor), about 7 s a layer. Several copies on one plate would cost little extra time.
`workshop-print watch` misfired twice on the way: it returned 0 on the first report after Send, which still carried
the previous job's layer (40) at stage -1, and it returned 1 on an SSL handshake timeout. Neither was the printer.
Next: owner calipers the thread crest (target about Ø8.75), tries the 6 mm key and the enclosure.

## 2026-12-17 — Print 1 against the original

The owner calipered both and photographed them side by side (`images/print-1-beside-original.jpg`).

| | Modelled | Print 1 | Original |
|---|---|---|---|
| Overall length | 56.00 | 55.95 | 56.15 |
| Head Ø | 11.55 | 11.50 | 11.95 |
| Head height | 10.68 | 10.60 | 10.00 |
| Thread crests Ø | 9.05 | 8.90 | 9.45 |
| Groove bottom Ø (jaws tilted along the helix) | 8.13 | 8.15 | 8.60 |

The side-photo scale had every diameter 3-4 % small and the head 0.7 too tall. The P3C lost 0.05 on the head,
0.15 on the crests and nothing in the grooves or in height: not the 0.3 that `workshop.fits` carries for outside
features from one small boss.

A subagent traced both silhouettes in the photo (GrabCut, edge column per row, each screw scaled from its own
caliper values, the axial scale calibrated on the print's layer lines). Original: pitch 1.80 ± 0.06, single start,
right-hand, about 4.4 turns over 8.4 mm; groove bottom Ø8.4 (silhouette depth 0.53); ridge about 60 % of the pitch
at half depth with a round top; plain tip cone 3.95 long, 14.3° half-angle, Ø6.0 at the face and Ø8.0 at its base,
below the grooves; flat shoulder 12.2 from the tip; shank Ø7.25 over the lands, fluted (probably four flutes);
collar 3.7 tall, a cone from Ø7.7 to Ø8.5; three recessed ejector marks. Print 1 had three full turns because its
18° cone ran out to the crest diameter, 5.7 mm from the tip.

Model changed to match (`measurements.py`, `threaded_end.py`): trapezoid tooth with 45° flanks, short cone with a
half-turn run-in, tapered collar, tip edge chamfer. Modelled thread Ø9.40 / 8.20, shank Ø7.35. Checks: head wall at
the hex corners 2.28 mm, no layer starting in mid-air, 0.12 mm² outside the 45° layer envelope. The socket's point
now ends 1.3 mm under the shorter head's top face (was 2.0); the collar above it is solid. Not reprinted yet.

Later the same day the owner calipered the threaded zone on the original: 8.00 mm (the photo said 8.4 ± 0.25).
The crests' share of that zone gives a pitch of 1.73, against 1.80 from the photo's scale; set to 1.75 ± 0.05.
The shoulder moves to z = 44.2 (tip cone 3.95 + zone 8.00). Also rechecked the helix against the photo: left
and right crests are offset by half a pitch on both screws, so single start and the same slope on both.

Owner: go with the most likely values and print four. Sliced `scratch/screw-x4-20261217-113431/job.3mf` (four
copies of `screw.stl` on a 30 mm grid, `petg-generic-4wall-40-0.4`): 1 h 05 min, 13.39 g, 281 layers. Not sent:
the owner sends it through the Claude app by computer use, from the `HANDOVER.md` in the job directory. Printer
read FINISH; slot 0 still the untagged black PETG.
