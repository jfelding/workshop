"""The blank backplate in three rail clearances, printed outer face down, and its artwork boundary.

    uv run python cad/plate.py      # exports/plate_c00, plate_c20, plate_c40 (.stl .step .png) and artwork.{svg,dxf},
                                    # and for the drop-in bumper plate_dropin, plate_dropin_thin and shim_020/040/060

The name gives the total rail clearance in hundredths of a mm. The P3C's plate-to-rail sliding fit is not
measured (workshop.fits raises Uncharacterised), so the coupons pick one; plate_c20 is the first guess.
The drop-in plates use plate_c20's gap. If the real phone rattles, a shim goes between plate and phone; if it is
tight, plate_dropin_thin gives it THIN_PLATE_TRIM more room.
"""
from pathlib import Path

from build123d import Axis

from workshop.cad.geometry import box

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
    d = xa.Bumper(dropin=True)
    g = gaps()["plate_c20"]
    thin = xa.plate(d, g) - box(d.x0 - 1, d.x1 + 1, d.y0 - 1, d.y1 + 1, d.zb - 1, d.zb + m.THIN_PLATE_TRIM)
    parts = {"plate_dropin": printed(xa.plate(d, g), d), "plate_dropin_thin": printed(thin, d)}
    parts.update({f"shim_{round(t * 100):03d}": xa.shim(d, t).translate((0, 0, t - d.zb)) for t in m.SHIMS})
    for name, part in parts.items():
        assert fits_bed(part, BED) and len(part.solids()) == 1
        print(f"{name}: {part.bounding_box().size.Z:.1f} mm thick, {part.volume * 1.27e-3:.1f} g PETG")
        export(name, part, OUT)


if __name__ == "__main__":
    main()
