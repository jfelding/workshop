# Changelog

Versions of the `workshop` library (`src/workshop`). Knowledge files and projects are not versioned.

## Unreleased

- `workshop.fits`: first P3C PETG numbers (`('bambulab-p3c', 'petg', 0.4)`: hole shrink 0.15, slot shrink 0.3,
  outer shrink 0.3, one part measured 2026-12-17). New `slot_for()` and `shaft_for()` for straight-sided
  openings and small round outside features.
- `workshop-print watch`: follows a just-sent job through the P3C's start routine; exit 0 when layer 1 prints
  with no alert, 1 on an alert, pause or stop, 2 after 20 min. `status` now prints the printer's alerts
  (`print_error` and HMS, as Bambu Studio writes the codes) and the stage while it is not printing.
- `workshop-print slice` now names the job's non-stock process settings in `job.3mf`
  (`different_settings_to_system`, found by comparing with the `*-stock` profile of the same preset name).
  Without it Bambu Studio showed the stock preset on *Open Project*: 2 walls for a 4-wall job.
- **Bambu Lab P3C** is the primary printer. New `workshop.printing` and the `workshop-print` command: `slice`
  and `preview` through Bambu Studio's command line, `status` and `materials` read the printer (listen-only),
  `open` hands a sliced job to Bambu Studio as a project and sends nothing (if Studio is already running it
  prints the path for *File → Open Project* instead of starting a second copy). `send` and `start` refuse:
  a person, or an agent operating Studio's window after the person's word, starts a print. Credentials live in
  `~/.config/workshop/printers.toml`. Notes in `equipment/bambulab-p3c/`.
- `workshop.fits`: `process()` rejects an unknown machine by name; `('bambulab-p3c', 'pla', 0.4)` exists with
  nothing measured. Parts name their printer once (`PROCESS = process(...)`).
- `printer` extra adds `paho-mqtt`. Python floor is 3.12 (build123d needs it).
- build123d now tracks upstream `main` (upstream removed `dev`).
- `workshop.fits`: first PETG process, `('neptune-3-pro', 'petg', 0.4)`. Hole shrink 0.15 mm (measured), and
  side-entry nut slots under a bridged ceiling: `slot_tight` (+0.1 AF, +0.4 height, measured) and `slot`
  (+0.3 AF, +1.0 height, untested). No `clearance` or `press` pocket for PETG yet (`materials/fits.md`).
- `cad` extra: build123d now comes from upstream `dev` through `[tool.uv.sources]`, locked at `ce36536f` in
  `uv.lock` (was 0.13.0 from PyPI). See `methods/cad-in-code.md`, "Keeping build123d current".

## 0.1.0 (2026-11-18)

First public version.

- `workshop.measure`: `mm()` and `dims()` refuse to build on an unmeasured dimension.
- `workshop.fits`: fit allowances per machine, material and nozzle, each with its evidence.
- `workshop.cad`: geometry primitives, `export` (one valid solid, with a picture), solid checks
  (`overlap`, `probe`, `overhangs`, `fits_bed`, motion envelopes), STL printability checks
  (`mesh_check`, `layers`), part pictures (`preview`, `ws-preview`) and guide-style renders.
- `workshop.guides`: the assembly-guide page kit.
- Tools: `ws-check-file-sizes`, `ws-check-pictures`, `ws-archive-logs`.
