# Changelog

Versions of the `workshop` library (`src/workshop`). Knowledge files and projects are not versioned.

## Unreleased

- `workshop-print status`, `watch` and the `web` page explain the P3C's HMS and print-error codes (`printing/hms.py`):
  Bambu's words from Bambu Studio's own tables, read at runtime from its `hms/` folder (or `BAMBU_HMS_DIR`) and
  never committed, picked by the serial number's model prefix, newest table first, with another model's table as
  a labelled fallback and "meaning unknown" without tables. Our verdicts ("harmless", "stop and tell the person")
  live in `printing/hms_notes.py`, seeded with `0500_0100_0003_0007` (harmless: no storage, no time-lapse),
  print error `0300_8042` and `0300_9600_0001_0001`. `status --json` and the page's status JSON gain
  `alert_details`. What stops `watch` is unchanged.
- The P3C camera, read-only (`camera.py`, `web.py`, `web_static/`): `workshop-print snapshot` saves one
  full-resolution JPEG, `camera` opens the live picture in ffplay, `web` serves a dark phone page on 127.0.0.1:8088
  (MJPEG camera, snapshot download, fullscreen, state, progress, finish time, layer, temperatures, alert codes) for
  Tailscale Serve. One ffmpeg per server however many watch; it restarts with backoff and stops 5 s after the last
  viewer. The stream address comes from the report's `ipcam.rtsp_url`. The access code reaches ffmpeg on its stdin
  (an ffconcat script), never on a command line, and every ffmpeg message is redacted. `bambu.mqtt_client()` is split
  out of `fetch_report`. Needs ffmpeg; no new Python dependency.

- New `ws-photo-metadata [--strip] PATH ...`: lists JPEGs that carry EXIF or XMP (a phone's GPS position lives
  there) and with `--strip` removes them in place, pixels untouched; `vendor/` is left as downloaded.
  `ws-check-pictures` runs it on every project, so `check.sh` and CI fail on such a photo. `tools/images.sh`
  now covers each project's `images/` too and strips every photo after converting. Nine photos had been pushed
  with their location (2026-12-19); history was rewritten to remove it.
- `workshop-print watch --to-end` follows the job past layer 1 to its finish (exit 0) or a stop (1), printing
  progress every 10 %. `send` notes when the job's first tool is not on the carriage (a swap plus nozzle offset
  calibration, about 1 min) and names the `--map` that avoids it when the mounted tool holds the same material.
  `preview` shows the start routine as `send` runs it (about 5 min, levelling and flow calibration Off) beside
  the slicer's figure, which assumes both.
- `workshop-print watch` and `status` name the start-routine stage as Bambu Studio does ("13 homing toolhead",
  "39 nozzle offset calibration"; `bambu.STAGES` from Studio's `get_stage_string`); a stage Studio does not name
  stays a number. `send` no longer warns about colour on a one-filament job: slicing keeps the preset's
  placeholder colour, so the warning fired on every job. Second real send: levelling and flow calibration Off
  held, layer 1 after about 6 min.
- `workshop-print send` sends Studio's three-way switches `auto_bed_leveling`, `extrude_cali_flag` (0 off,
  1 on) and `nozzle_offset_cali` (2 auto). With only the booleans the P3C levelled the bed and calibrated flow
  on the first real send (2026-12-19). `workshop-print watch` no longer stops on an HMS entry alone, only on a
  print error, a pause or a stop; it names HMS entries when layer 1 prints, and `status` labels them `notice:`.
  The first real send worked: upload and start in 6 s, layer 1 after 7 min 17 s.
- `workshop-print send` uploads a sliced job to the P3C's internal storage over the port-6000 tunnel
  (`printing/tunnel.py`, the route Bambu Studio uses on card-less printers, since FTPS answers `553`) and starts
  it with an MQTT `project_file` command (`printing/send.py`). It refuses unless the printer is idle, maps
  filaments to feeder slots by type and colour or by `--map 4,0`, refuses an empty slot or another material,
  and leaves levelling and flow calibration off unless asked. `--no-start` uploads only. `start` is gone.
  Unit-tested offline against the community's protocol description; first tried on the P3C 2026-12-19.
- `workshop-print preview` counts P3C tool changes from the G-code (`T<n>` lines that switch tool) and the
  prime tower's grams; `result.json`'s `filament_change_times` reads 0 on a tool changer. Checked against two
  real multi-tool slices (219 and 166 changes, 12.7 and 10.4 g of tower). Pre-heat and pre-cool ramps of
  parked tools no longer fill the heater targets. `summary()` tolerates a `result.json` without `objects`.
- `workshop-print watch` no longer misfires on the first report after Send: "printing" now needs stage 0
  (a stale report carried the previous job's layer 40 at stage -1), a missed report is retried instead of
  ending the watch, and an idle or finished state in the first 2 min is read as the previous job's.
- `workshop-print send` and `start` still refuse, now saying why: a rule, not a printer lock (Developer mode
  has been on since 2026-12-18).
- `workshop.fits`: first P3C PETG numbers (`('bambulab-p3c', 'petg', 0.4)`: hole shrink 0.15 and slot shrink
  0.3, one part measured 2026-12-17), and side-entry M4 nut slots `slot_loose` (+0.3 AF, +1.0 height) and `slot`
  (+0.2, +0.5), both in use on a monitor-mount spacer (2026-12-16). New `slot_for()` for straight-sided
  openings and `shaft_for()` for small round outside features; P3C PETG's `outer_shrink` is unset because
  three readings disagree (0.3, 0.15 and 0.05 under), so `shaft_for()` raises `Uncharacterised` there.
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
