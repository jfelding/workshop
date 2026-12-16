# P3C tool changer

## What is installed

Read from the printer's own status report on 2026-12-16 (`uv run workshop-print materials`), firmware
01.01.00.00. Not yet checked by eye; a photo of the open printer and the feeder goes in `reference/` as JPEG.
The report numbers tools and feeder slots from 0; Bambu Studio shows them from 1.

| Tool (report) | Nozzle | Hotend | Filament in it | Fed from |
|---|---|---|---|---|
| 0 | 0.4 mm | `HS01` (Studio: Standard), 350 °C limit | Elegoo PETG Pro, black, 8–12 mm³/s (the user; untagged, so the printer only shows generic PETG, `GFG99`) | feeder slot 0 |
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
