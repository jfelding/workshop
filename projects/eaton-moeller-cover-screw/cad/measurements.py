"""Every physical dimension of the Eaton / Klöckner-Moeller cover screw, in mm. The only place one is written down.

**Nothing here was measured with a tool.** On 2026-12-12 the owner asked for a first print without
measurements, so every value below is an estimate from photos (log/decisions.md, 2026-12-12). Each says
which photo and how. inventory/to-measure.md lists what to check with calipers before a second print.

Scale. All values are pixel ratios from the square-on side photo (images/side.jpg; pixel coordinates are
in its 4000 × 3000 camera original), measured twice independently (by hand on a grid overlay, and by a
second agent) and agreeing within 2-3 %. One length sets the scale. The seller's nominal "8 × 55" fits it
best: overall 55 mm puts the thread's minor diameter at 8.0 mm, so both numbers land on one scale,
58.7 px/mm. Cross-check: a cloth tape in the eBay listing photo of the same screw (the seller's picture,
not in git) reads 59 mm overall. The screw's axis sits ~6 mm above the tape and the far rim of the head
shows, so that reading is 3-6 % long, which gives 55-57 mm. The head off the tape read 12.0, which is
long for the same reason. Uncertainty is about ±4 % on every value. Ratios between features are good to
±2-3 %.

Axis convention: z along the screw, 0 at the top face of the head, positive towards the tip.
"""

# --- estimated from photos at 58.7 px/mm (not measured; see the docstring) ------------------
OVERALL_L = 55.0            # 3230 px after correcting the head's end-face perspective (raw 3250-3266)
HEAD_D = 11.3               # 662-670 px; the end photo (images/drive-end.jpg) gives the same ratio
HEAD_L = 10.5               # 602 px between the faces, 630 px with the rounded end rim
CROSS_SPAN = 6.8            # end photo: tip to tip of the (worn) cross, 220-255 px of a 390-395 px head
CROSS_W = 1.7               # end photo: arm width where not chewed, 52-60 px of a 390-395 px head

COLLAR_D = 7.9              # plain collar under the head, 445-480 px; slight draft taper
COLLAR_L = 3.8              # head underside x≈3080 to the flute ends x≈2850-2880

SHANK_D = 7.35              # over the flutes, 431 px, constant from thread to collar

THREAD_MAJOR = 8.9          # crest to crest, 522-523 px
THREAD_PITCH = 1.70         # crests at x 724/820/920/1024/1124: 100 px; the hand count gave 97 px
THREAD_DEPTH = 0.45         # silhouette roots 25-28 px below the crests (radial); minor 8.0
THREAD_END_Z = 43.5         # the thread's square shoulder: thread plus tip 660-700 px, taken as 11.5 mm

TIP_D = 5.3                 # flat tip face, 300-314 px
TIP_CONE_HALF_ANGLE = 18.0  # degrees; the two reads gave 15 and 20

# --- choices (not measurements; say why) -------------------------------------------------
THREAD_CLEARANCE = 0.3      # diametral, taken off major and minor. Printed shafts come out large by
                            #   ~0.1-0.2, and the moulded female thread is unknown. workshop.fits has no
                            #   external-thread fit, so this is a choice; thread_gauges.stl tests it.
GAUGE_STEPS = (-0.4, 0.0, 0.4, 0.8)   # thread gauges: major diameter relative to the screw; +0.8 reaches
                            #   the first hand estimate (9.4, before the scale was corrected)
CROSS_DEPTH = 4.0           # deep enough for a PH2 or a 1.2 mm flat blade to bite in printed plastic
SHOULDER_CHAMFER = 45.0     # the thread's shank-side shoulder faces down when printed head-down; a 45°
                            #   cone under it prints without support (the original has a flat step)
