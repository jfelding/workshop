# P3C tool changer

## What is installed

Read from the printer's own status report on 2026-12-16 (`uv run workshop-print materials`), firmware
01.01.00.00. Not yet checked by eye; a photo of the open printer and the feeder goes in `reference/` as JPEG.
The report numbers tools and feeder slots from 0; Bambu Studio shows them from 1.

| Tool (report) | Nozzle | Hotend | Filament in it | Fed from |
|---|---|---|---|---|
| 0 | 0.4 mm | `HS01` (Studio: Standard), 350 °C limit | Elegoo PETG Pro, black, 8–12 mm³/s (the user, confirmed again 2026-12-19; untagged, so the printer only shows generic PETG, `GFG99`) | feeder slot 0 |
| 1 | 0.4 mm | `HS01` | Bambu PLA Matte, white (`GFA01`) | feeder slot 1 |
| 2 | 0.4 mm | `HS01` | Bambu PLA Basic, green `00AE42` (`GFA00`) | feeder slot 2 |
| 3 | 0.4 mm | `HS01` | Bambu PETG Basic, grey-blue `688197` (`GFG00`) | feeder slot 3 |
| 4 | 0.4 mm | `HS01` | Bambu PETG Basic, beige `DBC8B6` (`GFG00`) | feeder slot 4 |
| 5, 6 | not installed | | | feeder slots 5 and 6 report no filament |

So: the standard Combo, five 0.4 mm tools, two free rack positions, one AMS 3P feeder (id 33) with seven
slots and five spools. No 0.2, 0.6 or 0.8 mm nozzle, no High Flow hotend and no TPU tool. Every reported
nozzle wear value is 0.0. Spools change: trust `workshop-print materials`, not this table, and ask a person about an untagged spool.

Still to record by eye: build plates on hand, a dryer module, spare nozzles, accessories.

## How it works (from Bambu Studio's files and Bambu's announcement; not yet watched on our unit)

- One carriage, up to seven tools parked in a rack. A tool change is quoted at 3.4 s; a parked tool is
  kept warm so it prints again within about 6 s.
- Each tool keeps its filament loaded. A material change therefore costs a swap and a short prime, not
  the long purge a single-nozzle printer needs. That is what makes multi-material parts practical
  (`methods/multi-material-printing.md`).
- Filament is loaded to each tool by hand from the feeder. There is no automatic loading.
- Nozzle sizes can be mixed in one print. Bambu's guide is linked in `reference/`.

## Prime tower

The stock process keeps the tower on (60 mm wide). Each tool change primes 30 mm³ (Bambu PLA and PETG Basic)
or 45 mm³ (Generic PETG) into it, and the tower is printed on every layer up to the tallest object, in
whatever tool is active, so it stays level with the print. Sliced on 2026-12-17 (three toys, one plate,
0.20 mm Standard, 561 layers, Bambu Studio 02.09.02.65) **[C]**:

| Plan | Tool changes | Tower, stock | Tower, Filament-Saving mode | Time, stock |
|---|---|---|---|---|
| 5 filaments, PLA and PETG | 382 | 31 g of 147 (21 %) | 21 g, 8 min faster | 6 h 33 m |
| 3 PETG | 219 | 20 g (15 %) | 13 g | 6 h 13 m |
| 2 PLA | 166 | 10 g (8 %) | 6.5 g | 4 h 17 m |

- **Filament-Saving mode** (`prime_volume_mode = Saving`, "Filament-Saving Mode" in the process) cuts the
  tower by about a third. It is a change to the stock process: the person decides.
- **"No sparse layers"** (`wipe_tower_no_sparse_layers`) does not work on a full plate. The tower then grows
  only on layers with a tool change and falls behind the print. Bambu Studio (`Print.cpp`,
  `validate_compacted_wipe_tower_clearance`) then requires any object that rises more than
  `nozzle_height` (4 mm) above the tower to stand `extruder_clearance_max_radius` (92 mm) clear of it, and
  objects in the tower's Y band (±28 mm, the rod) to rise less than 26 mm above it. The slicer stops with
  "The relative position of the model and the prime tower does not meet the requirements". Five tower
  positions on a 256 mm plate all failed. It suits a few parts spread out, not a full plate.
- **The count of tools per layer drives the tower, not the count of colours.** Colour bands at the same
  heights on every part change once per layer for all of them. Giving the same parts one colour each
  instead raised the changes from 382 to 538 and the tower from 21 to 28 g.

## Tool assignments

As loaded on 2026-12-16 the machine already has what the first multi-material tests need: PLA in tools 1
and 2 (two colours, for lettering) and PETG in tools 0, 3 and 4 (a PETG support interface under PLA, or the
reverse). The point of a dedicated tool is that it never sees another material: no changeover time and no
contamination (a trace of PLA in a PETG nozzle weakens layers). Proposed: keep 1 and 2 for PLA and 3 and 4
for PETG; tool 0 is the one to repurpose. Owner to confirm.

## Calibration

The start routine in the stock preset runs, per job: plate detection, hotend type detection, bed
levelling, extrusion calibration, and a tool-offset calibration (so that what tool 2 prints lines up with
what tool 1 printed). Leave them on.

To measure rather than trust: the **two-tool part** in [`tests/`](tests/README.md) gives the real XY and Z
offset between two tools. Record the numbers here with the date and firmware.

## Filament routing

Feeder slot n feeds tool n (see the table). Re-check with `uv run workshop-print materials` after any
spool change.
