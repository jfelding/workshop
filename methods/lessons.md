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

