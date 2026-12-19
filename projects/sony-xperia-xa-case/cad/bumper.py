"""The bumpers, printed screen side down: the drop-in one (the plate lies on the phone, no supports), a tight
drop-in one, the sliding one and its spare with a looser cavity.

The tight drop-in one closes the c20 plate's printed gap (the pocket made for plate_c00) and adds STIFF_BAND
round the long sides, for plates already printed that pop out of the first one.

    uv run python cad/bumper.py     # writes exports/bumper_dropin*.*, bumper.* and bumper_loose.* (.stl .step .png)
"""
from pathlib import Path

from workshop.cad.checks import fits_bed, overhangs
from workshop.cad.export import export

import measurements as m
import xa
from plate import gaps

OUT = Path(__file__).parents[1] / "exports"
BED = (256, 256, 260)   # Bambu Lab P3C, equipment/bambulab-p3c


def printed(b):
    """Bumper `b` in print orientation: the screen-side lip on the bed."""
    return xa.bumper(b).translate((0, 0, -b.zf))


def main():
    g = gaps()
    tight = xa.Bumper(dropin=True, inset=g["plate_c20"] - g["plate_c00"], seat=0.0, band=m.STIFF_BAND)
    for name, b in (("bumper_dropin", xa.Bumper(dropin=True)), ("bumper_dropin_tight", tight), ("bumper", xa.Bumper()),
                    ("bumper_loose", xa.Bumper(m.LOOSE_EXTRA, m.LOOSE_EXTRA_DEPTH))):
        part = printed(b)
        assert fits_bed(part, BED)
        o = overhangs(part)
        print(f"{name}: cavity {b.L:.1f} × {b.W:.1f} × {b.D:.1f}, wall {b.wall:.2f}, {b.zt - b.zf:.1f} thick, "
              f"overhang {o['steeper_than_45_mm2']:.0f} mm² (flat {o['flat_ceilings_mm2']:.0f})")
        export(name, part, OUT)


if __name__ == "__main__":
    main()
