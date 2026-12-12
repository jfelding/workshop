# Decisions

## In force

| Date | Decision |
|---|---|
| 2026-12-12 | Scale is now overall 56 mm, from the owner's rough reading ("closer to 9 mm and 56 mm"). It matches the photo's ratio (56 / 9 = 6.2) and the corrected tape. Supersedes 55 mm, below. `measurements.py` now holds pixel counts and one scale length |
| 2026-12-12 | Estimate every dimension from photos instead of leaving it `None`. The owner asked for a first print without measuring. Scale: overall length 55 mm (58.7 px/mm on the side photo), because it also puts the minor diameter at 8.0 and so matches both halves of the seller's "8 × 55". The eBay tape gives 55–57 after correcting for the axis sitting 6 mm above the tape. An earlier read of Ø12 for the head off the tape, uncorrected, was 5 % large |
| 2026-12-12 | Thread modelled 0.3 mm under the estimate on the diameter (`THREAD_CLEARANCE`). There is no measured external-thread fit, so four gauges (now Ø8.35–9.55) test it before the screw is printed |
| 2026-12-12 | Round shank, not fluted. On a moulding the flutes keep walls even; on a print they would cost torsional strength |
| 2026-12-12 | Combination cross recess 4 mm deep (PH2 cone plus 1.7 mm slots), wider than the original's 1.5 mm arms. Printed plastic strips easily, and the original already has |
| 2026-12-12 | Print head down with a 45° cone under the thread's shoulder instead of the original's flat step, so nothing needs support |
| 2026-12-12 | The eBay listing photo with the tape stays out of git: it is the seller's picture |
