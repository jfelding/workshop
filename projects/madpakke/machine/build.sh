#!/bin/bash
# Checks run side by side, then the STEP file and the 3D page are written to exports/ (git-ignored).
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); mkdir -p exports
uv venv -q -p 3.12 "$T/v"; P="$T/v/bin/python"; uv pip install -q -p "$P" cadquery numpy manifold3d
(cd "$T" && npm init -y >/dev/null && npm i --silent three esbuild)
$P motion.py | tee results.txt; $P cache.py
$P check.py 60 >"$T/a" & $P check.py 40 dense >"$T/b" & $P check_drive.py >"$T/c" & $P check_food.py >"$T/d" & $P audit_print.py >"$T/e" & wait
cat "$T"/[abcde] | tee -a results.txt
cp viewer.js "$T/"; (cd "$T" && node_modules/.bin/esbuild viewer.js --bundle --minify --format=iife --outfile=v.js --log-level=error)
$P export_view.py "$T/v.js" exports/machine-3d.html; $P export_step.py exports
