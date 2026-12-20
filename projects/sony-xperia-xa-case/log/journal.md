# Journal

## 2026-12-19 Project started

From the workshop repo's templates/project.

## 2026-12-19 Designed, checked, nothing printed

What I worked from:
- Sony's XA white paper, which confirms 143.6 × 66.8 × 7.9 mm and gives no drawing.
- CrocodileGene's bumper (Thingiverse 2440228), the only original-XA model with photos on the phone. I
  measured it by sectioning the mesh.
- An AI-made friction-rib prototype in the downloaded ZIP: read and set aside, untested. Its `Bumper.stl` is
  the vendor file, byte for byte.
- adaand00's model (Thingiverse 2320952): Thingiverse refused the download.

The first rebuild differed from the mesh, and the overlay check found three things the summary measurements
had missed:
- the screen-side fillet runs only on the side away from the buttons;
- the button openings have a 0.6 mm outward flare;
- the outside corners are R7.0, not R6.8.

After fixing them: mean offset ≤ 0.04 mm and worst 0.45 mm (facets). The rail coupon was cut at z 6 first, where
the side slots split its footprint, so it now starts at z 7.

## 2026-12-19 Artwork: cut-through plates

- `cad/art.py` traces any SVG/EPS/raster (rsvg-convert or Ghostscript, then contourpy) or takes a shapely design,
  clips it to the face less a 2.5 mm border, the window keep-off and the bottom 14 mm, closes openings < 0.9 mm,
  widens webs < 0.9 mm, drops islands, and cuts it through `xa.plate`.
- Lesson: detecting thin webs with a mitre-joined opening finds hairline slivers along every curved edge and
  notches every slot; a round opening with specks < 0.02 mm² ignored is clean.
- Lesson: slots across the plate are hinge lines (wavy horizontal slots left 7.7 mm of plate across the narrowest
  line); lengthwise slots leave 37 mm. The report now gives the narrowest section.
- Two private horse plates built in `private/` from the user's files; not for publishing.
- Names: `cad/lettering.py` sets text from a TTF (fontTools, which matplotlib already brings). Parisienne
  (OFL) at 51 mm: hairlines ~0.35 mm, so an inlay with strokes grown 0.15 a side (0.65 mm) keeps the letterforms;
  cut through, the same name was unreadable (counters fall out, hairlines below 0.9 mm close). Gaps between
  strokes narrower than 0.6 are filled before the clean-up, which otherwise notched the letters.
- Built (private, not for publishing): art_horse_norah and art_horsehead_norah, "Norah" inlaid under the horse.

## 2026-12-19: first bumper print, rear lip

First bumper in Bambu PETG Translucent, unsupported (`petg-translucent-4wall-20-0.4`). Layer 49 (9.8 mm) is the
rear lip stepping 2.5 mm inward in one layer, 67 mm of overhang wall into air: it printed as spaghetti, and again
after a pause and resume, so it was cancelled at layer 49 of 63. Layers 1–48 (cavity and openings) are whole.
The open question whether the lip prints without supports is answered: no. Reprint with tree supports from the
bed, a PLA interface under the lip and purge saving (README, "Printing"). The other way out, the lip's underside
at 45° reaching 1.5 mm, needs no supports but changes the vendor's lip; kept in reserve.

## 2026-12-19: drop-in back

The plate slid into the sliding bumper (no phone) felt flimsy, and the owner would rather drop the plate in and
let the phone hold it. `bumper_dropin`: no rear lip; the dovetail runs round all four sides, 0.1 mm lower than the
phone's back so a printed `plate_c20` lands on the phone. 11.1 mm thick, no supports (20 min, 7.3 g, sliced), against
48 min with PLA-interface supports for the sliding bumper. The art plates are now drop-in plates. For the gift box,
since the real phone cannot be tried first: shims 0.2/0.4/0.6 (rattle) and a 1.2 mm thin plate (tight). Old sliding
plates fit with the tail cut to the drop-in face outline (2.5 mm off, corners rounded). Owner's instruction: the
bumper is built to the vendor's measured cavity, not loosened.

## 2026-12-20: plate falls out of the tight bumper; fitted bumper

The printed Nala plate (plate_c20 outline) fell out of `bumper_dropin_tight` and looked short. Calipers (owner):
plate 142.19 × 65.38 against 142.70 × 65.70 modelled, so 0.51 short and 0.32 narrow (the P3C's PETG outer shrink,
not in `workshop.fits`). The tight pocket's land prints about 142.7 × 65.7 (modelled 143.0 × 66.0 less the measured
0.3 opening shrink): 0.5 mm play lengthwise, 0.3 across. Centred, the undercut held 0.35 at the ends; shifted to
one end, 0.1 at the other, and the end rails (unbanded, the USB slot under the bottom one) flex that much.
Without the phone the plate also drops inward, which is by design. `bumper_dropin_fit` sizes the land to the
measured plate plus the opening shrink (142.49 × 65.68 modelled): zero play printed, 0.6 undercut all round.
Sliced (stock PETG Translucent, 4 walls): 22 min print, about 27 min with the start, 7.7 g. Not printed yet.
