# Eaton / Klöckner-Moeller cover screw (8 × 55)

Owner: Jacob Felding. Started 2026-12-12.

![The screw, 12 × 56 mm](exports/preview.png)

A printable copy of the grey plastic captive screw that holds the lid on a Klöckner-Moeller (now Eaton)
insulated enclosure. It is sold as "8 × 55". The drive recess on mine was chewed out, and Eaton sells no
spare: the CI-K catalogue lists "captive cover screws" but no part number for them.

Length, head and thread diameters are caliper readings off the original (2026-12-17). The thread's pitch
and shape, the tip cone, the shank and the collar are read off a photo of the original beside the first
print, at about ±3 % (`cad/measurements.py` says which is which).

**Status (2026-12-25): works perfectly.** Printed in PETG and fitted in the real box, where the screws do
their job (photos from 2026-12-24).

![Printed screws (blue-grey) holding the lid of the real box](images/fitted-in-box.jpg)

| | |
|---|---|
| <img src="images/fitted-close-up.jpg" width="300"> | <img src="images/box-threads.jpg" width="300"> |
| A printed screw going in, below a chewed-out original | The box's moulded threads that the screw mates with |

| | |
|---|---|
| <img src="images/print-3-beside-original.jpg" width="200"> | <img src="images/print-3-thread.jpg" width="200"> |
| Print 3 (blue-grey PETG) beside the original | Thread and tip, close up |

<img src="images/print-1-beside-original.jpg" width="300">

The first print (black) beside the original. Its thread came out 0.55 mm thin with three turns where the
original has four and a half, because the tip cone was too long. The model has since been corrected.

| | | | |
|---|---|---|---|
| <img src="images/side.jpg" width="200"> | <img src="images/head.jpg" width="200"> | <img src="images/tip.jpg" width="200"> | <img src="images/drive-end.jpg" width="200"> |
| The original | Head and collar | Thread and tip | The worn cross recess |

## How it works

The thread (Ø9.45 over the crests, about Ø8.4 in the grooves, 1.75 mm pitch, four and a half turns of a fat
rounded ridge) is wider than the shank (Ø7.25). You screw it through the lid once; after that it turns freely on its shank and cannot
fall out, and the thread engages a moulded thread in the box. So the thread has to fit both the lid hole and
the box, and the shank must stay thinner than the lid hole.

## Parts

| Picture | Part | File | How many | Notes |
|---|---|---|---|---|
| <img src="exports/screw.png" width="200"> | Screw | `exports/screw.stl` / `.step` | as needed | 12 × 56 mm. Thread modelled at Ø9.40 to print at about Ø9.25 (the original's 9.45 less 0.2 clearance; the first print's crests came out 0.15 under the model). Round shank instead of the original's flutes, for torsional strength. 6 mm hex socket (Allen key) instead of the original cross, 6.3 across flats as modelled (6.4 printed slightly loose on the key) |
| <img src="exports/thread_gauges.png" width="200"> | Thread gauges | `exports/thread_gauges.stl` / `.step` | 1 set | Four short copies of the threaded end. The notches count the size: 1 = Ø9.0, 2 = Ø9.4 (the screw), 3 = Ø9.8, 4 = Ø10.2 as modelled. Hex sockets in the discs, 6.1 / 6.2 / 6.3 / 6.4 in the same order |

## Printing

On the **Bambu Lab P3C**, in PETG, with [`petg-generic-4wall-40-0.4`](../../equipment/bambulab-p3c/profiles/petg-generic-4wall-40-0.4/)
(0.2 mm layers, 4 walls, 40 % infill, 5 mm brim, no supports). Either loaded PETG will do; pick the
filament preset that matches the spool.

1. **The gauges are optional.** The screw is sized from the original and from what the first print lost, so
   print it directly. If it binds or rattles in the box, the gauges bracket the thread in one print: the right one
   goes in by hand without wobble and pulls snug. If it is not 2 notches, change `THREAD_CLEARANCE` in
   `cad/measurements.py` by the difference (1 notch: +0.4; 3 notches: −0.4; 4 notches: −0.8). If the 6 mm
   key is tight or sloppy in the socket, change `HEX_KEY_CLEARANCE`. Run `./check.sh` and reprint.
2. **Print the screw head down**, tip up, with the brim: it is 56 mm tall on a 12 mm foot.

**Why PETG.** It is tougher than PLA and creeps less in a box that gets warm, and it is loaded. PC or
nylon would be tougher still, but neither is in the printer, and nylon needs drying. Avoid any metal- or
carbon-filled filament: the enclosure is insulated, and the screw is part of that insulation.

**Why 4 walls are enough.** Twisting stress is highest at the surface. On the Ø7.3 shank, 4 walls (about
1.8 mm) carry over 90 % of what a solid shank would; the head and thread are all wall anyway.

## Build

```sh
uv run python cad/screw.py            # exports/screw.{stl,step,png}, exports/checks.json
uv run python cad/thread_gauges.py    # exports/thread_gauges.{stl,step,png}
./check.sh                            # everything, plus the pictures check
```

Checks (from `exports/checks.json`): 2.3 mm of head wall at the hex socket's corners, a watertight STL, and
no layer starting in mid-air. Nothing needs support, and almost nothing is bridged (0.3 mm²). The socket
ends in a 45° point instead of a flat roof. The thread's flanks are straight, at 45° (the original's are a little steeper).
Under the thread's shoulder is a 45° cone where the original has a flat step; that step would face down
when printed.

### Why a hex socket, and why head down

A cross recess lets the driver cam out, and its thin arms chew up in printed plastic (the original's
already has). A 6 mm hex key does not cam out, centres itself and spreads the load over six flats far from
the centre. Opening onto the bed, its walls print as plain holes. The socket is modelled at 6.3 across flats: the 6 mm key, no added clearance (0.1 printed slightly loose), and the 0.3 the P3C prints straight-sided
openings under in PETG (`workshop.fits.slot_for`; first numbers, one part, 2026-12-17). The gauges are optional now:
print them only if the first screw does not fit.

Head down gives the cleanest thread and needs no supports, so the P3C's second material has nothing to
do. Lying down, the layers would run along the screw and it would be much stronger in twisting. With a PLA
support interface under PETG (a pair that peels apart; `methods/multi-material-printing.md`) the supports
would come off cleanly. But they would still sit on the underside of the thread, the one surface that has
to fit, and that interface is untested on the P3C. A plastic thread in a plastic boss strips long before a
Ø7.5 PETG shank twists off, so the strength is not needed.

## What I would change

Nothing it needs: it works. A few dimensions are still read off a photo (`inventory/to-measure.md`).
