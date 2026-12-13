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
