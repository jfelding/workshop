# Lessons

Things that cost a print to learn. Add to the right heading, newest last, with a date and the project it
came from. Tags: **[M]** measured, **[C]** calculated, **[O]** observed once, **[U]** unverified (read
somewhere, not seen here).

## Snap and twist-lock hooks

- [O] 2026-11-17, Dyson/Bose adapter. **A sloped underside on a hook lip is a ramp, not a lock.** A 45° lip
  underside let the mating ledge slide straight back off. A flat land on the underside, at least 1 mm wide
  where the ledge bears, holds.
- [O] 2026-11-17, same. **A wedge needs somewhere to end.** A hook whose gap tapers from 1.4 to 0.8 mm along
  9 mm draws the part down as it turns and clamps it; without the taper the fit rattled, and with a taper
  that closed further it would not turn home.
- [O] 2026-11-16, same. **Do not let a plate rest on the feature it is meant to pass.** The mating part had
  blocks standing 0.6 mm proud of its face; a flat adapter plate sat on them and the hooks never reached.
  An open step (a lower plate outside a raised seat) cleared them.
- [M] 2026-11-17, same. A 10° undercut (barb) under a 1.5 mm lip sliced into islands starting in mid-air
  (`workshop.cad.printability.layers` shows them). Keep lip undersides flat or sloped the printable way.

## Gluing two prints back to back

- [O] 2026-11-17, same. Two pins cut from 1.75 mm filament line up two flat prints for gluing: a Ø1.95 hole
  in one part slips over the pin, a Ø1.85 blind pocket in the other grips it (0.4 mm nozzle, PLA).
- [O] 2026-11-16, same. When one part is turned over to be glued, its pocket positions mirror (x → −x). The
  first pinned pair did not line up for this reason.

## Bed adhesion

- [O] 2026-11-16/17, same. Thin PETG rings (78 × 97 mm, 2 mm thick) lifted off textured PEI twice with
  `petg-pro-fast-0.4`. The same parts in PLA held.

## PETG

- [O] 2026-11-27, monitor wall mount. **Large PETG first layers on smooth PEI need a thin glue haze, a hot bed
  and a hot-levelled mesh.** Thick glue floated the fill onto the nozzle; raising Z made it worse. The routine is
  in `materials/petg.md`.
- [U] 2026-11-27, same. **Random PETG blobs with dry filament and 0.95 flow point at travels, not flow.** Orca's
  `reduce_infill_retraction` let ~1,500 travels per part cross the infill without retracting or lifting. Now off
  in the PETG profile; not yet confirmed by a print.

## CAD kernel

- [O] 2026-12-12, Eaton cover screw. **OCCT can return an empty boolean without an error.** A swept helical
  thread tooth intersected with a revolved envelope came back with zero volume for one diameter. The helix
  had started exactly one pitch below the envelope's shoulder, so a profile vertex landed on an envelope edge.
  Starting at 1.37 pitches fixed it. After a boolean that should add material, assert the result has
  volume, and look at the picture: the volume of a whole multi-part job hid the missing thread.
- [O] 2026-12-12, same. `workshop.cad.printability.layers` fails with "unclosed section" when a slice height
  lands exactly on an edge (a 0.5 mm chamfer with 0.2 mm layers sampled at 0.5). Put such edges off the layer midpoints.
- [O] 2026-12-17, eaton-moeller-cover-screw. The same swept tooth, now with a flat crest, was intersected with an
  envelope whose cylinder lay exactly on that crest. OCCT returned one solid that passed `is_valid`, had volume and
  rendered with visible ridges, but had inner faces and no flanks; the slicer made thin fins of it and they printed
  as regular blobs on every screw. Intersecting the tooth with a clear cylinder returned nothing at all. What works:
  fuse the whole tooth to the core, then subtract a revolved "outside" solid. Check the exported mesh against the
  drawing (here: the area of level cuts through the thread, which is the same at every height), and when a print has
  regular defects, draw one layer of the G-code's outer wall before blaming speed or filament.

## Multi-colour on the P3C

- [C] 2026-12-17, three toys on one plate. **Line colour bands up across parts.** Bands at the same heights on
  every part of a toy cost one tool change per band edge for the whole plate. One colour per part costs a
  change on every layer where two of them print: 538 changes against 382, 28 g of tower against 21.
- [U] 2026-12-17, same. **Mixing PLA and PETG on one plate heats the bed to 70 °C** (seen in the slice), well above the
  temperature where PLA softens (about 45 °C). Keep the door open for such a plate, or split it by material.
- [O] 2026-12-17, same. A 3MF downloaded for another printer crashes the slicer's command line in
  multi-colour jobs. Start from STLs or a plain 3MF (`equipment/bambulab-p3c/automation.md`).
- [O] 2026-12-18. `result.json`'s `filament_change_times` is 0 on P3C tool-changer jobs (it counts changes on one
  nozzle). Count the `T<n>` selections in the G-code: `workshop-print preview` does.

## Bambu Lab P3C and Bambu Studio's command line

- [O] 2026-12-16. Bambu Studio 02.09.02.65's command line slices a P3C job only from **flattened** presets
  (`equipment/bambulab-p3c/flatten.py`): the stock ones inherit from parents and include G-code templates by
  name, which it does not resolve. Without `curr_bed_type` it assumes the Cool Plate; set `Textured PEI Plate`.
- [O] 2026-12-16. Every run of the binary, even `--help`, writes `result.json` into the current directory.
  Give `--outputdir` and run it from the job directory.
- [O] 2026-12-18. On this Mac the command line sometimes stalls after writing the G-code, before the 3MF and
  `result.json`, while other Bambu Studio windows are open; the same files sliced fine minutes earlier. Run it
  under a time limit that kills the slicer itself, not only its parent.
- [O] 2026-12-16. The P3C (firmware 01.01.00.00) broadcasts a full status report about once a second on local
  MQTT, so a reader only subscribes. Bit `0x20000000` of the report's `fun` field shows whether it takes unsigned
  commands: set while Developer mode was off, clear since it went on (2026-12-18).
- [O] 2026-12-16. Third-party Bambu libraries lag a new printer by months. Reading status needs only an MQTT
  client and about 100 lines; verify on the real firmware before adopting a library.
- [C] 2026-12-18. The two PETG filament presets differ for small parts: Bambu PETG Basic lets walls slow to
  10 mm/s and fans at 20–60 %, Generic PETG stops at 20 mm/s and fans at 40–90 %. The Eaton screw slices to
  54 min against 33.
- [O] 2026-12-17, eaton-moeller-cover-screw. **One small part per job.** The lone screw's short layers hit the
  minimum layer time, which held every wall near 20 mm/s; it printed clean. Four on one plate made each layer
  long enough for 47 mm/s walls that dropped to 10 mm/s on every overhanging stretch, and the thread came out
  ragged.
- [O] 2026-12-19, windup-butterflies (a MakerWorld model, not in the repo). **Feed Bambu Studio the author's
  triangles verbatim.** Meshes re-exported through trimesh (`process=True`, which merges vertices) made the
  P3C command line fail with "empty layer between 3.6 and 4.24" whenever a 0.08 mm membrane part shared an
  object with the black body. The same parts copied straight out of the source 3MF slice cleanly.
- [O] 2026-12-19. The `colours.py` pass-2 plan's `"project"` block also places the prime tower
  (`wipe_tower_x`/`wipe_tower_y`, the tower's lower-left corner). Otherwise it stays at the preset's (15, 220)
  and can collide with the parts (`return_code -101`, "G-code conflicts"). The real tower for four PETGs and
  six tool changes over two layers measured 57.2 × 55.7 mm with its brim, 3 layers tall.
- [O] 2026-12-20. **Bambu Studio already knows what every P3C code means.** It keeps its HMS and print-error
  texts as JSON on disk (`BambuStudio/hms/{cloud,local}/hms_<lang>_<model>.json`, model = start of the serial
  number). `0500_0100_0003_0007` went "meaning unknown" for a day while the answer sat there. `workshop-print`
  now reads them; look there before calling a code unknown.
- [O] 2026-12-20. "As fast as possible" decides the preset before slicing, not after: pick the fastest stock
  layer height that suits the part (a flat 2 mm PLA kit card at 0.28 mm instead of 0.20 mm saves roughly
  25–30 %), say so, then send. The stock 0.20 mm PLA preset is already near the P3C standard hotend's
  25 mm³/s flow limit (≈280 mm/s at 0.20 × 0.45 mm), so the printer's Sport mode adds only about 10 % on top.
