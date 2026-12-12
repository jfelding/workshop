# Eaton / Klöckner-Moeller cover screw (8 × 55)

Owner: Jacob Felding. Started 2026-12-12.

![The screw, 11.3 × 55 mm](exports/preview.png)

A printable copy of the grey plastic captive screw that holds the lid on a Klöckner-Moeller (now Eaton)
insulated enclosure. It is sold as "8 × 55". The drive recess on mine was chewed out, and Eaton sells no
spare: the CI-K catalogue lists "captive cover screws" but no part number for them.

**Nothing on it was measured.** Every dimension is estimated from photos, at about ±4 %
(`cad/measurements.py` says how for each). The four thread gauges exist so that a 10-minute print
settles the one fit that matters before the screw is printed.

| | | | |
|---|---|---|---|
| <img src="images/side.jpg" width="200"> | <img src="images/head.jpg" width="200"> | <img src="images/tip.jpg" width="200"> | <img src="images/drive-end.jpg" width="200"> |
| The original | Head and collar | Thread and tip | The worn cross recess |

## How it works

The thread (about Ø8.9, minor Ø8.0, 1.7 mm pitch, five turns of a shallow rounded profile) is wider than
the shank (Ø7.35). You screw it through the lid once; after that it turns freely on its shank and cannot
fall out, and the thread engages a moulded thread in the box. So the thread has to fit both the lid hole and
the box, and the shank must stay thinner than the lid hole.

## Parts

| Picture | Part | File | How many | Notes |
|---|---|---|---|---|
| <img src="exports/screw.png" width="200"> | Screw | `exports/screw.stl` / `.step` | as needed | 11.3 × 55 mm. Thread modelled at Ø8.6 (8.9 estimated, less 0.3 clearance). Round shank instead of the original's flutes, for torsional strength. Combination cross recess, 4 mm deep, for a PH2 or a flat blade |
| <img src="exports/thread_gauges.png" width="200"> | Thread gauges | `exports/thread_gauges.stl` / `.step` | 1 set | Four short copies of the threaded end. The notches count the size: 1 = Ø8.2, 2 = Ø8.6 (the screw), 3 = Ø9.0, 4 = Ø9.4 |

## Printing

1. **Print the gauges first.** Try each in the lid hole and in the box. The right one goes in by hand
   without wobble and pulls snug. If it is not 2 notches, change `THREAD_CLEARANCE` in
   `cad/measurements.py` by the difference (1 notch: +0.4; 3 notches: −0.4; 4 notches: −0.8), run
   `./check.sh` and print the screw.
2. **Print the screw head down**, tip up, no supports. Use a 5 mm brim, because it is 55 mm tall on an
   11 mm foot.

PETG with [`petg-pro-fast-0.4`](../../equipment/neptune-3-pro/profiles/petg-pro-fast-0.4/) (0.2 mm layers),
with **infill at 100 %**. The shank is only 7.35 mm across and twisting is what breaks a printed screw. PETG
over PLA because it is tougher and creeps less in a box that gets warm. Avoid any metal- or carbon-filled
filament: the enclosure is insulated, and the screw is part of that insulation.

## Build

```sh
uv run python cad/screw.py            # exports/screw.{stl,step,png}, exports/checks.json
uv run python cad/thread_gauges.py    # exports/thread_gauges.{stl,step,png}
./check.sh                            # everything, plus the pictures check
```

Checks (from `exports/checks.json`): 2.25 mm of head wall outside the cross arms, a 7.5 mm floor under the
recess, a watertight STL, and no layer starting in mid-air. The only flat overhang is the recess roof, a
1.7 mm bridge (20 mm²). The thread's flanks are a cosine profile no steeper than 45°. Under the thread's
shoulder is a 45° cone where the original has a flat step; that step would face down when printed.

## What I would change

Measure it. Calipers across the thread crests and along the screw (`inventory/to-measure.md`) replace
every estimate here with one number each.
