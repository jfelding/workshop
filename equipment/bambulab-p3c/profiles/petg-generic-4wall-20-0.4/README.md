# Generic PETG, 0.20 mm, 4 walls, 20 % infill, 0.4 mm nozzle

For functional parts in an untagged PETG spool that the printer reports as `GFG99` (Bambu Studio's "Generic
PETG"). On 2026-12-16 that was the black Elegoo PETG Pro in feeder slot 0; ask a person before relying on it.

The same files as `petg-generic-4wall-40-0.4`, with `sparse_infill_density` 20 % in place of 40 %: 4 walls
and 20 % is what a clamped monitor-mount spacer printed well with in Bambu PETG Basic. Everything else is stock: 255 °C
nozzle, 70 °C textured plate, at most 12 mm³/s (Elegoo rates its PETG Pro at 8–12, so this is at the top),
XY hole and contour compensation 0.

## Printed with it

2026-12-16, an LED board carrier (165 × 165 × 8 mm, flat; sliced 2 h 00 min, 81.3 g, 40 layers) in the untagged
black PETG from slot 0, on Textured PEI. The first send stopped in the start routine for a build plate
misalignment (plate not seated against the rear pins; `printing.md`, pitfall 8); it was printed later, and the
part came off whole. Its bore, window and boss are the first P3C PETG caliper numbers (`materials/fits.md`).
