"""The test rig: every part in its assembled place. Run to export all parts in print orientation."""
from pathlib import Path

from build123d import Axis, Face, Plane, Pos, Wire, extrude
from workshop.cad.export import export, export_many
from workshop.cad.geometry import box, cylinder, prism_yz, teardrop
from workshop.cad.preview import preview
from workshop.fits import clearance, pilot, process
from workshop.measure import dims

import measurements as m

dim = dims(m)
OUT = Path(__file__).parents[1] / "exports"
PROCESS = process("neptune-3-pro", "pla", 0.4)   # the only printer with measured PLA fits
BED = (220, 220, 270)
SLIDE = PROCESS.printed_slide                    # 0.5 total between sliding printed parts
SIDE = PROCESS.min_gap / 2                       # 0.4 each side
TAP, THRU = pilot("M3", PROCESS), clearance("M3")

HX, HY = (v / 2 for v in dim("OPENING"))
FL, T_RUN, STROKE = dim("FLOOR"), dim("RUNNER"), dim("STROKE")
FOOT = (43.0, 57.0)                  # |x| of cutter feet, outside the food
RUN = (51.4, 61.0)                   # |x| of runners; bread up to 100 wide passes between
R0, R1 = -38.0, 104.0                # runner ends in y
WALL0 = RUN[1] + SIDE
WALL1 = WALL0 + dim("LEG")
TOP = 5.0                            # underside of the frame
SX, STOP_Y, STOP_Z = 54.0, 10.0, -FL - T_RUN / 2
FLOOR_SCREWS, CUT_SCREWS, FRAME_SCREWS = (-30.0, 26.0), (48.0, 84.0), (-35.0, 35.0)
WIRE_Y = 37.1
CLAMP_X = 53.0                       # Ø7 washer clears the bread inside and the leg lip outside


def clamp_z(t):
    return (t + dim("RAMP") - FL) / 2 + 0.3


def sbox(k, x0, x1, *r):
    return box(*sorted((k * x0, k * x1)), *r)


def runner(k):
    p = sbox(k, *RUN, R0, R1, -FL - T_RUN, -FL)
    p -= sbox(k, 57, 62, STOP_Y - 1.7, STOP_Y + STROKE + 1.7, STOP_Z - 1.8, STOP_Z + 1.8)
    for y in FLOOR_SCREWS + CUT_SCREWS:
        p -= cylinder(TAP / 2, 20, "z", (k * SX, y, -7))
    return p


def floor():
    p = box(-FOOT[1], FOOT[1], R0, 34, -FL, 0) + box(-15, 15, -95, R0, -FL, 0)
    p -= cylinder(4, 10, "z", (0, -86, 0))          # hook of a luggage scale
    for k in (-1, 1):
        for y in FLOOR_SCREWS:
            p -= cylinder(THRU / 2, 10, "z", (k * SX, y, 0))
    return p


def cutter(t):
    """Carries the wire at height t over the floor, and the food behind it."""
    top, g = t + dim("RAMP"), dim("WIRE_SLOT") / 2
    under = top - dim("PLATE")
    p = prism_yz([(38.2, t - .2), (38.2, t + .2), (39, top), (R1, top), (R1, under), (42, under)], -FOOT[0] - 1, FOOT[0] + 1)
    for k in (-1, 1):
        p += sbox(k, *FOOT, 36, R1, -FL, top)
    # the slot's lower side slopes 45 degrees: it is the roof in print, and tension seats the wire at the narrow end
    p -= prism_yz([(35, t + g), (37.5, t + g), (37.5, t - g), (35, t - g - 2.5)], -60, -FOOT[0] + 1)
    p -= prism_yz([(35, t + g), (37.5, t + g), (37.5, t - g), (35, t - g - 2.5)], FOOT[0] - 1, 60)
    for k in (-1, 1):
        side = Face(Wire.make_polygon([(k * x, 30, z) for x, z in ((55.5, t + g), (58, t + g), (58, t - g - 2.5), (55.5, t - g))], close=True))
        p -= extrude(side, amount=80, dir=(0, 1, 0))
        # wire clamp screw + washer; the part prints upside down, so the roof points down here
        p -= teardrop(TAP, 22, "y", (0, 0, 0), up="z").rotate(Axis.Y, 180).translate((k * CLAMP_X, R1, clamp_z(t)))
        for y in CUT_SCREWS:
            p -= cylinder(THRU / 2, 30, "z", (k * SX, y, 0))
    return p


def leg(k):
    if k > 0:
        return leg(-1).mirror(Plane.YZ)      # so the screw-hole roofs point away from the bed on both
    p = sbox(k, WALL0, WALL1, -75, 106, -dim("TABLE"), TOP)
    p += sbox(k, RUN[0], WALL0, -75, 106, -FL - T_RUN - 5, -FL - T_RUN)          # ledge
    p += sbox(k, FOOT[1] + SIDE, WALL0, -75, 106, -FL + SLIDE, TOP)              # lip holds the slide down
    p -= cylinder(TAP / 2, 30, "x", (k * WALL1, STOP_Y, STOP_Z))
    for y in FRAME_SCREWS:
        p -= teardrop(TAP, 24, "z", (k * 64, y, TOP), up="x" )
    return p


def frame():
    w = 3
    p = box(-WALL1, WALL1, -45, 45, TOP, TOP + 7) + box(-HX - w, HX + w, -HY - w, HY + w, TOP, TOP + dim("WELL_HEIGHT"))
    p -= box(-HX, HX, -HY, HY, 0, 99)
    for k in (-1, 1):
        p -= sbox(k, 50, FOOT[1] + SIDE, -50, 50, TOP - 1, TOP + 3.5)            # screw heads pass here
        for y in FRAME_SCREWS:
            p -= cylinder(THRU / 2, 40, "z", (k * 64, y, TOP))
    return p


def follower():
    """Drops into the well on top of the food; fill with coins and weigh it."""
    z = TOP + 12
    return box(-HX + 1, HX - 1, -HY + 1, HY - 1, z, z + 25) - box(-HX + 3, HX - 3, -HY + 3, HY - 3, z + 3, z + 30)


def tray():
    z = -dim("TABLE")
    return box(-50, 50, -50, 53, z, z + 3) + box(-50, 50, 50, 53, z, z + 9) + box(-15, 15, -95, -50, z, z + 3)


def crimp_jaw():
    """Print two of the same: turned half round about its length, the ridges of one fill the other's grooves."""
    (length, land), (pitch, h) = dim("JAW"), dim("RIDGE")
    pts = [(-land / 2 + i * pitch / 4, h / 2 * (0, 1, 0, -1)[i % 4]) for i in range(int(4 * land / pitch) + 1)]
    prof = [(u, v, 0) for v, u in pts] + [(-4, land / 2, 0), (-4, 10, 0), (-14, 10, 0), (-14, -10, 0), (-4, -10, 0), (-4, -land / 2, 0)]
    return extrude(Face(Wire.make_polygon(prof, close=True)), amount=length, dir=(0, 0, 1))


def slide(t):
    return {"runner L": runner(-1), "runner R": runner(1), "floor": floor(), "cutter": cutter(t)}


def fixed():
    return {"leg L": leg(-1), "leg R": leg(1), "frame": frame(), "tray": tray()}


def on_bed(p):
    b = p.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * p


def printable():
    """name -> (solid in print orientation, how many)"""
    out = {
        "runner_left": (on_bed(runner(-1).rotate(Axis.Y, 90)), 1),
        "runner_right": (on_bed(runner(1).rotate(Axis.Y, -90)), 1),
        "floor": (on_bed(floor()), 1),
        "leg_left": (on_bed(leg(-1).rotate(Axis.Y, -90)), 1),
        "leg_right": (on_bed(leg(1).rotate(Axis.Y, 90)), 1),
        "frame": (on_bed(frame()), 1),
        "follower": (on_bed(follower()), 1),
        "tray": (on_bed(tray()), 1),
        "crimp_jaw": (on_bed(crimp_jaw()), 2),
    }
    for n, t in dim("SLICES").items():
        out[f"cutter_{n}"] = (on_bed(cutter(t).rotate(Axis.X, 180)), 1)
    return out


if __name__ == "__main__":
    for n, (p, _) in printable().items():
        export(n, p, OUT, tolerance=0.02, angular_tolerance=0.2)
    t = dim("SLICES")["cheese"]
    parts = [Pos(0, -40, 0) * p for p in slide(t).values()] + list(fixed().values()) + [follower()]
    stl = export_many("preview", [s for p in parts for s in p.solids()], OUT, tolerance=0.05)
    stl.unlink()
