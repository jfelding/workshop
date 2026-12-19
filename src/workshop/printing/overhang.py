"""Where a sliced job prints over air: overhang area per layer, read from Bambu Studio's G-code.

The slicer labels each stretch of extrusion with `; FEATURE: <name>` and its width with `; LINE_WIDTH: <mm>`.
Two features have nothing below them: `Overhang wall` (a perimeter that sticks out past the layer below) and
`Bridge` (lines spanning a gap). Their area in a layer is the length of those moves times their line width,
the footprint of the plastic laid over air. Layers start at `; CHANGE_LAYER`, with `; Z_HEIGHT:` after it, and
`M73 P<percent> R<minutes left>` carries the slicer's own time estimate, so the time into the print of a layer
is the minutes left at layer 1 minus those left at that layer (to the minute; the start routine excluded).

The markers were read from P3C jobs sliced by Bambu Studio 02.09.02.65 (2026-12-19).
"""
import math
from pathlib import Path

FEATURES = ("Overhang wall", "Bridge")
#: A layer with at least this much area over air is "big": about a 10 × 10 mm patch with nothing under it, or a
#: 220 mm run of 0.45 mm overhang wall. A judgement, not a measured limit: worth a look in the camera, not a fault.
THRESHOLD_MM2 = 100.0


def _arc_length(x0, y0, x1, y1, i, j, clockwise):
    cx, cy = x0 + i, y0 + j
    r = math.hypot(i, j)
    a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
    sweep = (a0 - a1) if clockwise else (a1 - a0)
    sweep %= 2 * math.pi
    return r * (sweep or 2 * math.pi)              # same start and end: a full circle


def layers(lines):
    """One dict per layer: `layer` (from 1), `z` mm, `mm2` over air and `remaining_min` at its start (or None)."""
    out, layer, feature, width = [], None, "", 0.0
    x = y = 0.0
    relative, remaining = False, None
    for line in lines:
        if line.startswith(";"):
            if line.startswith("; CHANGE_LAYER"):
                layer = {"layer": len(out) + 1, "z": None, "mm2": 0.0, "remaining_min": remaining}
                out.append(layer)
            elif line.startswith("; Z_HEIGHT:") and layer is not None:
                layer["z"] = float(line.split(":", 1)[1])
            elif line.startswith("; FEATURE:"):
                feature = line.split(":", 1)[1].strip()
            elif line.startswith("; LINE_WIDTH:"):
                width = float(line.split(":", 1)[1])
            continue
        word = line.split(";")[0].split()
        if not word:
            continue
        cmd = word[0]
        if cmd in ("G90", "G91"):
            relative = cmd == "G91"
            continue
        if cmd == "M73":
            r = next((w[1:] for w in word[1:] if w[0] == "R"), None)
            if r is not None and r.isdigit():
                remaining = int(r)
                if layer is not None and layer["remaining_min"] is None:
                    layer["remaining_min"] = remaining
            continue
        if cmd not in ("G0", "G1", "G2", "G3"):
            continue
        args = {w[0]: float(w[1:]) for w in word[1:] if w[0] in "XYEIJ" and len(w) > 1}
        nx = x + args.get("X", 0.0) if relative else args.get("X", x)
        ny = y + args.get("Y", 0.0) if relative else args.get("Y", y)
        if layer is not None and feature in FEATURES and args.get("E", 0.0) > 0:
            if cmd in ("G2", "G3") and ("I" in args or "J" in args):
                length = _arc_length(x, y, nx, ny, args.get("I", 0.0), args.get("J", 0.0), cmd == "G2")
            else:
                length = math.hypot(nx - x, ny - y)
            layer["mm2"] += length * width
        x, y = nx, ny
    return out


def first_big(gcode, threshold=THRESHOLD_MM2):
    """The first layer with at least `threshold` mm² over air and the largest layer, from a G-code file.

    {"first": layer dict or None, "largest": layer dict or None, "minutes_in": minutes into the print at the
    first big layer (None without M73 R)}. A layer dict is as `layers` returns it.
    """
    text = Path(gcode).read_text(errors="replace").splitlines()
    all_layers = layers(text)
    over = [L for L in all_layers if L["mm2"] > 0]
    largest = max(over, key=lambda L: L["mm2"]) if over else None
    first = next((L for L in all_layers if L["mm2"] >= threshold), None)
    minutes = None
    if first and all_layers and all_layers[0]["remaining_min"] is not None and first["remaining_min"] is not None:
        minutes = all_layers[0]["remaining_min"] - first["remaining_min"]
    return {"first": first, "largest": largest, "minutes_in": minutes}
