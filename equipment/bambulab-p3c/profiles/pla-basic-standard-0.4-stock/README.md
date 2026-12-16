# Bambu PLA Basic, 0.20 mm Standard, 0.4 mm nozzle (stock)

Bambu Studio 02.09.02.65's own presets, flattened with `../../flatten.py` on 2026-12-16:
`Bambu Lab P3C 0.4 nozzle`, `0.20mm Standard @BBL P3C`, `Bambu PLA Basic @BBL P3C`. One change:
`curr_bed_type` is `Textured PEI Plate` (without it the slicer assumes the Cool Plate at 35 °C).

- 0.2 mm layers, 2 walls, 15 % infill, classic wall generator;
- 220 °C nozzle, 55 °C textured plate;
- outer walls 200 mm/s;
- XY hole and contour compensation 0, elephant-foot compensation 0.18 mm.

**Nothing has been printed with it yet.** It is the baseline for the characterisation prints in
`../../tests/`. Two walls and 15 % infill are Bambu's defaults for show parts; a functional-part profile
(more walls) is a copy of this one, once a print says what it needs.
