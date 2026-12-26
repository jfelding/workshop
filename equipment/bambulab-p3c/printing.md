# Printing on the P3C: from CAD to a measured part

There are two ways to print. **Most people want the first.**

- **Bambu Studio alone** (the next section): the ordinary way, in Bambu's own program, on any computer.
- **`workshop-print`** (sections 1 to 5): the command-line route for parts designed in this repo, where the
  sliced job is kept as a record and an agent can prepare it. Written and tried on a Mac only.

## The simple way: Bambu Studio alone

Bambu Studio is Bambu Lab's own slicer (the program that turns a model into printer instructions) and it
also sends the job and shows the camera. Bambu publishes it for Windows, macOS and Linux. Here it has been
used on a Mac only (2026-12-16); on Windows and Linux the steps below are untried, so write down what differs.

1. Install **Bambu Studio 02.09.02 or newer**. Older versions do not know the P3C.
2. Connect to the printer with its access code; no Bambu account is needed, because the printer is in LAN-only mode
   ([`setup.md`](setup.md), "Connecting to the printer"). The code is on the printer's screen, on the LAN-only mode
   page: read it, do not touch the switch or regenerate the code.
   - **On the printer's network:** the printer appears in Studio's printer list by itself; click it and enter
     the code. On a Mac, allow Bambu Studio's request to find devices on the local network.
   - **Elsewhere:** connect the VPN that reaches the printer's network, then add the printer in Studio by IP
     address and access code (untested).
3. Pick the presets: printer `Bambu Lab P3C 0.4 nozzle`, process `0.20mm Standard @BBL P3C`, and the filament
   that is loaded, e.g. `Bambu PLA Basic @BBL P3C`. The plate is `Textured PEI Plate`, the only one owned; the
   default is the Cool Plate, which is wrong (pitfall 1).
4. Add the model (STL, STEP or 3MF) and slice the plate. Check time, grams and the first layer in the preview.
   Stock is 2 walls and 15 % infill, which suits covers; a part that carries load needs more (section 3).
5. Check that the filament you sliced for is loaded, and that the plate sits flat against the rear pins.
6. *Print plate*, choose the printer, map each filament to the feeder slot it is in, send. Or, without the
   window: `uv run workshop-print send --map <slots>` (`automation.md`, "Sending from code").
7. Watch the first layer in the camera. For several minutes after sending, the printer homes, checks the
   plate and heats; it has not started until the first layer goes down (pitfall 8).

The rules in the [README](README.md) apply to this route too: leave a running print alone, and never switch
off the printer's own checks.

## 1. Export from CAD

As for any part (`methods/cad-in-code.md`): `workshop.cad.export` writes the STL, STEP and picture. Name the
process once in the part's script:

```python
PROCESS = process("bambulab-p3c", "pla", 0.4)   # raises Uncharacterised until measured
BED = (256, 256, 260)
```

For a part in more than one material, see `methods/multi-material-printing.md`.

## 2. Slice

A **new job directory** for every job, in the project's git-ignored `scratch/`. `workshop-print` makes it,
copies the profile into it and refuses to reuse one: the directory is the record of what was sliced.

```sh
uv run workshop-print slice exports/part.stl --profile pla-basic-standard-0.4-stock
```

It runs Bambu Studio's command line with `--arrange 1 --orient 0 --ensure-on-bed` and writes `job.3mf`
(the sliced project), `plate_1.gcode`, `result.json` and `slice.log`. The part keeps the orientation it
was exported in. Verified 2026-12-16 on single-material jobs; a job that uses two filaments crashes the
command line ([`automation.md`](automation.md)), so slice those in the Bambu Studio window.

## 3. Preview

```sh
uv run workshop-print preview            # the newest job under scratch/, or name one
```

Check before anything is sent:

- time and grams are plausible (the slicer's own estimate; not yet compared with a real print);
- layer count × layer height equals the part's height;
- every object is listed;
- nozzle and bed targets match the material (PLA Basic: 220 °C, textured plate 55 °C);
- no warning line;
- **walls and infill match the part's job.** If the part carries load (holds something up, is clamped by
  screws, flexes, or sits in a load path), use the walls and infill its project README names under
  *Printing*. Stock is 2 walls and 15 % infill, which is for covers. Walls carry clamping and compression, so
  cut infill before walls. If the README names nothing and the part is not decorative, ask.

Then open `job.3mf` in Bambu Studio and look at the sliced plate: first layer, seams, supports, and where the
prime tower (the small sacrificial block a multi-tool job prints to prime each nozzle) stands.

## 4. Send and start

**Assume the printer changed since the last job.** Someone may have swapped a spool or the plate. A slot
number in a doc, a log or an earlier session is history, not the current state.

1. `uv run workshop-print status` says IDLE or FINISH.
2. `uv run workshop-print materials`, read now:
   - the job's filament is in a tool, and the job is mapped to that slot;
   - the spool holds more than the job's grams. An untagged spool shows `None % left`: ask;
   - **an untagged spool is whatever someone typed at the screen**, and a swap does not change it. Ask the
     person what is on that slot. Bambu's own spools carry a tag the feeder reads, so those are reliable.
3. The plate is the Textured PEI one: it is the only plate the workshop has (the owner, 2026-12-16), so do
   not ask. The printer does not report the plate; if another is ever bought, ask again from then on.
4. **Do not ask whether the plate is empty or seated, and do not look on the camera** (the owner, 2026-12-25). The
   start routine checks both itself: foreign objects on the bed (stage 74) and plate alignment (pitfall 8), and it
   stops the job if something is wrong. The camera cannot settle it anyway: with the light off and the bed down
   the picture is too dark. `workshop-print watch` reports a stop. This is one more reason never to switch
   those checks off. It holds for the P3C only: the Neptune has no such check, so there a person confirms the bed.
5. `uv run workshop-print open` starts Bambu Studio with the job. If Studio is already running, it prints the
   path to open with *File → Open Project*; close any project that is open first, without saving.
6. On the Strength tab, walls and infill read as the job's, flagged as changed, and the process preset's
   name starts with `*`. If they read as stock (2 walls, 15 %), stop: see pitfall 7.
7. *Print plate* stays grey until Studio has sliced the plate itself. Slice it with no setting changed; time,
   grams and layers must match `workshop-print preview`.
8. *Print plate*, choose the printer, map each filament to its feeder slot (Studio counts slots from 1, the
   printer from 0), send.
   **Auto Bed Leveling and Flow Dynamics Calibration are the person's choice.** Studio remembers them from
   the last send; leave them as the dialog shows, Off included, and do not ask. The owner keeps them off to
   save time when the plate, nozzle and filament are the same as last time (2026-12-16); the printer then
   uses its stored height map and stored pressure-advance value (how far nozzle pressure lags the extruder).
   Say so, once, when the filament in that slot is new to the printer. For an untagged spool the stored
   pressure-advance value may be a generic one, since the printer cannot tell which filament it is: if
   corners bulge or seams look rough, switch Flow Dynamics Calibration back on before changing anything
   else. If the first layer is uneven across the plate, switch Auto Bed Leveling back on. These two are
   not the "printer's own checks" of the README, which stay on.
9. **Follow the start routine, do not report "started" from one look.** For several minutes after Send
   (homing, plate checks, heating; Studio's "Prepare time", about 7 min) the printer reads RUNNING at layer 0
   whether or not it will print. Run, in the background:

   ```bash
   uv run workshop-print watch
   ```

   With `--to-end` it goes on after layer 1, prints progress every 10 % and ends with 0 when the job
   finishes, 1 if it stops or pauses. Without it, it prints each change of state, stage and alert and ends
   with exit code 0 when layer 1 prints with no
   print error, 1 on a print error, a pause or a stop, and 2 if it is still preparing after 20 min. Report
   "printing" only on 0. On 1 or 2, tell the person the code and what Studio says, and leave the printer
   alone: clearing an alert, resuming and reprinting are theirs. `workshop-print status` shows print errors
   (`ALERT:`), HMS entries (`notice:`) and the stage (0 = printing) at any time.
   **What a code means.** `status`, `watch` (once per code) and the phone page put Bambu's words under each code,
   and our verdict when we have one ("harmless" or "stop and tell the person"). Bambu's words come at runtime
   from Bambu Studio's own tables on this machine (`~/Library/Application Support/BambuStudio/hms/`, on Linux
   `~/.config/BambuStudio/hms/`, or a copied folder named by `BAMBU_HMS_DIR`): `hms_en_331.json`, 331 being the
   start of our P3C's serial number, the newer of `cloud/` and `local/` first. They carry no licence, so they
   stay out of git. Without them the line says "meaning unknown". Our verdicts are in
   `src/workshop/printing/hms_notes.py`: to add one, a line there with the date and what happened (a PR, as for
   all of `src/`), and the story in `log/journal.md`. Neither changes what stops the watch.
   An HMS entry alone does not stop the watch: `0500_0100_0003_0007` ("no external storage: no time-lapse")
   stands from homing through every job, harmless, since the P3C has no USB drive or card in it. The watch names
   any HMS entry when layer 1 prints; pass it on to the person. A real stop (the plate check of 2026-12-16) also
   pauses the job or sets a print error.
   Stages are named as Bambu Studio names them (`bambu.STAGES`, from its `get_stage_string`); Studio does not
   name 82. With levelling and flow calibration Off (2026-12-19, second send, bed warm) Send to layer 1 took
   about 6 min: homing, bed foreign-object detection (74), chamber cooling (29), a tool change (4), nozzle
   wipe (14), vibration compensation (3), a 2 min wait at stage 82, nozzle offset calibration (39, ~50 s; it
   runs after a tool change and sets the picked tool's offsets, so `send` leaves it on auto), calibration
   lines (51). None of these is ours to skip. `send` notes a coming tool swap and, when the mounted tool holds
   the same material, the `--map` that avoids it; `preview` shows the start as `send` runs it. With levelling and flow calibration On it was 7 min 17 s.
   **Backup by computer use**, when the command cannot reach the printer or its codes need words: Bambu
   Studio's *Device* tab. A red banner or pop-up names the problem; *Assistant (HMS)* lists the alerts; the
   *Printing Progress* panel shows the stage; the camera shows the plate. The printer's own screen says the
   same. Read, do not click anything there that resumes, skips or retries.
10. Watch the first layer in the camera view.

## 5. Inspect and record

Leave the part on the plate until it is cool. Then:

- look at the first layer from below and the top surface;
- caliper the dimensions that carry a fit, each three times;
- try the mating part;
- write the outcome in the project's `log/journal.md`, and each fit in `materials/fits.md` and
  `src/workshop/fits.py` together, with the date, the part and the profile;
- a JPEG of the part goes in the project's `images/`.

## Pitfalls seen

1. **Default plate is the Cool Plate (35 °C)** when `curr_bed_type` is not set, the same trap as in Orca.
   The saved profile sets `Textured PEI Plate` (55 °C for PLA Basic). 2026-12-16.
2. **The command line needs flattened presets.** Stock presets inherit from parents and include G-code
   templates; `flatten.py` merges them. 2026-12-16.
3. **`Invalid T command (T65535)`** appears in every slice log. The slice still succeeds and the G-code
   selects tool 0; treat it as noise unless a print shows otherwise. 2026-12-16.
4. **Stock elephant-foot compensation is 0.18 mm** (the Neptune profiles use 0.15). It trims the first
   layer's outline; measure a first-layer dimension before trusting either. 2026-12-16.
5. **File → Import drops a job's settings.** It brings in only the geometry, and the plate takes the window's
   current preset (2 walls and 15 % infill for a 4-wall job, nearly sent like that). Open the job as a
   project (*File → Open Project*), then check walls and infill on the Strength tab. 2026-12-16.
6. **`open -a BambuStudio` starts a second copy** when Studio is already running, so `workshop-print open`
   does not launch it then. 2026-12-16.
7. **A job file must name what it changed.** Bambu Studio's command line writes every setting into `job.3mf`
   but leaves `different_settings_to_system` empty. *Open Project* then shows the stock preset: 2 walls for
   a 4-wall job, caught at the Strength tab before sending. `workshop-print slice` now fills the list in by
   comparing with the `*-stock` profile of the same preset name, so keep one flattened stock profile per
   process preset. Confirmed in the window: the job opens at 4 walls and 20 %, flagged as changed. A job
   sliced before the fix is patched with `bambu.mark_changed_settings(job_dir, profiles_dir)`. 2026-12-16.
8. **"RUNNING, layer 0" is not a started print.** The LED board carrier was reported started 15 s after
   Send; minutes later the printer stopped it for a build plate misalignment that the agent did not see.
   The plate check runs inside the start routine, after that first look. Since then
   `workshop-print watch` follows the job to layer 1 (section 4, step 9). 2026-12-16.
