# Todo

1. Owner: try print 1's hex socket with the 6 mm key; caliper its shank; caliper the original's pitch over four turns (`inventory/to-measure.md`). Put the values in `cad/measurements.py`, run `./check.sh`.
2. Print the screw with the 6.3 socket alone (newest `scratch/screw-*` job). Try the 6 mm key in it; caliper the thread crest (target about Ø9.25) and the head (Ø11.95). If the key fits well, print the other three.
3. Try it in the lid and the box. If it binds or rattles, adjust `THREAD_CLEARANCE` (or print `thread_gauges.stl` to bracket it), run `./check.sh`, reprint.
4. Fit it and tighten it. Record whether the socket and shank hold.
