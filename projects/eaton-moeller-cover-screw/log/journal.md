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
