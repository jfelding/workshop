"""Every physical dimension of aeropress-accessories, in mm (volumes in ml). The only place one is written down.

Parts read values through workshop.measure.mm(), which refuses to build on None.
"""

# --- reported by other owners, NOT measured on our AeroPress ----------------------------
# The owner chose to print from these and reprint if they are off (log/decisions.md, 2026-12-25).
# Sources in log/journal.md. Replace with our own numbers when someone measures.
CLASSIC_BORE = 49.8             # plunger's inside diameter; two other owners say 50
CLASSIC_DEPTH = 108.0           # to where the bore starts to narrow; another owner says 117.2
GO_BORE = 51.6                  # others say 51.5 and 52
GO_DEPTH = 96.5                 # one source only
SCOOP_ML = 30.0                 # the Go's scoop, level (ro-che.info); the classic's is said to hold the same

# --- choices (not measurements; say why) ------------------------------------------------
BORE_GAP = 0.8                  # on the diameter. PETG outsides have printed 0.05-0.3 under (materials/fits.md),
                                # so expect 0.85-1.1: loose enough to slide out, close enough not to rattle much
DEPTH_MARGIN = 3.0              # room left under the stack, because the depths are uncertain
WALL = 1.2                      # three 0.4 mm lines: thin, but a closed PETG tube this size should feel solid
FLOOR = 1.2                     # six 0.2 mm layers; also the lid of the container below

LUG_DEPTH = 1.1                 # how far a lug stands out; two lugs overlap by this less JOINT_GAP
LUG_CREST = 0.8                 # two lines wide at the tip; flanks are 45 degrees, so both print unsupported
LUG_ARC = 50.0                  # degrees, three per ring: leaves 70 degree gaps for the other part's lugs to drop in
LUG_LEAD = 9.0                  # rise per full turn. Shallow enough to stay shut, steep enough to take up 0.3 mm in 12 degrees
JOINT_GAP = 0.3                 # radial, between a lug's tip and the opposite wall
LUG_PLAY = 0.05                 # axial, lugs to lugs when shut: the seat must touch first

CAP_DIAMETER = 60.0             # about 5 mm wider than the bore on each side: it cannot go in
CAP_THICKNESS = 4.0             # what stands proud of the plunger
CAP_UNDERCUT = 2.0              # 45 degree bevel under the edge, for a fingernail

# --- grinder adapter: read off other people's working models, NOT off our own parts -----
# Cup = 1Zpresso Q-air catch cups by Alexander Pieman (Printables 999920 and 910856; both have this neck).
CUP_NECK = 43.94                # outside diameter between the threads
CUP_BORE = 40.18                # the grounds fall through this; the whole cup is this wide inside
CUP_NECK_HEIGHT = 11.0          # shoulder to rim
CUP_THREAD_OD = 45.48           # over the crest
CUP_THREAD_PITCH = 4.0          # right-handed, one start
CUP_THREAD_FROM = 2.42          # centre of the thread above the shoulder where it begins
CUP_THREAD_DEGREES = 535.4      # about one and a half turns
CUP_THREAD_ROOT = 0.99          # tooth width at the neck
CUP_THREAD_CREST = 0.72         # tooth width at the tip
CUP_SHOULDER = 46.96            # what the grinder's edge comes down on
# C2 = Timemore C2 AeroPress adapter by survivalpanda (Thingiverse 5162300), printed in PETG by its author.
C2_SOCKET = 64.0                # slips over the chamber; the Whirly adapter (MakerWorld 3814257) has 63.8
C2_SKIRT = 69.0                 # goes inside the flange at the filter end
C2_SKIRT_DEPTH = 13.0
C2_LUG_OD = 73.8                # four lugs that lock under the flange as the filter cap's do
C2_LUG_ARC = 40.0               # degrees
C2_LUG_LOW = 3.0                # lug height where it enters, and where it ends up tight
C2_LUG_HIGH = 3.6
CHAMBER_OD = 63.0               # the Whirly adapter's page: "63 mm chamber with 3 mm walls"
CHAMBER_WALL = 3.0
ADAPTER_CONE = 2.1              # choice: wall of the 45 degree cone, square to it (five lines; the C2's is 1.8)
