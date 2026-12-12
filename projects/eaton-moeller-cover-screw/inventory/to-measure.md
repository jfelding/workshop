# To measure

Everything in `cad/measurements.py` is a photo estimate (±3 %). Every value scales from `OVERALL_L`, so one
caliper reading fixes most of them. Measure in this order.

| Name in measurements.py | What | How | Blocks |
|---|---|---|---|
| `OVERALL_L` (56.0, a rough reading) | head top to tip | calipers | sets the scale of everything else |
| `THREAD_MAJOR` (9.05) | across the thread crests | calipers, two places 90° apart | the thread fit; checks the scale |
| `THREAD_PITCH` (1.72) | crest to crest | calipers over 4 crests ÷ 4 | the thread fit |
| `SHANK_D` (7.47), `COLLAR_D` (8.04) | shank over the flutes, collar | calipers | that the screw stays captive and turns freely in the lid |
| `HEAD_D` (11.55), `HEAD_L` (10.68) | head | calipers | looks only |
| lid hole | the hole the screw passes through, at its narrowest | drill shanks or calipers | how much shank clearance there is |
