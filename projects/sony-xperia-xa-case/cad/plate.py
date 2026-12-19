"""The blank backplate in three rail clearances, printed outer face down, and its artwork boundary.

    uv run python cad/plate.py      # exports/plate_c00, plate_c20, plate_c40 (.stl .step .png) and artwork.{svg,dxf}

The name gives the total rail clearance in hundredths of a mm. The P3C's plate-to-rail sliding fit is not
measured (workshop.fits raises Uncharacterised), so the coupons pick one; plate_c20 is the first guess.
"""
from pathlib import Path

from build123d import Axis

from workshop.cad.checks import fits_bed, overhangs
from workshop.cad.export import export
from workshop.fits import process, slot_for

import measurements as m
import xa
from artwork import write_artwork

OUT = Path(__file__).parents[1] / "exports"
BED = (256, 256, 260)   # Bambu Lab P3C
PROCESS = process("bambulab-p3c", "petg", 0.4)


def gaps():
    """{name: model gap per side}. slot_for adds the P3C's measured PETG shrink for a straight opening."""
    if PROCESS.printed_slide is None:   # what workshop.fits would raise Uncharacterised for
        print("P3C PETG plate-to-rail sliding fit is not measured: exporting three clearances for the coupons")
    return {f"plate_c{round(c * 100):02d}": round((slot_for(0, c, PROCESS)) / 2, 3) for c in m.SLIDE_CLEARANCES}


def printed(p, b):
    """Plate in print orientation: turned over about the long axis, outer face on the bed."""
    return p.rotate(Axis.X, 180).translate((0, 0, b.zt))


def main():
    b = xa.Bumper()
    for name, g in gaps().items():
        part = printed(xa.plate(b, g), b)
        assert fits_bed(part, BED)
        o = overhangs(part)
        print(f"{name}: modelled gap {g} mm a side, overhang {o['steeper_than_45_mm2']:.0f} mm²")
        export(name, part, OUT)
    write_artwork(b, OUT)


if __name__ == "__main__":
    main()
