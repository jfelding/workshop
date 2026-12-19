# Status

2026-12-19.

Designed and checked in code. **Nothing printed.**
- `check.py` passes:
  - the rebuild matches the vendor mesh;
  - the phone clears both bumpers;
  - all three plates seat, slide and click;
  - detent strain 0.9 %;
  - the camera cone is clear;
  - every STL is watertight.
- STL, STEP and pictures are exported for:
  - bumper, bumper_loose;
  - plate_c00, plate_c20, plate_c40;
  - rail_coupon, plate_coupons, dummy_phone.
- Artwork template exported: artwork.svg and artwork.dxf.
- Art plates (cut-through negatives) built and checked: voronoi, hexfade, waves, chevrons, in plate_c20.
  Private designs build into `private/` (gitignored). None printed.

Open:
- the P3C's plate-to-rail sliding fit (the coupons decide it);
- the camera position (±2 mm, from a photo);
- everything in `inventory/to-measure.md`, measurable only once the phone is at hand.
