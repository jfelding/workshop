# To measure

Everything in `cad/measurements.py` is a photo estimate (±4 %). Every value scales from one length, so one
caliper reading fixes most of them. Measure in this order.

| Name in measurements.py | What | How | Blocks |
|---|---|---|---|
| `THREAD_MAJOR` (8.9) | across the thread crests | calipers, two places 90° apart | the thread fit; sets the scale of everything else |
| `OVERALL_L` (55.0) | head top to tip | calipers | confirms the scale |
| `THREAD_PITCH` (1.70) | crest to crest | calipers over 4 crests ÷ 4 | the thread fit |
| `SHANK_D` (7.35), `COLLAR_D` (7.9) | shank over the flutes, collar | calipers | that the screw stays captive and turns freely in the lid |
| `HEAD_D` (11.3), `HEAD_L` (10.5) | head | calipers | looks only |
| lid hole | the hole the screw passes through, at its narrowest | drill shanks or calipers | how much shank clearance there is |
