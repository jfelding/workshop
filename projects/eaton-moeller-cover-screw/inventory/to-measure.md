# To measure

Length, head and thread diameters are measured (2026-12-17). These are still photo estimates in
`cad/measurements.py`, most useful first.

| Name in measurements.py | What | How | Blocks |
|---|---|---|---|
| `THREAD_PITCH` (1.75 ± 0.05) | crest to crest on the original | calipers from crest 1 to crest 5 on one side, ÷ 4 | the thread fit: 0.05 off is 0.2 mm over four turns |
| `SHANK_PRINT_LOSS` (0.1) | shank of print 1, modelled Ø7.47 | calipers mid-shank | how thick the next shank comes out |
| `SHANK_D` (7.25) | original's shank over the lands, and across the flutes | calipers, top and bottom | that the screw turns freely in the lid |
| `TIP_CONE_L` (3.95; sets `THREAD_END_Z` with the measured 8.00 zone) | tip face to the first ridge, or tip face to the shoulder under the last turn | calipers' depth rod or jaws | which turns engage |
| `TIP_D` (6.0) | tip face diameter | calipers | lead-in only |
| `COLLAR_L` (3.7), `COLLAR_D_TOP` (7.7), `COLLAR_D_HEAD` (8.5) | collar | calipers | that the collar clears the lid hole |
| `THREAD_MINOR` (8.4; calipers read 8.60 tilted) | groove bottom | knife-edge jaws, or leave it | nothing: the lower value is the safe one |
| lid hole | the hole the screw passes through, at its narrowest | drill shanks or calipers | how much shank clearance there is |
| hex socket of print 1 | does the 6 mm key fit | try it | `HEX_KEY_CLEARANCE` |
