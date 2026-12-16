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

**Nothing has been printed with it yet.** It was sliced for a clamped monitor-mount spacer (1 h 12 min, 40.2 g), but
that spacer was printed in Bambu PETG Basic from the Studio window instead. The black spool it was made
for is Elegoo PETG Pro, which Elegoo rates at 8–12 mm³/s; the stock 12 here is at the top of that.
