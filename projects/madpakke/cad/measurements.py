"""Every dimension of the test rig, mm. z = 0 is the top of the sliding floor, the slide pulls toward -y."""

# --- not yet measured: the rig exists to find these (inventory/to-measure.md) ---------
BREAD_LENGTH = BREAD_WIDTH = BREAD_THICKNESS = None
CUT_FORCE_BUTTER = CUT_FORCE_CHEESE = None      # N at the pull tab
CRIMP_FORCE = None                              # N on the 60 mm jaw for a seam that holds
# No part reads them: the rig is adjustable where they would matter.

# --- choices ------------------------------------------------------------------------
SLICES = {"butter": 0.8, "cheese": 3.0}   # same as the machine
OPENING = (80.0, 64.0)     # food well, same as the machine; cut the food to about 78 x 62
WELL_HEIGHT = 45.0         # half of the machine: shorter print, same cut
FLOOR = 3.0                # The machine has 2.0, which sags too much in PLA (see checks.py)
STROKE = 72.0              # wire travels from behind the well to past its front wall
PLATE = 2.4                # plate that carries the food behind the wire
RAMP = 1.0                 # food rides up this much behind the wire, 1.2 in the machine
WIRE_SLOT = 0.8            # smallest gap that survives printing; takes any wire up to about 0.6
RUNNER = 8.0
LEG = 8.0
TABLE = 43.0               # floor top to table: room for bread, tray and packing
JAW = (60.0, 8.0)          # length; land width as in the machine (whose jaw is 144 long)
RIDGE = (2.0, 0.8)         # pitch, height: 5 line widths per ridge
