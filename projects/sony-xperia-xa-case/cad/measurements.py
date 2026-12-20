"""Every physical dimension of sony-xperia-xa-case, in mm. The only place one is written down.

The phone (Sony Xperia XA, F3111/F3112/F3113/F3115/F3116, 2016) is a surprise gift: nobody here can measure it.
The owner chose to build anyway (2026-12-19), so this file breaks the workshop's "unmeasured stays None" rule on
purpose and labels every value by where it came from instead:

- SPEC   Sony's XA white paper v1/v2 (2016), "Product specifications". Official, but only the overall size.
- VENDOR measured from CrocodileGene's bumper mesh (Thingiverse 2440228, vendor/crocodilegene-xa-bumper/),
         sectioned with workshop.cad.printability.footprint (cad/check.py) on 2026-12-19. That bumper is photographed on a real XA, so its phone-facing
         geometry is the best evidence there is of where the buttons, ports and edges are.
- PHOTO  estimated from the same author's photo of the phone in that bumper (about ±2 mm). Used only where a
         generous opening absorbs the error (the camera window).

Everything still worth measuring on the real phone is in ../inventory/to-measure.md.

Frame (the vendor mesh's own, so the two overlay without a transform): x along the phone from the bottom
(micro-USB) end, y across it, z from the screen (0) to the back (8). Seen from the screen, +y is the right
side, where the buttons are. The cavity is x 0…144, y 0…67, z 0…8.
"""

# --- the phone: SPEC --------------------------------------------------------------------
PHONE_LENGTH = 143.6        # SPEC
PHONE_WIDTH = 66.8          # SPEC
PHONE_THICKNESS = 7.9       # SPEC; Sony does not say whether the camera ring stands proud of it

# --- the proven bumper's phone side: VENDOR ---------------------------------------------
CAVITY_LENGTH = 144.0       # VENDOR; 0.4 over SPEC: the clearance that fitted the real phone
CAVITY_WIDTH = 67.0         # VENDOR; 0.2 over SPEC
CAVITY_DEPTH = 8.0          # VENDOR; 0.1 over SPEC
CAVITY_CORNER_R = 5.8       # VENDOR; plan-view corner radius, fitted to the section at z 4
FRONT_EDGE_R = 1.5          # VENDOR; the cavity's screen-side edge is rounded (2.5D glass) on the -y side and
                            # both ends as far as the USB slot and the earpiece relief; sharp on the button side
FRONT_LIP = 1.5             # VENDOR; front lip thickness, and how far it reaches in over the screen
REAR_LIP = 1.5              # VENDOR; rear lip thickness
REAR_LIP_REACH = 2.5        # VENDOR; how far it reaches in over the phone's back
REAR_OPENING_CORNER_R = 3.5 # VENDOR
VENDOR_WALL = 1.0           # VENDOR; side wall. Kept to rebuild the vendor part for the overlay check
OUTER_CORNER_R = 7.0        # VENDOR; plan-view outside corner radius (wider than cavity R + wall). Kept on every bumper

EARPIECE_RELIEF = (22.5, 44.5)   # VENDOR; y range where the front lip is cut back to the wall at the top end

# Openings in the side walls, VENDOR. Right side (y = 67, the button side), along x:
CAMERA_KEY_SLOT = (18.0, 30.0)   # x range; slots run SLOT_Z
VOLUME_SLOT = (54.0, 76.0)       # x range
POWER_HOLE_X = 82.5              # Ø POWER_HOLE_D at HOLE_Z
POWER_HOLE_D = 6.0
SLOT_Z = (1.0, 7.0)              # z range of the rectangular slots
HOLE_Z = 4.0                     # z of the round holes' centres
OPENING_FLARE = 0.6              # 45° outward countersink round the three button openings (VENDOR, read from
                                 # sections of the vendor mesh: slot edge z 0.97 -> 0.43 across the outer wall)
# Bottom end (x = 0):
USB_SLOT = (27.0, 42.0)          # y range; runs the full height and through the front lip
SPEAKER_SLOT = (45.0, 62.0)      # y range, SLOT_Z
# Top end (x = 144):
JACK_HOLE_Y = 8.5                # 3.5 mm headset jack, Ø JACK_HOLE_D at HOLE_Z
JACK_HOLE_D = 7.5
MIC_HOLE_Y = 14.5                # second microphone
MIC_HOLE_D = 3.0

# --- the camera: PHOTO (±2 mm) -----------------------------------------------------------
# Main camera and flash sit near the top, on the button side (top left seen from the back). Read off
# tv2440228's photo of the back, scaled by the bumper's 69 mm outer width, and cross-checked against the vendor
# rear opening (x ≤ 141.5, y ≤ 64.5), which the lens must clear.
CAMERA_LENS_X = 137.1       # PHOTO; centre of the lens ring
CAMERA_LENS_Y = 59.3        # PHOTO
CAMERA_LENS_D = 6.2         # PHOTO; outer diameter of the lens ring
FLASH_X = 130.3             # PHOTO; centre of the flash
FLASH_D = 3.0               # PHOTO

# --- choices (not measurements; say why) ------------------------------------------------
WALL = 1.2                  # side wall. Vendor 1.0 is 2 perimeters; 1.2 is 3 thin ones in PETG, and leaves room
                            # for the spare bumper's +0.15 a side while its outside stays the same
LOOSE_EXTRA = 0.3           # spare bumper: cavity this much longer and wider (0.15 a side) ...
LOOSE_EXTRA_DEPTH = 0.2     # ... and deeper, for a phone or a print that comes out tight

PLATE = 1.6                 # backplate thickness: 8 layers of 0.2; stiff over a 66 mm span, light
RAIL_STEM = 1.6             # rail width at its root, in from the bumper's outside: 4 lines at 0.4
RAIL_LAND = 0.4             # vertical land at the plate's root before the 45° dovetail face: no knife edge
RAIL_UNDERCUT = 0.6         # dovetail engagement per side. More would thin the rail's root
TAIL_FREE = 12.0            # the bottom 12 mm of rail has no undercut, so the plate's tail can flex over the detent
DETENT_X = 0.5              # detent groove centre on the bottom rim (the rim is x -1.2…2.5)
DETENT_BUMP = 0.4           # bump height under the plate's tail
DETENT_GROOVE = 0.3         # groove depth: 0.1 less than the bump, so the tail stays preloaded (no rattle)
DETENT_SPANS = ((5.0, 22.0), (46.0, 62.0))   # y ranges of the grooves: clear of the thin bridge over the USB slot
NAIL_SPAN = (26.0, 41.0)    # y range of the fingernail chamfer under the plate's tail
NAIL = 0.8                  # its size
LEAD_IN = 0.4               # 45° chamfer on the rim's bottom outer edge, so the bump rides up onto it
FIRST_LAYER_RELIEF = 0.3    # 45° chamfer round the plate's printed (outer) face, against elephant's foot
WINDOW_MARGIN = 2.5         # camera window reaches this far past the lens ring and flash: the photo is ±2 mm
WINDOW_R = 2.0
WINDOW_CHAMFER = 0.5        # outward chamfer on the window's outer edge

# Drop-in back (bumper_dropin): no rear lip; the plate drops in from the cavity and the phone presses it out
# against the same 45° dovetail flanks, closed on all four sides.
DROPIN_SEAT = 0.1           # the pocket sits this much lower: a plate printed with SLIDE_CLEARANCES[1] (0.1 a side
                            # once printed) rides that far up the 45° flanks, so its inner face lands at the phone's back
STIFF_BAND = 0.4            # bumper_dropin_tight: this much more wall outside the long sides at the pocket, so
                            # the rail root is 2.0 instead of 1.6: (2.0/1.6)^3, about twice as stiff against the
                            # plate being pushed out (the first drop-in bent open after some flexing, 2026-12-19)
# The printed Nala art plate (plate_c20 outline, P3C, PETG Translucent with PETG inlays), across its widest (root)
# outline. MEASURED with calipers by the owner, 2026-12-20. Modelled 142.70 × 65.70: it printed 0.51 short and
# 0.32 narrow, so in bumper_dropin_tight (pocket modelled 0.15 a side over the model) it had room to shift lengthwise
# and its end lost most of the 0.6 undercut. bumper_dropin_fit's pocket is sized to these, through workshop.fits.
PRINTED_PLATE_LENGTH = 142.19   # MEASURED
PRINTED_PLATE_WIDTH = 65.38     # MEASURED
SHIMS = (0.2, 0.4, 0.6)     # plate-shaped shims between plate and phone, if the real phone rattles
THIN_PLATE_TRIM = 0.4       # the thin plate leaves this off its inner face (the land), if the phone is tight
SHIM_GAP = 0.2              # shim outline this far inside the cavity

# Rail clearance (total, both sides) for the three plate variants, through workshop.fits.slot_for on the P3C
# in PETG: its straight-opening shrink is measured, plate-to-rail sliding is not. See README, "Fits".
SLIDE_CLEARANCES = (0.0, 0.2, 0.4)
