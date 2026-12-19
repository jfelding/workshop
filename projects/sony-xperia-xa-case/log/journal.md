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
