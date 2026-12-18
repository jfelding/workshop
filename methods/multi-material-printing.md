# Multi-material printing

How to design, export and slice a part that uses more than one material or nozzle, on the
[Bambu Lab P3C](../equipment/bambulab-p3c/) (a tool changer: each material sits in its own print head,
so changing material is a 3-second tool swap, not a purge).

**State, 2026-12-16: nothing on this page has been printed here.** The conventions are the plan; the
material behaviour is general FDM knowledge, tagged [U] (untested) as in `methods/lessons.md`. Replace each
[U] with a measured result and its date as the tests in `equipment/bambulab-p3c/tests/` run.

## What to use it for, in order of value

1. **Support interfaces.** The few layers of support that touch the part are printed in a material that does
   not bond to it; the rest of the support stays in the part's material. The underside then comes off clean
   and flat, where a same-material support leaves a rough face. This is the first thing to prove,
   because it changes what can be designed: overhangs and bridged ceilings stop being a cost.
2. **Functional lettering.** Part numbers, orientation arrows, scale marks and "this side up" printed into the
   surface in a contrasting colour. Readable where embossed text in one colour is not.
3. **Rigid plus flexible.** A hard body with a soft pad, grip or seal printed onto it.
4. **Mixed nozzle sizes.** A 0.2 mm nozzle for a fine face and a 0.6 mm for the bulk of the same part.
5. **Dedicated material tools.** Not a part feature but a habit: one tool per material, so no tool is ever
   purged from PETG to PLA.

## Material pairs

| Pair | Use | What to expect | State |
|---|---|---|---|
| PLA part, PETG interface (or the reverse) | Support interface | The two bond weakly, so the interface peels. Set the interface gap (top Z distance) to 0 and print 2 to 3 interface layers | [U] |
| PLA + PLA, two colours | Lettering, marks | Same material, bonds fully | [U] |
| PLA or PETG + TPU (a flexible filament) | Pads, grips | Bond strength depends on the pair; add a mechanical key (below) rather than trust adhesion | [U] |
| Same material, 0.2 + 0.6 mm nozzles | Fine detail on a fast body | Layer heights must be compatible; see Bambu's guide in `equipment/bambulab-p3c/reference/` | [U] |

Never run PETG and PLA through the same tool without a full purge: a trace of one weakens the other's
layers. That is the reason for dedicated tools (`equipment/bambulab-p3c/toolchanger.md`).

## CAD conventions

One part, several **bodies**, one file per body, all in the same coordinates.

1. **Model the whole part first, then split it.** Build the full solid, build the inlay (the letters, the pad),
   then `body = whole - inlay`. Never model two bodies separately and hope they meet: a 0.01 mm gap becomes a
   wall the slicer tries to print, and an overlap is assigned to whichever body the slicer lists last.
2. **Check the split.** `checks.overlap(body, inlay)` must be 0 mm³ and
   `volume(body) + volume(inlay)` must equal `volume(whole)`. Put both in `cad/checks.py`.
3. **Do not move a body before export.** Every body is exported in the part's print coordinates, so they
   line up when loaded together. Export with `workshop.cad.export` as usual; each body gets its picture.
4. **Name the material in the file name**: `<part>__<role>.stl`, with the role from the project's material table.

   ```
   exports/knob__body.stl      exports/knob__lettering.stl
   ```
5. **Declare the assignment once, in code**, next to the process:

   ```python
   PROCESS = process("bambulab-p3c", "pla", 0.4)
   MATERIALS = {            # role -> (filament preset, tool)
       "body":      ("Bambu PLA Basic @BBL P3C", 1),
       "lettering": ("Bambu PLA Basic @BBL P3C", 3),   # contrasting colour
   }
   ```

   The README's parts table repeats it, so the person loading spools reads the same thing the slicer was told.
6. **Supports are not bodies.** The slicer generates them; the interface material is a slicer setting
   (support interface filament), recorded in the profile directory, not in CAD.

### Design rules for the features

- **Lettering**: inlay depth 0.6 mm (three 0.2 mm layers, so the base colour does not show through) [U];
  stroke width at least two nozzle widths (0.8 mm on a 0.4 nozzle), which a sans-serif face of about 5 mm
  cap height gives [U]. Put lettering on the top face or the face on the plate; on a vertical wall every layer
  needs a tool change.
- **Rigid plus flexible**: give the soft body a key into the hard one (a dovetail or through-holes it flows
  into), sized with `workshop.fits` like any other fit, once measured.
- **Every tool change costs time and a little purge** on the prime tower (the sacrificial block where each
  nozzle primes after a swap). Keep the second material within as few layers as the feature allows.
- **Fits belong to a process.** A hole whose wall is PETG is a PETG hole. Tool-to-tool offset adds to the
  error of any fit that spans two bodies; it is unmeasured (test 5 in `equipment/bambulab-p3c/tests/`).

## Slicing

**Keeping the assignment through slicing from the command line is only half solved** (Bambu Studio
02.09.02.65):

- A one-pass job where two objects use two filaments crashes or fails to slice. An STL carries no material,
  so the assignment has to live in a 3MF (the project file format that holds several bodies, their
  filaments and settings together).
- A two-pass route sliced five filaments on 2026-12-17: slice with all filaments loaded and everything on
  filament 1, then edit the assignment into that job.3mf with `equipment/bambulab-p3c/colours.py` and slice
  it again. A fresh run on 2026-12-18 crashed in pass 2, so it is not reliable yet
  (`equipment/bambulab-p3c/automation.md`, "Multi-colour slicing from the command line").
  `workshop-print slice` itself handles one material; `workshop-print preview` counts tool changes and prime
  tower grams from the G-code of any job.

So a multi-material job is assembled in the Bambu Studio window:

1. Drag all of the part's body STLs in together and answer **yes** to "load as a single object with
   multiple parts". They keep their shared coordinates.
2. Assign a filament to each part from the project's material table.
3. Set the support interface filament, if used.
4. Save the project as `scratch/<job>/job.3mf`, slice, and check the preview layer by layer at the
   material boundaries and at the prime tower.
5. In the send dialog, map each filament to the tool that holds it.

Next to try: slicing that saved 3MF from the command line (the assignment is already in the file), and
writing the multi-body 3MF from CAD directly as the input to pass 1.

## Checklist before sending

- Every body listed, each with the intended filament.
- The loaded spools match (`uv run workshop-print materials`, and a look at the feeder).
- Prime tower on the plate, clear of the part.
- Time and grams per filament in `workshop-print preview` are plausible.
- A person sends and starts the job.
