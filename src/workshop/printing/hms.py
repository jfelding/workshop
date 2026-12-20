"""What the P3C's HMS and print-error codes mean: Bambu Studio's own tables, read at runtime, plus our verdicts.

Bambu Studio keeps the text it shows in its *Assistant (HMS)* panel in JSON files on this machine:

    macOS  ~/Library/Application Support/BambuStudio/hms/{cloud,local}/hms_<lang>_<model>.json
    Linux  ~/.config/BambuStudio/hms/{cloud,local}/hms_<lang>_<model>.json

or a copied folder named by the environment variable BAMBU_HMS_DIR. Each file holds `data.device_hms.<lang>`
(HMS codes, 16 hex digits) and `data.device_error.<lang>` (print_error codes, 8 hex digits), a list of
`{"ecode": ..., "intro": ...}`, and a `ver` stamp. `<model>` is the start of the printer's serial number (331 for
our P3C, checked 2026-12-20). `local/` comes with Studio; `cloud/` is what Studio fetched for a connected printer.

The tables carry no licence, so none of their text is in git: this module reads them where Studio left them.
Their text is treated as untrusted (control characters removed, length capped); the web page escapes it again.

Our own verdicts ("harmless", "stop and tell the person") are in `hms_notes.py`. Neither changes what `watch`
counts as a stop: meanings inform the person, they do not decide.
"""
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

from workshop.printing.hms_notes import NOTES

ENV = "BAMBU_HMS_DIR"
STUDIO_DIRS = (Path("~/Library/Application Support/BambuStudio/hms"), Path("~/.config/BambuStudio/hms"))
MAX_FILE_BYTES = 32 * 1024 * 1024
MAX_TEXT = 400
NO_TABLES = "meaning unknown (no Bambu Studio HMS tables found)"
NOT_LISTED = "meaning unknown (not in Bambu Studio's HMS tables)"
_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f  ​-‏‪-‮⁦-⁩]+")
_cache = {}


@dataclass(frozen=True)
class Table:
    path: Path
    model: str
    origin: str          # "cloud" or "local" (or the folder name, for a copy)


def roots():
    """Folders that may hold Studio's tables: BAMBU_HMS_DIR when set (and only it), else Studio's own."""
    if os.environ.get(ENV):
        return [Path(os.environ[ENV]).expanduser()]
    return [p.expanduser() for p in STUDIO_DIRS]


def tables(lang="en", root_dirs=None):
    """Every `hms_<lang>_<model>.json` under the roots (directly, or in their cloud/ and local/ folders)."""
    found = []
    for root in root_dirs if root_dirs is not None else roots():
        for path in sorted({*root.glob(f"hms_{lang}_*.json"), *root.glob(f"*/hms_{lang}_*.json")}):
            model = path.stem[len(f"hms_{lang}_"):]
            origin = path.parent.name if path.parent != root else root.name
            found.append(Table(path, model, origin))
    return found


def _read(path, lang):
    """{'ver': int, 'device_hms': {ecode: intro}, 'device_error': {...}} for one file; empty when unreadable.

    Only these small indexes are kept (one per file, until the file changes), not the parsed megabytes.
    """
    try:
        st = path.stat()
        key = (str(path), lang, st.st_mtime_ns, st.st_size)
        if key in _cache:
            return _cache[key]
        data = json.loads(path.read_bytes()) if st.st_size <= MAX_FILE_BYTES else {}
    except (OSError, ValueError):
        return {"ver": 0}
    out = {"ver": 0}
    if isinstance(data, dict):
        try:
            out["ver"] = int(data.get("ver") or 0)
        except (TypeError, ValueError):
            pass
        body = data.get("data") if isinstance(data.get("data"), dict) else {}
        for section in ("device_hms", "device_error"):
            entries = (body.get(section) or {}).get(lang) if isinstance(body.get(section), dict) else None
            out[section] = {str(e.get("ecode", "")).upper(): e.get("intro") for e in entries or []
                            if isinstance(e, dict) and isinstance(e.get("intro"), str)}
    _cache[key] = out
    return out


def clean(text):
    """Studio's text made safe to print: no control or direction characters, one line, at most MAX_TEXT."""
    text = " ".join(_CONTROL.sub(" ", str(text)).split())
    return text if len(text) <= MAX_TEXT else text[:MAX_TEXT - 1] + "…"


def ecode(alert):
    """('device_hms', '0500010000030007') for 'HMS 0500_0100_0003_0007'; print errors go to device_error."""
    kind, _, code = alert.rpartition(" ")
    section = "device_error" if kind == "print error" else "device_hms"
    return section, code.replace("_", "").upper()


def lookup(alert, serial=None, lang="en", root_dirs=None):
    """(meaning, source) for an alert as `bambu.alerts` writes it; meaning is None when no table has it.

    Order: the tables whose model matches the start of `serial`, newest `ver` first (so cloud/ wins over
    local/ when Studio fetched a newer one, as on 2026-12-16: cloud 202612162123, local 202611112031). If none of
    them has the code, the newest table of any model that has it, said so in `source`: Bambu shares most codes
    between models, but the wording can differ (32X's 0500_0100_0003_0007 also names video recording).
    """
    found = tables(lang, root_dirs)
    if not found:
        return None, None
    section, code = ecode(alert)
    ours = [t for t in found if serial and str(serial).upper().startswith(t.model.upper())]
    others = [t for t in found if t not in ours]
    for group, note in ((ours, ""), (others, ", another model's table")):
        for t in sorted(group, key=lambda t: _read(t.path, lang)["ver"], reverse=True):   # read only when needed
            table = _read(t.path, lang)
            text = clean(table.get(section, {}).get(code) or "")
            if text:
                return text, f"Bambu Studio {t.origin} table {table['ver']}{note}"
    return None, "not listed"


def explain(alert, serial=None, root_dirs=None):
    """Everything known about one alert: Studio's meaning (or why there is none) and our verdict, if any."""
    meaning, source = lookup(alert, serial, root_dirs=root_dirs)
    note = NOTES.get(alert)
    return {
        "alert": alert,
        "meaning": meaning or (NO_TABLES if source is None else NOT_LISTED),
        "source": source,
        "verdict": note.verdict if note else None,
        "note": note.note if note else None,
        "noted": note.date if note else None,
    }


def lines(alert, serial=None, root_dirs=None):
    """The alert explained for a terminal: the meaning, then our verdict on its own line when we have one."""
    e = explain(alert, serial, root_dirs)
    out = [f"  {e['meaning']}" + (f" [{e['source']}]" if e["source"] and e["source"] != "not listed" else "")]
    if e["verdict"]:
        out.append(f"  ours ({e['noted']}): {e['verdict']}. {e['note']}")
    return out
