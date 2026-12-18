"""Every physical dimension of the Eaton / Klöckner-Moeller cover screw, in mm. The only place one is written down.

Three kinds of value, each marked:

- **caliper**: the owner's calipers on the original, 2026-12-17.
- **photo**: read off images/print-1-beside-original.jpg (2026-12-17), where the original stands beside the
  first print. A subagent traced both silhouettes row by row and scaled each screw from its own caliper
  values; the print, whose geometry is known from its STL, calibrated the scale along the axis. Good to
  about ±3 % in the thread zone, worse near the head (the camera looks down on it). These are estimates,
  kept by the owner's request (project AGENTS.md); inventory/to-measure.md lists the ones worth a caliper.
- **print 1**: the owner's calipers on the first printed screw (P3C, PETG, 2026-12-17), against what was
  modelled.

The earlier values were pixel counts on images/side.jpg scaled from a rough 56 mm. Its diameters came out
3-4 % small and its head 0.7 too tall (log/journal.md, 2026-12-17).

Axis convention: z along the screw, 0 at the top face of the head, positive towards the tip.
"""

# --- caliper, original, 2026-12-17 ----------------------------------------------------------
OVERALL_L = 56.15           # head face to tip face
HEAD_D = 11.95
HEAD_L = 10.00
THREAD_MAJOR = 9.45         # across the crests
THREAD_ZONE_L = 8.00        # along the axis, the part that carries thread: first ridge to the shoulder

# --- photo (estimates; see the docstring) -----------------------------------------------------
THREAD_MINOR = 8.4          # groove bottom, from the silhouette (8.2-8.45). The calipers read 8.60, tilted along
                            #   the helix: the jaws are wider than the 0.3 mm groove bottom, so 8.60 is an upper
                            #   bound. The lower value is the safe one: a deeper groove only adds clearance
THREAD_PITCH = 1.75         # ±0.05, between two readings of the same crests (105 px apart): 1.80 from the photo's
                            #   scale, and 1.73 from their share of the threaded zone (105 / 486 px of the
                            #   calipered 8.00; the zone's ends are soft, so that is ±0.04 too)
THREAD_CREST_FLAT = 0.35    # axial width of the crest's flat. The original's ridge is fat and round-topped,
THREAD_ROOT_FLAT = 0.2      #   about 60 % ridge to 40 % groove at half depth, with a narrow groove bottom. These
                            #   two give 54 % and keep the flanks at 45° for printing (the original's are steeper)
TIP_D = 6.0                 # the cone's diameter at the tip face (5.98 ± 0.15), before the edge radius
TIP_EDGE = 0.4              # radius on the tip's edge; modelled as a chamfer
TIP_CONE_L = 3.95           # plain cone from the tip face to the first ridge, ± 0.15
THREAD_END_Z = round(OVERALL_L - TIP_CONE_L - THREAD_ZONE_L, 2)   # the thread's flat shoulder, 44.2. The photo
                            #   alone put it at 43.95 ± 0.35 (zone 8.4 ± 0.25)
TIP_CONE_HALF_ANGLE = 14.3  # degrees, ± 1: the cone ends at Ø8.0, under the groove bottom; the thread starts there
THREAD_RUN_IN = 0.9         # the ridge reaches full height within half a turn of the cone
SHANK_D = 7.25              # over the lands between the flutes, ± 0.1; no taper resolvable
COLLAR_L = 3.7              # ± 0.35
COLLAR_D_TOP = 7.7          # the collar is a cone, about 6° a side:
COLLAR_D_HEAD = 8.5         #   Ø7.7 ± 0.2 at the shank, Ø8.5 where it meets the head

# --- print 1: what the P3C did to the first screw in PETG ---------------------------------------
THREAD_CREST_PRINT_LOSS = 0.15  # crests modelled Ø9.05 printed 8.90; the groove bottom printed at size (8.13 -> 8.15)
SHANK_PRINT_LOSS = 0.1      # not calipered. The photo reads the Ø7.47 shank at 7.2-7.3 (± 0.1), while the head
                            #   lost only 0.05 (11.55 -> 11.50) by caliper; 0.1 sits between. To measure

# --- choices (not measurements; say why) -------------------------------------------------
THREAD_CLEARANCE = 0.2      # diametral, as printed: crests and groove bottoms should come out this much under the
                            #   original. The original fits, so only the print's roughness and the ±3 % on
                            #   the pitch need room (0.3 when the original's size was itself a guess)
GAUGE_STEPS = (-0.4, 0.0, 0.4, 0.8)   # thread gauges: thread diameters relative to the screw's
HEX_KEY_AF = 6.0            # drive: a 6 mm hex key (Allen). Not the original's cross, which cams out and chews
                            #   printed plastic. 6 rather than 5 puts the flats further out (less pressure on
                            #   the plastic) and still leaves over 2 mm of head wall at the corners
HEX_KEY_CLEARANCE = 0.0     # printed socket over the key, across flats. screw.py adds the printer's slot shrink
                            #   (workshop.fits.slot_for): 6.3 modelled on the P3C in PETG. Was 0.1 (6.4), which
                            #   the owner found slightly loose on the key in print 3 (2026-12-17, by feel)
GAUGE_HEX_AF = (6.1, 6.2, 6.3, 6.4)   # hex sockets in thread gauges 1-4; gauge 3 matches the screw
HEX_FLAT_DEPTH = 6.0        # depth of full hex flats; above them the socket closes in a 45° point (no bridge head-down)
SHOULDER_CHAMFER = 45.0     # the thread's shank-side shoulder faces down when printed head-down; a 45°
                            #   cone under it prints without support (the original has a flat step)
