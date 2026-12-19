#!/bin/sh
# Every check this project has; exits non-zero on the first failure. Run it before committing (CI does not).
set -e
cd "$(dirname "$0")"
uv run python cad/bumper.py     # bumper, bumper_loose
uv run python cad/plate.py      # plate_c00, plate_c20, plate_c40, artwork.svg/.dxf
uv run python cad/coupons.py    # rail_coupon, plate_coupons, dummy_phone
uv run python cad/artplates.py  # art_voronoi, art_hexfade, art_waves, art_chevrons (cut-through patterns)
uv run python cad/assembly.py   # preview.png
uv run python cad/check.py      # checks.json, sections.png; fails on any check
uv run ws-check-pictures .      # every part has a picture and the README shows it
