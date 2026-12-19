"""Every physical dimension of the plant-basket anchor, in mm. The only place one is written down.

The basket is a twined seagrass basket (images/). The anchor sits on its inside wall. By design, nothing on it
depends on the wall's thickness, the weave pitch, the cord or the bag (log/decisions.md, 2026-12-19).
"""

# --- measured --------------------------------------------------------------------------------
RIM_OD = 141.0              # outside diameter at the rim, calipers, 2026-12-19 (images/rim-diameter-calipers.jpg:
                            #   the beam reads just over 140; the display is not legible in the photo, so ±2).
                            #   Used only as the radius of the plate's back. The inside wall is smaller by two
                            #   wall thicknesses (unmeasured); over the plate's 28 mm chord that leaves the
                            #   middle about 0.2 mm off the wall, which the flexible basket takes up

# --- choices (not measurements; say why) -----------------------------------------------------
PLATE_WIDTH = 28.0          # along the wall. Wide enough to spread the cord's pull over several stakes of the
                            #   weave, small enough to hide behind the bag
PLATE_THICKNESS = 3.0       # PETG; carries the ~10 N of cord pull per anchor with a large margin
PLATE_HEIGHT = 36.0         # bag clip at the top, two cord slots below it
CLIP_LENGTH = 12.0          # depth of the V that pinches the bag's edge
CLIP_MOUTH = 2.0            # the V opens 2 mm at the top and closes to nothing, so it grips any bag (folded
                            #   any number of times) somewhere along its depth, without measuring the film
CLIP_THICKNESS = 1.8        # the tongue: stiff enough to pinch, springs a little to let the film in
CLIP_ROOT = 5.0             # the tongue's root blends into the plate over this height
CORD_SLOT_LENGTH = 12.0     # along the wall. Two strands of cord up to ~3 mm sit side by side in each slot
CORD_SLOT_HEIGHT = 5.0      #   (a girth hitch puts both strands through both slots)
CORD_BAR = 4.0              # the web between the slots that the cord is hitched around
SLOT_GAP_BELOW_CLIP = 2.0   # plate between the tongue's root and the upper slot
