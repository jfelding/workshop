#!/bin/sh
# Every check this project has; exits non-zero on any failure. Run it before committing (CI does not).
cd "$(dirname "$0")" || exit 1
uv run python cad/container.py classic & a=$!      # the parts are independent, so build them side by side
uv run python cad/container.py go & b=$!
uv run python cad/grinder_adapter.py & c=$!
wait $a; ra=$?
wait $b; rb=$?
wait $c; rc=$?
[ $ra = 0 ] && [ $rb = 0 ] && [ $rc = 0 ] || exit 1
cp exports/stack_classic.png exports/preview.png
uv run ws-check-pictures .   # every part has a picture and the README shows it
