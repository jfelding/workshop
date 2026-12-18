# Bambu PETG Basic, 0.20 mm, 4 walls, 20 % infill, 0.4 mm nozzle

For clamped functional parts in Bambu PETG Basic. These are the settings the first clamped monitor-mount spacer
was printed with on 2026-12-16 (set by hand in Bambu Studio's window; this directory is the same thing for
`workshop-print slice`). That spacer printed well.

Bambu Studio 02.09.02.65's own presets, flattened with `../../flatten.py` on 2026-12-16:
`Bambu Lab P3C 0.4 nozzle`, `0.20mm Standard @BBL P3C`, `Bambu PETG Basic @BBL P3C`, with two part settings
changed:

| Setting | Stock | Here | Why |
|---|---|---|---|
| `wall_loops` | 2 | 4 | walls carry clamping and compression better than infill |
| `sparse_infill_density` | 15 % | 20 % | enough under 4 walls; 40 % was tried in slicing only and dropped |

`curr_bed_type` is set to `Textured PEI Plate` in `process.json`: without it the command line assumes the
Cool Plate and refuses PETG. Speeds, temperatures, cooling and compensation are stock.

**Small parts run much slower with this filament preset** (slicer observation, 2026-12-18). Both PETG presets
hold a short layer to 12 s, but Bambu PETG Basic lets the walls drop to 10 mm/s where Generic PETG stops at
20 mm/s, and it cools with the fan at 20–60 % against 40–90 %. The Eaton-type cover screw (Ø11.5 × 56 mm)
slices to 54 min here against 33 min with `petg-generic-4wall-20-0.4`, at the same 4 walls and 20 %. That
screw printed well in PETG Basic with the Generic settings (`petg-generic-4wall-40-0.4`, print 3); whether
the slower preset prints such parts better is untested.
