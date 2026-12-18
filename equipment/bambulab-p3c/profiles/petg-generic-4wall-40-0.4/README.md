# Generic PETG, 0.20 mm, 4 walls, 40 % infill, 0.4 mm nozzle

For clamped functional parts in the untagged black PETG (feeder slot 0, which the printer reports as
`GFG99`, Bambu Studio's "Generic PETG").

Bambu Studio 02.09.02.65's own presets, flattened with `../../flatten.py` on 2026-12-16:
`Bambu Lab P3C 0.4 nozzle`, `0.20mm Standard @BBL P3C`, `Generic PETG @BBL P3C`. Machine and process are
the same files as `pla-basic-standard-0.4-stock` (including `curr_bed_type` = `Textured PEI Plate`), with
two part settings changed:

| Setting | Stock | Here | Why |
|---|---|---|---|
| `wall_loops` | 2 | 4 | walls carry compression better than infill |
| `sparse_infill_density` | 15 % | 40 % | the same |

Speeds, temperatures, cooling and compensation are stock: 255 °C nozzle, 70 °C textured plate, at most
12 mm³/s, XY hole and contour compensation 0.

## The same settings as a preset in Bambu Studio

Saved in Bambu Studio on 2026-12-17 as the user process preset **`0.20mm Strong 4 walls 40% infill @BBL P3C`**:
the stock `0.20mm Standard @BBL P3C` with 4 walls and 40 % infill, so the process half of this profile. Pick it
in the process dropdown for a job prepared in the Studio window, instead of editing the Strength tab. It lives
in that Mac's Bambu Studio user presets, not in this repo; these files stay the source for `workshop-print slice`.

## Printed with it

All on Textured PEI, sliced from these files (filament preset Generic PETG) and sent from the Studio window,
2026-12-17, `projects/eaton-moeller-cover-screw`:

| Print | Spool | Job | Result |
|---|---|---|---|
| 1, one screw | untagged black PETG (Elegoo PETG Pro), slot 0 | 3.51 g, 280 layers, about 40 min | clean; calipered (`materials/fits.md`) |
| 2, four screws on one plate | the same black spool | 13.39 g, 281 layers, 1 h 13 min | thread walls ragged: with four screws the layers were long enough to run at 47 mm/s, dropping to 10 mm/s on every overhang. One screw per job (`methods/lessons.md`) |
| 3, one screw | Bambu PETG Basic, blue-grey, slot 3 | 3.56 g, 281 layers, 40 min | clean ridges; the 6.4 hex socket slightly loose on a 6 mm key |

Print 3 ran Generic PETG settings on a PETG Basic spool and printed well. The PETG Basic preset would slow
this screw to about 54 min (walls down to 10 mm/s, less fan; `petg-basic-4wall-20-0.4`); it was not printed
that way, so there is no comparison.

It was first sliced for a clamped monitor-mount spacer (1 h 12 min, 40.2 g), but that spacer was printed
in Bambu PETG Basic from the Studio window instead. The black spool it was made for is Elegoo PETG Pro,
which Elegoo rates at 8–12 mm³/s; the stock 12 here is at the top of that.
