# Oral-B single brush head travel case

![The snug case, open as it prints](exports/preview.png)

Owner: Jacob Ungar Felding. Started 2026-11-27. Done: the snug case (`snug_case_widetol`) is printed and works
(2026-12-19). The first case (`single_case_widetol`) fits and snaps well too, but is too big to travel with.

| Printed, open | Shut | Standing open |
|---|---|---|
| <img src="images/snug-open.jpg" width="260"> | <img src="images/snug-closed.jpg" width="260"> | <img src="images/snug-standing-open.jpg" width="260"> |

A travel case for one Oral-B brush head (Vitality, Pro, Smart and the like; not iO or Pulsonic). It is a remix of
DrJones's print-in-place case, which comes in 2, 4 and 6-head sizes: I only travel with one head, so this is the
two-head case cut down to one (see [Credits](#credits-and-licence)). It prints in one piece, hinge and all.

What changed from the two-head case:

- **Stepped, not just narrower.** In the original the two heads lie head to tail with their bristles pointing
  sideways, into the room beside the other head's tube. So the bristle end keeps the full two-head width, up to
  just past the clip, where a copy of the original end wall closes it off. From there on only the tube lies in
  the case, and each half is one 15 mm lane narrower. The head gets exactly the room the original gives it, and
  no brush head had to be measured.
- **No stand pegs.** In the original they stand between the two heads when the case is shut. With one head there
  is nowhere for them to go, so this one is a travel case only.
- The far clip is gone. The kept clip, the hinge, the latch and the finger slot are untouched.

**The snug case** goes further, sized to a head this time: 80 × 59 × 16 mm open, 11.6 cm³, against 100 × 69 × 16.
It is 20 mm shorter (two hinge-knuckle pitches taken out between the latch and the vents, so the knuckles still
alternate) and its bristle step is 5 mm narrower. No head was to hand, so the head's size is estimated from a photo
of one lying in the first case, scaled by the case itself: about 72 mm long (resellers list 72–73), bristle tips
7.6 mm short of the old outer wall. That leaves about 2 mm past the head's end and 2.3 mm past the bristle tips.
Printed in PETG on the Bambu Lab P3C, it holds the head and shuts cleanly, so the estimates were good enough.
They are still estimates: a measured head would tighten them (`inventory/to-measure.md`).

## Parts

| Picture | File | What |
|---|---|---|
| <img src="exports/single_case.png" width="320"> | `exports/single_case.stl` | the case, DrJones's normal hinge clearance. 100 × 69 × 16 mm open, 14.5 cm³ |
| <img src="exports/single_case_widetol.png" width="320"> | `exports/single_case_widetol.stl` | the same with DrJones's wider hinge clearance, for when the normal one fuses |
| <img src="exports/snug_case_widetol.png" width="320"> | `exports/snug_case_widetol.stl` | **print this one**: the snug case, wide hinge clearance. 80 × 59 × 16 mm open, 11.6 cm³ |
| <img src="exports/snug_case.png" width="320"> | `exports/snug_case.stl` | the snug case with the normal hinge clearance |
| <img src="exports/hinge_test.png" width="320"> | `exports/hinge_test.stl` | the first 20 mm of the case: end wall and three hinge knuckles, normal clearance |
| <img src="exports/hinge_test_widetol.png" width="320"> | `exports/hinge_test_widetol.stl` | the same, wide clearance |

The source is a mesh, so there are no STEP files.

## Printing

Print `snug_case_widetol` open, flat as it comes, no supports, no brim: 0.4 mm nozzle, 0.2 mm layers, PLA or
PETG. Snap the hinge free gently, one end at a time. On the P3C (Bambu PETG Basic, 0.20 mm layers, 4 walls,
20 % infill: the workshop's `petg-basic-4wall-20-0.4` profile) it takes about 35 minutes and 14 g.

Why the wide one: its tightest hinge gap is about 0.22 mm, the normal file's about 0.16 mm, under one 0.2 mm layer.
DrJones's Printables comments (read 2026-11-27): the normal file works on Prusa MK3S/Mini, but fused for several
people on Enders and with a 0.6 nozzle, which is why the widetol files exist. Widetol prints are reported fine on
Bambu P1S/P1P; one Ender 3 still had a quarter of the knuckles stuck. If yours fuses anyway, print the hinge tests.
Widetol cases in PETG snapped free fine on both the Neptune 3 Pro (the first case) and the P3C (the snug one).

## Build

```sh
./check.sh     # rebuilds exports/ from vendor/oralbox2/, checks the halves still close, checks the pictures
```

`cad/single_case.py` works on the original mesh:

1. Cut the far clip and both pegs off at the floor.
2. Make a narrow copy of each half: cut a 15 mm strip parallel to the hinge out of the floor and move the outer
   wall in.
3. Join them: the full half from the end wall to x = 26 (the clip ends at 26.5, the bristles sit before 18), a
   copy of the original's far end wall as the step at x 26–28, the narrow half from there on.
4. Snug case only: before step 3, take a 5 mm strip out of each full half's bristle step; after it, take x 64.2–84.2
   out of the length and slide the far end back.

The positions are read from the original mesh and live in `cad/measurements.py`. `cad/check.py` folds the clip
half shut about the rim plane (z = 9.5 mm) and checks the halves overlap no more than the original's do: both are
2.53 mm³, the hinge knuckles meeting (`exports/checks.json`). For the snug case it also reports the room left past
the estimated head.

## Credits and licence

Remix of [Oral-B Electric 2/4/6 Toothbrush Head Travel Case and Stand (PIP)](https://www.printables.com/model/272148-oral-b-electric-246-toothbrush-head-travel-case-an)
by **DrJones**, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed: the second clip and the
stand pegs removed, the case narrowed by one lane past the clip with the original end wall copied in as the step,
vent slots shortened; hinge test pieces cut from the result. The original files are in
[`vendor/oralbox2/`](vendor/oralbox2/) with their checksums.

All parts here are CC BY 4.0 too: credit DrJones and this project. The scripts are MIT, like the rest of the repo.
