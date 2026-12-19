# Sony Xperia XA case: bumper with swappable backplates

Owner: Jacob Ungar Felding. Started 2026-12-19.

![Bumper with a plate slid home](exports/preview.png)

A case for the original **Sony Xperia XA** (2016, F3111/F3112/F3113/F3115/F3116). It is a surprise gift, so the
phone has never been measured here. It has two parts:
- a PETG bumper that stays on the phone;
- thin decorative backplates that slide into rails on the bumper's back and click home.

The plates print face down in several colours, in PLA or PETG. Holding the phone and holding the plate are
separate jobs, so a plate can be swapped without touching the bumper.

**Done** means:
1. The bumper fits the phone as well as CrocodileGene's proven bumper.
2. A plate slides in, clicks, does not rattle, and comes out with a fingernail.
3. There is a blank template for artwork.

The artwork itself is a later stage. **Nothing here has been printed yet.**

Not the XA1, XA Ultra or XA2: those are different phones, and no geometry from them is used.

## Parts

| Picture | Part | File | How many | Notes |
|---|---|---|---|---|
| <img src="exports/bumper.png" width="200"> | Bumper | `exports/bumper.stl` | 1 | PETG, screen side down; the vendor's cavity; 10.6 g; CC BY-NC-SA |
| <img src="exports/bumper_loose.png" width="200"> | Spare bumper | `exports/bumper_loose.stl` | only if needed | cavity 0.15 a side and 0.2 deeper; same outside, so every plate fits; CC BY-NC-SA |
| <img src="exports/plate_c20.png" width="200"> | Backplate, 0.2 clearance | `exports/plate_c20.stl` | per design | first guess; 18.7 g in PETG |
| <img src="exports/plate_c00.png" width="200"> | Backplate, 0.0 clearance | `exports/plate_c00.stl` | — | tighter variant |
| <img src="exports/plate_c40.png" width="200"> | Backplate, 0.4 clearance | `exports/plate_c40.stl` | — | looser variant |
| <img src="exports/art_voronoi.png" width="200"> | Art plate: Voronoi | `exports/art_voronoi.stl` | per design | cells dense by the camera, opening up below; 57 % cut away, 8.1 g |
| <img src="exports/art_hexfade.png" width="200"> | Art plate: hex fade | `exports/art_hexfade.stl` | per design | hexagons growing toward the bottom; 15.8 g |
| <img src="exports/art_waves.png" width="200"> | Art plate: waves | `exports/art_waves.stl` | per design | lengthwise wavy slots; 14.0 g |
| <img src="exports/art_chevrons.png" width="200"> | Art plate: chevrons | `exports/art_chevrons.stl` | per design | V slots pointing at the camera; 14.7 g |
| <img src="exports/rail_coupon.png" width="200"> | Rail coupon | `exports/rail_coupon.stl` | 1 | bottom 33 mm of the bumper from z 7 up, with a bar across the open end |
| <img src="exports/plate_coupons.png" width="200"> | Plate coupons | `exports/plate_coupons.stl` | 1 set | bottom 35 mm of each plate; 1, 2 and 3 notches = c00, c20, c40 |
| <img src="exports/dummy_phone.png" width="200"> | Dummy phone | `exports/dummy_phone.stl` | optional | the published size; 75 cm³, so print it with sparse infill |

Also in `exports/`:
- `artwork.svg` and `artwork.dxf`: the template for designs (section "Artwork template");
- `sections.png`: sections through the rail, the detent and the vendor overlay;
- `checks.json`: every number below.

## How it works

![Sections: rail, detent, vendor overlay](exports/sections.png)

- **Bumper.** The phone side is CrocodileGene's bumper ([Thingiverse 2440228](https://www.thingiverse.com/thing:2440228)),
  rebuilt in code from sections of the mesh:
  - cavity 144 × 67 × 8 mm, corners R5.8;
  - front lip 1.5 mm, rear lip reaching 2.5 mm in;
  - the earpiece relief, and every button and port opening where the vendor put it.

  The author photographed that bumper on a real XA, so it is the best evidence of the phone's shape. The
  right-hand panel above shows the rebuild over the mesh. `check.py` compares them at 15 planes on every run:
  mean offset ≤ 0.04 mm, worst 0.45 mm, which is the vendor's facets on the arcs.

  Changes from the vendor part:
  - wall 1.2 mm instead of 1.0 (3 thin PETG lines instead of 2);
  - outside 146.4 × 69.4 mm;
  - a 1.6 mm cap on the back carrying the rails, so the whole case is 12.6 mm thick.
- **Rails.** On three sides the cap overhangs the plate's edge with a 45° dovetail (0.4 mm land, 0.6 mm
  undercut). The plate's long edges and top edge are held, and the top edge stops against the cap.
- **Detent.** The plate slides in from the bottom (USB) end. On the bottom 12 mm of the rails there is no
  undercut, so the plate's tail can lift. Two 0.4 mm bumps under the tail drop into 0.3 mm grooves in the bottom
  rim:
  - 60° back face, so it holds;
  - 30° front ramp, so it rides in;
  - 0.1 mm of preload against rattle.

  The tail flexes as a 10.3 mm, 1.6 mm cantilever: **0.9 % peak strain**, well under PETG's ~4 % and PLA's
  ~2.5 %. The grooves avoid the thin bridge over the USB slot. A 0.8 mm chamfer under the middle of the tail
  takes a fingernail to lift it out.
- **Plate.**
  - 1.6 mm thick (8 layers), with a camera window.
  - A 0.3 mm chamfer round the printed face against elephant's foot (the first layer squashing out wider).
  - It sits on the bumper's rim, not on the phone, so the phone's back takes no load from it.

### Attachment: what else was considered

| Option | Verdict |
|---|---|
| **Dovetail rails + detent** (chosen) | Holds on three sides by shape; only the click depends on the print. The plate never touches the phone. Clearance is easy to tune with variants. |
| Friction ribs (the AI-made prototype in the downloaded `proto/XA`) | Grip depends on a 0.15 mm interference that FDM reproduces badly; it wears loose with swapping; untested. |
| Snap hooks round the edge | Needs room inside the bumper the vendor cavity does not have, and hooks in 1.6 mm plates break. |
| Magnets | Thickness (≥ 2 mm discs) and the NFC antenna on the back. |
| Screws | Fiddly to swap and need inserts in a 1.2 mm wall. |
| TPU bumper | Not needed: the vendor's PLA bumper is proven on the phone, and PETG is tougher. TPU would also not hold rails accurately. |

## Assumptions and sources

`cad/measurements.py` labels every value:
- **SPEC:** Sony's white paper. 143.6 × 66.8 × 7.9 mm, 137.4 g; confirmed, but it has no drawing, corner radius
  or button positions.
- **VENDOR:** sections of the vendor mesh.
- **PHOTO:** read off the vendor's photo of the phone's back, ±2 mm. Only the camera and the flash.

The workshop's usual "unmeasured stays `None`" rule is broken on purpose and on the owner's instruction
(2026-12-19): the phone cannot be measured before the gift is given. `inventory/to-measure.md` lists what to
measure afterwards.

Known risks:
- **The camera.** The window gives 2.5 mm round the estimated lens and flash. Toward the top, only 0.8 mm is
  left before the edge of the rear lip's opening, which the vendor bumper has in the same place. A 78° view
  cone from the lens clears every plate. If the lens is far off the estimate, the fix is a reprinted plate with
  the measured position.
- **Camera bump.** Sony does not say whether the lens ring stands proud of 7.9 mm. The plate rests on the
  bumper's rim 1.6 mm above the phone's back, with the window round the lens, so a small bump does no harm.
- **Fit of the bumper.** The vendor cavity is 0.4 / 0.2 / 0.1 mm over the published size, and it fitted the
  author's phone. If ours prints tight, print `bumper_loose`.

Other models looked at:
- adaand00's [Sony Experia XA case](https://www.thingiverse.com/thing:2320952) (CC BY). Its page could not be
  downloaded (Cloudflare), and it has no makes. Not used.
- just_trying's XA1 shell ([Thingiverse 5159560](https://www.thingiverse.com/thing:5159560)). A different phone;
  read for technique only, nothing taken.
- Every other "XA" hit was the XA1, XA Ultra or XA2.

## Fits and tolerances

| Fit | Value | Source |
|---|---|---|
| Phone in bumper | 0.2 mm a side lengthwise, 0.1 across, 0.1 deep | vendor, proven in PLA |
| Phone in spare bumper | 0.35 / 0.25 / 0.3 | vendor + 0.15 a side |
| Plate in rails | 0.15, 0.25 or 0.35 mm a side modelled (total 0.0, 0.2, 0.4 after the P3C's measured PETG slot shrink of 0.3) | `workshop.fits.slot_for`. **The sliding fit itself is not measured on the P3C** (`printed_slide` is uncharacterised), hence three variants and the coupons. |
| Detent | 0.4 bump in 0.3 groove | design; check with the coupons |

`check.py` proves, on the solids:
- each plate seats with 0 mm³ overlap;
- each plate slides out the bottom with no contact anywhere along 147 mm;
- the tail lifted by the bump height clears the rails;
- the bump is the only contact (1.55 mm³ preload);
- every plate also fits the spare bumper;
- the published-size phone clears both bumpers.

Probes:
- rail 1.65 mm at the root, 2.2 mm at the top;
- side wall 1.2 mm;
- rim under the groove 1.2 mm.

## Printing

Bambu Lab P3C, 0.4 mm nozzle, Textured PEI, stock 0.20 mm profile.

| Part | Material | Orientation | Notes |
|---|---|---|---|
| Bumper | PETG | screen side down | The rear lip is one 2.5 mm step into air at 9.8 mm (layer 49), and unsupported it prints as spaghetti (2026-12-19). Tree supports from the bed only, with PLA where they touch the lip (3 layers, `support_top_z_distance` 0) so they let go of PETG; 1 wall per branch, base spacing 5 mm, purge saving: 48 min, 16.3 g PETG + 0.8 g PLA, 4 tool changes. |
| Plates | PLA or PETG, multicolour | outer face down | the Textured PEI gives the face its texture; colour changes by layer or by painted region in Studio |
| Coupons | PETG (rail), same as the plates (plate coupons) | as the parts | about 13 cm³ in all, one plate |

## Recommended test sequence

Nothing is to be printed without the owner's go.

1. **Rail coupon + plate coupons**, on one plate.
   - Slide each plate coupon into the rail coupon from the open end.
   - Pick the loosest that does not wobble sideways, and check it clicks on the bumps.
   - If none slides, or all wobble, shift `SLIDE_CLEARANCES` and print the coupons again.
   - Record the result in the workshop's `fits.py` as `printed_slide` for the P3C in PETG (and PLA if the plates
     are PLA).

   This also shows how the rail undercut prints, and how much elephant's foot
   the plate face has.
2. **Bumper** in PETG. Check the openings line up with the buttons and ports on the dummy, or on the phone if it
   can be borrowed for a minute.
3. *(optional)* **Dummy phone**, sparse infill. It shows the cavity printed to size, not that the phone fits.
4. **One full plate** in the chosen clearance. Check the slide, the click, the rattle (shake it), removal with a
   fingernail, and the camera window on the phone.
5. **Spare bumper** only if the bumper is tight on the phone.

## Artwork template

`exports/artwork.svg` and `artwork.dxf` give, in mm, seen from the back with the top of the phone up:
- the plate's outer face (65.0 mm wide);
- the camera window and its keep-off margin;
- a safe area 1.5 mm in from the edge.

Draw inside the safe area. Colour regions print as the first layers (face down), so keep fine lines ≥ 0.8 mm
(2 nozzle widths).

## Artwork plates (negatives)

A design is cut right through the plate, so the phone's own back shows through it. Printed face down, a
through-cut needs no bridging and no supports, and the plate's edge, rails, tail and camera window stay as the
blank plate's (art stays 2.5 mm inside the face edge, clear of the window's keep-off and out of the bottom 14 mm
where the tail flexes). `cad/art.py` makes any design printable before cutting it:
- openings narrower than 0.9 mm are closed, and plate webs narrower than 0.9 mm (2 lines) are widened;
- an *island*, plate material the design surrounds on every side (a horse's eye), has nothing holding it, so
  it is dropped and counted;
- the narrowest section across the plate is reported: slots running across the plate are hinge lines.

| Design | Cut away | Narrowest section | Islands | Mass (PETG) |
|---|---|---|---|---|
| blank `plate_c20` | 0 | — | — | 18.7 g |
| voronoi | 57 % | 12.4 mm | 0 | 8.1 g |
| hexfade | 15 % | 18.8 mm | 0 | 15.8 g |
| waves | 25 % | 37.2 mm | 0 | 14.0 g |
| chevrons | 21 % | 40.9 mm | 0 | 14.7 g |

All are in the `plate_c20` clearance; once the coupons pick one, set `CLEARANCE` in `cad/artplates.py` and
re-run it. Your own artwork (SVG, EPS, PNG or JPEG; dark = cut) goes in with

```sh
uv run python cad/artplates.py --private NAME FILE [--height MM | --width MM] [--at U V] [--flip] \
    [--drop-lines MM] [--grow-webs MM] [--inlay]
```

Add a name with `--name TEXT --font FILE.ttf`. It is set as a 0.6 mm inlay (a second filament), as wide as fits up
to 52 mm and at least 3 mm from the design, under it if there is room, level or tilted 7° like a signature;
`--name-at U V --name-width MM --name-angle DEG` place it by hand. Strokes are thickened 0.15 mm a side (`--bold`)
so a script's hairlines reach the 0.6 mm an inlay needs. `--name-cut` cuts it through instead, but a script
does not survive that: its counters (the hole in an o) fall out and the 0.9 mm minimum eats the hairlines.

All of this writes to `private/` (git ignores it, so a design you may not share stays off GitHub). `--drop-lines`
fills in white detail lines narrower than that for a clean silhouette; `--grow-webs` keeps them, thicker;
`--inlay` cuts only 0.6 mm deep and also writes `NAME_inlay.stl`: load both as one object in Studio, the inlay in a
second filament (alone, the recess would be an unsupported 0.6 mm ceiling). Check `private/NAME_face.png` and the
numbers in `private/NAME.json`.

## Build

```sh
uv run python cad/bumper.py     # bumper, bumper_loose
uv run python cad/plate.py      # the three plates, artwork.svg/.dxf
uv run python cad/coupons.py    # rail_coupon, plate_coupons, dummy_phone
uv run python cad/artplates.py  # art_voronoi, art_hexfade, art_waves, art_chevrons
uv run python cad/assembly.py   # exports/preview.png
uv run python cad/check.py      # every check; writes checks.json and sections.png
./check.sh                      # all of the above, then ws-check-pictures
```

## Licences

- `bumper` and `bumper_loose` are derived from CrocodileGene's
  [Sony Xperia XA case](https://www.thingiverse.com/thing:2440228) and keep its **CC BY-NC-SA** licence. What
  changed: rebuilt in code, wall 1.2 mm, rails, top stop, detent grooves. Credit and the original are in
  `vendor/crocodilegene-xa-bumper/`.
- Everything else (plates, art plates, coupons, dummy phone, artwork template, code) is our own: code MIT, design files
  CC BY 4.0.
