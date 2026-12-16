"""Every physical dimension of the Eaton / Klöckner-Moeller cover screw, in mm. The only place one is written down.

**Nothing here was measured with a tool.** On 2026-12-12 the owner asked for a first print without
measurements, so every value below is an estimate from photos (log/decisions.md, 2026-12-12). Each says
which photo and how. inventory/to-measure.md lists what to check with calipers before a second print.

Scale. All values are pixel counts on the square-on side photo (images/side.jpg; pixel coordinates are in
its 4000 × 3000 camera original), read twice independently (by hand on a grid overlay, and by a second
agent), agreeing within 2-3 %. One length, OVERALL_L, turns them into mm; change it and everything follows.
- 2026-12-12, first: 55 mm, the seller's nominal "8 × 55" (which put the minor diameter at 8.0).
- 2026-12-12, now: 56 mm. The owner's own rough reading: "closer to 9 mm and 56 mm", not sure. The two
  numbers agree with the photo: overall / thread major is 6.2 on the photo, and 56 / 9 = 6.2.
Cross-check: a cloth tape in the eBay listing photo of the same screw (the seller's picture, not in git)
reads 59 mm overall. The screw's axis sits ~6 mm above the tape and the far rim of the head shows, so
that reading is 3-6 % long: 55-57 mm. Uncertainty is about ±3 % on every value. Ratios between features
are good to ±2-3 %.

Axis convention: z along the screw, 0 at the top face of the head, positive towards the tip.
"""

# --- the scale ------------------------------------------------------------------------------
OVERALL_L = 56.0            # owner's rough reading, 2026-12-12 (see above); 3230 px on the side photo after
                            #   correcting the head's end-face perspective (raw 3250-3266)
_PX = 3230 / OVERALL_L      # side photo, px per mm (57.7 at 56 mm)

# --- estimated from photos (not measured; see the docstring) --------------------------------
HEAD_D = round(666 / _PX, 2)        # 662-670 px
HEAD_L = round(616 / _PX, 2)        # 602 px between the faces, 630 px with the rounded end rim

COLLAR_D = round(464 / _PX, 2)      # plain collar under the head, 445-480 px; slight draft taper
COLLAR_L = round(223 / _PX, 2)      # head underside x≈3080 to the flute ends x≈2850-2880

SHANK_D = round(431 / _PX, 2)       # over the flutes, constant from thread to collar

THREAD_MAJOR = round(522 / _PX, 2)  # crest to crest, 522-523 px
THREAD_PITCH = round(99 / _PX, 2)   # crests at x 724/820/920/1024/1124: 100 px; the hand count gave 97
THREAD_DEPTH = round(26.5 / _PX, 2) # silhouette roots 25-28 px below the crests (radial)
THREAD_END_Z = round(OVERALL_L - 675 / _PX, 2)  # the thread's square shoulder: thread + tip 660-700 px

TIP_D = round(310 / _PX, 2)         # flat tip face, 300-314 px
TIP_CONE_HALF_ANGLE = 18.0          # degrees; the two reads gave 15 and 20

# --- choices (not measurements; say why) -------------------------------------------------
THREAD_CLEARANCE = 0.3      # diametral, taken off major and minor. Printed shafts come out large by
                            #   ~0.1-0.2, and the moulded female thread is unknown. workshop.fits has no
                            #   external-thread fit, so this is a choice; thread_gauges.stl tests it.
GAUGE_STEPS = (-0.4, 0.0, 0.4, 0.8)   # thread gauges: major diameter relative to the screw's. The modelled
                            #   screw sits 0.3 under the estimate, so the gauges run 0.7 under to 0.5 over it
HEX_KEY_AF = 6.0            # drive: a 6 mm hex key (Allen). Not the original's cross, which cams out and chews
                            #   printed plastic. 6 rather than 5 puts the flats further out (less pressure on
                            #   the plastic) and still leaves 2.3 mm of head wall at the corners
HEX_SOCKET_AF = 6.2         # across flats as modelled. workshop.fits has no P3C PETG numbers (Uncharacterised), so
                            #   this is the provisional middle of GAUGE_HEX_AF: the gauges carry the same socket and
                            #   the one the key slides into sets it. 0.2 over the key: printed holes come out small
GAUGE_HEX_AF = (6.1, 6.2, 6.3, 6.4)   # hex sockets in thread gauges 1-4; gauge 2 matches the screw
HEX_FLAT_DEPTH = 6.0        # depth of full hex flats; above them the socket closes in a 45° point (no bridge head-down)
SHOULDER_CHAMFER = 45.0     # the thread's shank-side shoulder faces down when printed head-down; a 45°
                            #   cone under it prints without support (the original has a flat step)
