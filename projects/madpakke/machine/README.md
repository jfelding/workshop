# The machine

![Closed, exploded, slicing cheese, finished lunch](machine.png)

The current design, as a moving model. Everything here is checked as geometry only; nothing is built, and
sizes for bread, forces and crimping are assumptions until the rig has measured them.

482 × 245 × 213 mm with the crank. Holds 10 slices of rye (5 lunches). 18 crank turns, always the same
direction, end exactly where they began.

## How it works

1. The food boxes stand still in a row. A sprung tray carries the sandwich under them, out and back.
2. Under each box is a sliding floor with a knife behind it. The floor slides out, the slice drops, the floor
   slides home and closes the box.
3. One key travels with the tray through notches in all the floors, like a gear stick, so only the floor above the
   tray can be pulled.
4. A gear with teeth on half its rim drives slicing for half a turn and the tray for the other half. The idle
   one is locked.
5. The tray passes each box twice, so one bread stack gives both slices: rye, butter, cucumber, cheese,
   cucumber, butter, rye = 29.6 mm.
6. The pusher drives the sandwich into a curtain of madpapir. Toothed wheels crimp the sides; a jaw crimps and
   cuts the end and joins the next curtain.

## Not solved

- Butter may cling to the knife. The rig tries a wire instead.
- Greaseproof paper may not hold a dry crimp. Fallback: a strip of paper tape on the lower roll.
- Slices thicker than about 10 mm do not fit once stacked. Cucumber may shift on the way back.
- Not printable as drawn (`audit_print.py`): ten parts are longer than either printer's bed, and several sliding
  gaps are 0.1 to 0.2 mm where the workshop uses 0.25 per side.
- Not drawn: the trip for the jaw latch, the key hand-over from bread to jaw, tray stop, release springs, roll
  brakes and holders, knife guard, fasteners, bearings, seals.
- Pesto and other runny fillings need a different station.
- Crank force: about 30 N at the knob if a cut takes 60 N, which is a guess.

## Files

`motion.py` is the whole motion as a function of the crank. `parts.py` draws the solids with **CadQuery**, not
build123d like the rest of the workshop, so it runs in its own environment. Port it when it is redesigned.

```sh
./build.sh      # needs uv and node; runs every check, writes exports/machine-3d.html (open it) and machine.step
```
