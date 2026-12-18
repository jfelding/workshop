#!/bin/sh
# Every check this project has; exits non-zero on the first failure. Run it before committing (CI does not).
set -e
cd "$(dirname "$0")"
uv run python cad/screw.py           # screw + checks.json (walls, overhangs, mesh, layers)
uv run python cad/thread_gauges.py   # gauges + checks-thread_gauges.json
uv run ws-check-pictures .   # every part has a picture and the README shows it
