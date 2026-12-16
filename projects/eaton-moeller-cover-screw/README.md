# Eaton / Klöckner-Moeller cover screw (8 × 55)

Owner: Jacob Felding. Started 2026-12-12.

![The screw, 11.6 × 56 mm](exports/preview.png)

A printable copy of the grey plastic captive screw that holds the lid on a Klöckner-Moeller (now Eaton)
insulated enclosure. It is sold as "8 × 55". The drive recess on mine was chewed out, and Eaton sells no
spare: the CI-K catalogue lists "captive cover screws" but no part number for them.

**Nothing on it was measured.** Every dimension is a pixel count on a photo, scaled to my rough reading of
56 mm long and a 9 mm thread, at about ±3 % (`cad/measurements.py` says how for each). The four thread gauges exist so that a 10-minute print
settles the one fit that matters before the screw is printed.

| | | | |
|---|---|---|---|
| <img src="images/side.jpg" width="200"> | <img src="images/head.jpg" width="200"> | <img src="images/tip.jpg" width="200"> | <img src="images/drive-end.jpg" width="200"> |
| The original | Head and collar | Thread and tip | The worn cross recess |

## How it works

The thread (about Ø9.05, minor Ø8.1, 1.72 mm pitch, five turns of a shallow rounded profile) is wider than
the shank (Ø7.5). You screw it through the lid once; after that it turns freely on its shank and cannot
fall out, and the thread engages a moulded thread in the box. So the thread has to fit both the lid hole and
the box, and the shank must stay thinner than the lid hole.

## Parts

| Picture | Part | File | How many | Notes |
|---|---|---|---|---|
| <img src="exports/screw.png" width="200"> | Screw | `exports/screw.stl` / `.step` | as needed | 11.6 × 56 mm. Thread modelled at Ø8.75 (9.05 estimated, less 0.3 clearance). Round shank instead of the original's flutes, for torsional strength. 6 mm hex socket (Allen key) instead of the original cross |
| <img src="exports/thread_gauges.png" width="200"> | Thread gauges | `exports/thread_gauges.stl` / `.step` | 1 set | Four short copies of the threaded end. The notches count the size: 1 = Ø8.35, 2 = Ø8.75 (the screw), 3 = Ø9.15, 4 = Ø9.55 |

## Printing

1. **Print the gauges first.** Try each in the lid hole and in the box. The right one goes in by hand
   without wobble and pulls snug. If it is not 2 notches, change `THREAD_CLEARANCE` in
   `cad/measurements.py` by the difference (1 notch: +0.4; 3 notches: −0.4; 4 notches: −0.8), run
   `./check.sh` and print the screw.
2. **Print the screw head down**, tip up, no supports. Use a 5 mm brim, because it is 56 mm tall on a
   12 mm foot.

Target printer: the **Neptune 3 Pro**, because it is the only one with measured PETG fits (the hex socket's
allowance comes from them). PETG with [`petg-pro-fast-0.4`](../../equipment/neptune-3-pro/profiles/petg-pro-fast-0.4/) (0.2 mm layers),
with **infill at 100 %**. The shank is only 7.5 mm across and twisting is what breaks a printed screw. PETG
over PLA because it is tougher and creeps less in a box that gets warm. Avoid any metal- or carbon-filled
filament: the enclosure is insulated, and the screw is part of that insulation.

## Build

```sh
uv run python cad/screw.py            # exports/screw.{stl,step,png}, exports/checks.json
uv run python cad/thread_gauges.py    # exports/thread_gauges.{stl,step,png}
./check.sh                            # everything, plus the pictures check
```

Checks (from `exports/checks.json`): 2.2 mm of head wall at the hex socket's corners, a watertight STL, and
no layer starting in mid-air. Nothing needs support, and almost nothing is bridged (0.3 mm²). The socket
ends in a 45° point instead of a flat roof. The thread's flanks are a cosine profile no steeper than 45°.
Under the thread's shoulder is a 45° cone where the original has a flat step; that step would face down
when printed.

### Why a hex socket, and why head down

A cross recess lets the driver cam out, and its thin arms chew up in printed plastic (the original's
already has). A 6 mm hex key does not cam out, centres itself and spreads the load over six flats far from
the centre. Opening onto the bed, its walls print as plain holes. The socket is modelled at 6.25 across flats
(PETG's measured 0.15 hole shrink plus 0.1 slip). If it is tight, tap the key in.

Head down gives the cleanest thread and needs no supports. Printed lying down or tilted, the screw would
be much stronger in twisting, but supports would scar the thread, the one surface that has to fit. A
plastic thread in a plastic boss strips long before a Ø7.5 PETG shank at 100 % infill twists off.

## What I would change

Measure it. Calipers along the screw set `OVERALL_L`, and every other dimension rescales from it; across the thread
crests checks the result (`inventory/to-measure.md`).
