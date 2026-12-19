"""exports/preview.png: the bumper with the 0.2 mm-clearance plate slid home, back up as the phone lies on a table.

    uv run python cad/assembly.py
"""
import tempfile
from pathlib import Path

from build123d import export_stl

from workshop.cad.preview import preview

import xa
from plate import gaps

OUT = Path(__file__).parents[1] / "exports"


def main():
    b = xa.Bumper()
    whole = xa.bumper(b) + xa.plate(b, gaps()["plate_c20"], bump=False)
    with tempfile.TemporaryDirectory() as d:
        stl = Path(d) / "bumper_with_plate.stl"
        export_stl(whole.translate((0, 0, -b.zf)), str(stl), tolerance=0.02, angular_tolerance=0.2)
        preview(stl, OUT / "preview.png")


if __name__ == "__main__":
    main()
