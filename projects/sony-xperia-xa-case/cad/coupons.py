"""Fit coupons for the rails and detent, and an optional dummy phone. Each prints the way the real part does.

    uv run python cad/coupons.py    # exports/rail_coupon, plate_coupons, dummy_phone (.stl .step .png)

- rail_coupon: the bottom 33 mm of the bumper from z 7 up: wall, rear lip overhang, rails, detent grooves,
  lead-in. Screen side down like the bumper, with a bar across the open end so it stays square.
- plate_coupons: the bottom 35 mm of each plate variant, face down. Notches on the cut end say which:
  1 = plate_c00, 2 = plate_c20, 3 = plate_c40.
- dummy_phone: the phone's published size (143.6 × 66.8 × 7.9) with the vendor's corner and edge radii less the
  vendor clearance. Optional: it shows the bumper is printed to size, not that the real phone fits.
"""
from pathlib import Path

from build123d import Axis, fillet

from workshop.cad.checks import fits_bed
from workshop.cad.export import export, export_many
from workshop.cad.geometry import box, cylinder
from workshop.measure import dims

import measurements as m
import xa
from bumper import BED
from plate import gaps, printed as plate_printed

dim = dims(m)
OUT = Path(__file__).parents[1] / "exports"
RAIL_LENGTH = 33.0     # past TAIL_FREE by 21 mm: enough dovetail to feel the fit and rattle
PLATE_LENGTH = 35.0
RAIL_FROM_Z = 7.0      # the top of the side slots: 1 mm of wall under the rear lip, so the lip prints as the overhang it is in the bumper
BAR = 3.0


def rail_coupon(b):
    body = xa.bumper(b) & box(b.x0 - 1, b.x0 + RAIL_LENGTH, b.y0 - 1, b.y1 + 1, RAIL_FROM_Z, b.zt + 1)
    body += box(b.x0 + RAIL_LENGTH - BAR, b.x0 + RAIL_LENGTH, b.y0 + 0.6, b.y1 - 0.6, RAIL_FROM_Z, b.zb)
    return body.translate((0, 0, -RAIL_FROM_Z))


def plate_coupon(b, gap, n):
    end = b.x0 + PLATE_LENGTH
    p = xa.plate(b, gap) & box(b.x0 - 1, end, b.y0, b.y1, b.zb - 1, b.zt + 1)
    mid = (b.y0 + b.y1) / 2
    for i in range(n):
        p -= cylinder(1.0, 5, 'z', (end, mid + (i - (n - 1) / 2) * 4, b.zt))
    return plate_printed(p, b)


def dummy_phone(b):
    """The phone at its published size, centred in the cavity, printed back down."""
    cl = (b.L - dim('PHONE_LENGTH')) / 2, (b.W - dim('PHONE_WIDTH')) / 2
    r = dim('CAVITY_CORNER_R') - min(cl)
    p = xa.rrect(b.cx0 + cl[0], b.cx1 - cl[0], b.cy0 + cl[1], b.cy1 - cl[1], r, 0, dim('PHONE_THICKNESS'))
    return fillet(p.edges().group_by(Axis.Z)[0], dim('FRONT_EDGE_R') - min(cl))


def main():
    b = xa.Bumper()
    rc = rail_coupon(b)
    assert fits_bed(rc, BED)
    export("rail_coupon", rc, OUT)
    coupons = [plate_coupon(b, g, i + 1).translate((0, i * 72.0, 0)) for i, g in enumerate(gaps().values())]
    export_many("plate_coupons", coupons, OUT)
    d = dummy_phone(b).rotate(Axis.X, 180)
    export("dummy_phone", d.translate((0, 0, -d.bounding_box().min.Z)), OUT)


if __name__ == "__main__":
    main()
