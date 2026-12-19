"""Every physical dimension of the plant-basket anchor, in mm. The only place one is written down.

The basket is a twined seagrass basket (images/). The anchor sits on its inside wall. By design, nothing on it
depends on the wall's thickness, the weave pitch, the cord or the bag (log/decisions.md, 2026-12-19).
"""

# --- measured --------------------------------------------------------------------------------
RIM_OD = 141.0              # outside diameter at the rim, calipers, 2026-12-19 (images/rim-diameter-calipers.jpg:
                            #   the beam reads just over 140; the display is not legible in the photo, so ±2).
                            #   Used only as the radius of the plate's back. The inside wall is smaller by two
                            #   wall thicknesses (unmeasured); over the plate's 44 mm chord that leaves the
                            #   middle about 0.5 mm off the wall, which the flexible basket takes up

# --- choices (not measurements; say why) -----------------------------------------------------
PLATE_WIDTH = 44.0          # along the wall: room for two cord holes and a hook outside each
PLATE_HEIGHT = 14.0         # covers two or three rows of weave
PLATE_THICKNESS = 3.0       # PETG; ~10 N of cord pull per anchor, shared by two holes
PLATE_CORNER = 4.0          # radius of the top corners, seen from the front (the bottom edge stands on the bed)
CORD_HOLE = 3.5             # through the plate, for cord of 2-3 mm
CORD_HOLE_SPACING = 22.0    # centre to centre. Two points this far apart stop the plate turning on the wall
HOOK_WIDTH = 7.0            # along the wall
HOOK_INSET = 1.5            # from the plate's end to the hook's outer side
HOOK_THICKNESS = 2.2        # short and thick: the hook does not need to spring. Gravity holds the bag
HOOK_POCKET = 2.0           # gap between hook and plate at the bottom, where the tucked bag edge sits
HOOK_ENTRANCE = 1.0         # the narrowed gap at the top. Narrower than the pocket, so a tucked edge does not
                            #   ride out; not under 0.8, the smallest gap the printer makes reliably
                            #   (methods/cad-in-code.md)
HOOK_TOP_BELOW_PLATE = 1.0  # the hook's top, below the plate's top edge
HOOK_POCKET_FLOOR = 2.5     # solid material under the pocket, above the plate's bottom edge
