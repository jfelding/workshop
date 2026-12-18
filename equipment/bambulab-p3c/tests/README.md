# P3C characterisation

How the P3C earns its numbers in `materials/fits.md` and `workshop.fits`. Each test is a real part, where
possible **the same STL the Neptune printed**, with the stock profile `pla-basic-standard-0.4-stock`, so the
two printers can be compared directly. Slicer XY compensation stays 0. Each result is recorded in both files
together, with date, part and profile; photos go here as JPEG.

| Order | Test | What it establishes | State |
|---|---|---|---|
| 1 | Small vertical bores on a real part | hole shrink, `press`, `slip` and `running` fits | not started |
| 2 | Mating printed parts | printed-in-printed slide and pocket, repeatability between copies | not started |
| 3 | A part with nut pockets, M3 pilots and bosses | `nut_pocket`, `pilot`, thread engagement | not started |
| 4 | A flat sheet in a printed seat | `sheet_seat`, outer dimensional accuracy | not started |
| 5 | A two-material part (`methods/multi-material-printing.md`) | XY and Z offset between tools, material interface | not started |

## Results so far

No test in this plan has been printed yet. The first P3C numbers came from project parts in PETG instead
(2026-12-16 and 12-17): hole shrink 0.15, slot shrink 0.3, side-entry M4 nut slots, and outside diameters
that do not agree yet. They are in `materials/fits.md`, with the part, spool and profile behind each. PLA has
no P3C number.

No part is chosen yet. Take the next project part that has the feature; do not print a coupon when a real
part answers the question.

For each print, measure and record: the feature against the model (calipers, three readings), how the mating
part goes in (drops, needs a push, needs filing), and the real print time against the slicer's estimate.

## Results

None yet.
