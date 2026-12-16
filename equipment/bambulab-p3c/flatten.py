"""Flatten a Bambu Studio system preset into one CLI-ready JSON file.

Bambu Studio's stock presets inherit from parents (`inherits`) and pull G-code blocks from
template files (`include`). Its command line wants one complete file per preset. This merges
the chain, child over parent, and keeps `inherits` and `compatible_printers`, which the
slicer uses to check that process and filament belong to the machine.

    python3 flatten.py machine  "Bambu Lab P3C 0.4 nozzle"   profiles/pla-standard-0.4/machine.json
    python3 flatten.py process  "0.20mm Standard @BBL P3C"   profiles/pla-standard-0.4/process.json
    python3 flatten.py filament "Bambu PLA Basic @BBL P3C"   profiles/pla-standard-0.4/filament.json
"""
import json
import sys
from pathlib import Path

ROOT = Path("/Applications/BambuStudio.app/Contents/Resources/profiles/BBL")


def _index(kind):
    """Preset name -> file, for every preset of this kind (files are not always named after the preset)."""
    out = {}
    for f in (ROOT / kind).rglob("*.json"):
        try:
            out[json.loads(f.read_text())["name"]] = f
        except (KeyError, ValueError):
            pass
    return out


def flatten(kind, name, index=None):
    index = index or _index(kind)
    if name not in index:
        raise SystemExit(f"no {kind} preset named {name!r} under {ROOT / kind}")
    own = json.loads(index[name].read_text())
    merged = {}
    if own.get("inherits"):
        merged.update(flatten(kind, own["inherits"], index))
    for inc in own.get("include", []):
        merged.update({k: v for k, v in flatten(kind, inc, index).items()
                       if k not in ("name", "type", "instantiation", "inherits", "from", "setting_id")})
    merged.update(own)
    merged.pop("include", None)
    return merged


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    kind, name, out = sys.argv[1:]
    flat = flatten(kind, name)
    flat["from"] = "system"
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(flat, indent=4, sort_keys=True, ensure_ascii=False) + "\n")
    print(f"{out}: {len(flat)} keys")
