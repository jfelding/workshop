# Decisions

## In force

| Date | Decision |
|---|---|
| 2026-12-12 | Scale is now overall 56 mm, from the owner's rough reading ("closer to 9 mm and 56 mm"). It matches the photo's ratio (56 / 9 = 6.2) and the corrected tape. Supersedes 55 mm, below. `measurements.py` now holds pixel counts and one scale length |
| 2026-12-12 | Estimate every dimension from photos instead of leaving it `None`. The owner asked for a first print without measuring. Scale: overall length 55 mm (58.7 px/mm on the side photo), because it also puts the minor diameter at 8.0 and so matches both halves of the seller's "8 × 55". The eBay tape gives 55–57 after correcting for the axis sitting 6 mm above the tape. An earlier read of Ø12 for the head off the tape, uncorrected, was 5 % large |
| 2026-12-12 | Thread modelled 0.3 mm under the estimate on the diameter (`THREAD_CLEARANCE`). There is no measured external-thread fit, so four gauges (now Ø8.35–9.55) test it before the screw is printed |
| 2026-12-12 | Round shank, not fluted. On a moulding the flutes keep walls even; on a print they would cost torsional strength |
| 2026-12-13 | 6 mm hex socket replaces the cross recess (owner: the original drive is not needed). No cam-out, and it prints head-down with a 45° pointed roof, so nothing is bridged. 6.25 AF = 6 + PETG hole shrink 0.15 + 0.1 slip. Supersedes the 2026-12-12 combination cross |
| 2026-12-16 | Print on the P3C, not the Neptune (owner: PETG works well on it, and it is the better printer). PETG (tough, low creep, loaded); PC or nylon are not loaded. Profile `petg-generic-4wall-40-0.4`: 4 walls give over 90 % of a solid shank's torsional strength, so no 100 %-infill profile |
| 2026-12-16 | No P3C PETG fits exist, so the hex socket is 6.2 AF provisional and the thread gauges carry 6.1-6.4 sockets to pick from. Supersedes 6.25 from the Neptune's hole shrink |
| 2026-12-16 | Still head-down, no supports, single material. A lying print with a PLA support interface would peel clean, but still sits on the thread's underside and is untested on the P3C |
| 2026-12-13 | Stay head-down. Lying or tilted would be stronger in twisting, but supports would scar the thread, and the thread strips before the shank twists off |
| 2026-12-12 | Print head down with a 45° cone under the thread's shoulder instead of the original's flat step, so nothing needs support |
| 2026-12-12 | The eBay listing photo with the tape stays out of git: it is the seller's picture |
