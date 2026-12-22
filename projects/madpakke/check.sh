#!/bin/sh
# Every check; exits non-zero on the first failure.
set -e
cd "$(dirname "$0")"
uv run python cad/rig.py
uv run python cad/checks.py
uv run ws-check-pictures .
