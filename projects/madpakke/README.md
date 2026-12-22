# Madpakke: one crank, one wrapped lunch

Owner: Jacob. Started 2026-12-22.

![The assembled test rig, slide pulled 40 mm out](exports/preview.png)

The goal: load a pantry box with rye, butter, cucumber and cheese, turn one crank, and get a closed sandwich
wrapped in madpapir (greaseproof paper). It should be compact, live in the fridge between uses, and need no
other handling. The full design is in [`machine/`](machine/); it works as geometry only.

**Now:** a test rig, one station pulled by hand plus a pair of crimp jaws. It measures what the design assumed:
whether a slice of butter or cheese lands on the bread, how hard the cut pulls, and how hard madpapir must be
squeezed to stay shut. This step is done when every row in [`inventory/to-measure.md`](inventory/to-measure.md)
has a number. Then the machine is redesigned from those numbers.

It cuts with a **steel wire** instead of the machine's knife plate, because butter has far less surface to stick to.
That it works better is a hypothesis; the rig tests it.

## Parts of the rig

| Picture | Part | File | How many | Notes |
|---|---|---|---|---|
| <img src="exports/crimp_jaw.png" width="260"> | Crimp jaw | `exports/crimp_jaw.stl` | 2 | Stands on end. Print this first: 1 h 52 m, 19 g for both |
| <img src="exports/frame.png" width="260"> | Frame with food well | `exports/frame.stl` | 1 | Two 7.4 mm bridges underneath, no supports |
| <img src="exports/leg_left.png" width="260"> | Leg, left | `exports/leg_left.stl` | 1 | Flat on its outer face |
| <img src="exports/leg_right.png" width="260"> | Leg, right | `exports/leg_right.stl` | 1 | Flat on its outer face |
| <img src="exports/runner_left.png" width="260"> | Runner, left | `exports/runner_left.stl` | 1 | Slot up |
| <img src="exports/runner_right.png" width="260"> | Runner, right | `exports/runner_right.stl` | 1 | Slot up |
| <img src="exports/floor.png" width="260"> | Sliding floor | `exports/floor.stl` | 1 | Hook the luggage scale in the Ø8 hole |
| <img src="exports/cutter_cheese.png" width="260"> | Wire cutter, cheese 3 mm | `exports/cutter_cheese.stl` | 1 | Prints upside down |
| <img src="exports/cutter_butter.png" width="260"> | Wire cutter, butter 0.8 mm | `exports/cutter_butter.stl` | 1 | Prints upside down |
| <img src="exports/follower.png" width="260"> | Follower | `exports/follower.stl` | 1 | Fill with coins, weigh it |
| <img src="exports/tray.png" width="260"> | Bread tray | `exports/tray.stl` | 1 | Pack up with cardboard until the bread touches the floor |

Buy: thin steel cheese or guitar wire (0.6 mm or less, about 40 cm); M3 screws: 4 × M3x8 (floor),
4 × M3x10 (butter cutter) or 4 × M3x12 (cheese cutter), 4 × M3x16 (frame), 2 × M3x12 (stops),
2 × M3x10 with 7 mm washers (wire). Luggage scale and kitchen scale.

## Printing

Neptune 3 Pro, PLA, `pla-fast-0.4`, no supports, orientation as exported. All parts: about 21 h and 347 g
(OrcaSlicer estimate, six plates). The crimp jaws alone take under two hours.
The P3C has no measured fits yet, so `workshop.fits` refuses to size holes for it. To move the rig there,
measure its PLA fits, then change `PROCESS` and `BED` in `cad/rig.py`.

Printed PLA is not food safe. Throw the test food away.

## Assemble

1. Screw floor and one cutter onto the two runners.
2. Lay the wire in the slot across the front and along both sides, pull it tight, clamp it under the washers.
3. Slide the runners into the legs, screw on the frame, then add the two stop screws from outside.
To change cutter: take out the stop screws and pull the slide out.

## Use

1. **Crimp first.** Two strips of madpapir between the jaws on a kitchen scale. Press, read the kilos, lift the seam by
   one edge. The machine's jaw is 144 mm long, so it needs 2.4 times the force. The machine can give about 5 kg on this 60 mm jaw
   if the crank side has 60 N to spare and nothing is lost to friction; expect less.
2. **Cut.** Food cut to about 78 × 62 mm, fridge cold, follower on top. Pull with the luggage scale, read the peak.
3. **Look.** Did the slice land flat, stay when the floor slid back, and leave the wire clean? Ten in a row.

## Build

```sh
uv run python cad/rig.py    # writes exports/
./check.sh                  # every check
```
