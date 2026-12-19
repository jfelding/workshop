"""Send a sliced job to the P3C from code: check it, map its filaments to feeder slots, upload, start.

The upload goes through the port-6000 tunnel (`tunnel.py`); the start is one MQTT `project_file` command,
the same one Bambu Studio sends. Filament slots are numbered as the printer's report numbers them: feeder id
× 256 + slot (feeder 33 slot 4 = 8452), read back from a job Studio sent on 2026-12-19.
"""
import json
import random
import re
import ssl
import time
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from workshop.printing import bambu
from workshop.printing.tunnel import Tunnel


def job_file(path):
    """The sliced .3mf for a job directory or a .3mf path."""
    p = Path(path)
    f = p / "job.3mf" if p.is_dir() else p
    if not f.exists():
        raise bambu.PrinterError(f"no sliced job at {f}")
    return f


def job_info(f, plate=1):
    """Plates and the filaments one plate uses, from a sliced 3MF. Raises if that plate has no G-code."""
    with zipfile.ZipFile(f) as z:
        names = set(z.namelist())
        if f"Metadata/plate_{plate}.gcode" not in names:
            raise bambu.PrinterError(f"{f.name} has no G-code for plate {plate}: slice it first")
        root = ElementTree.fromstring(z.read("Metadata/slice_info.config"))
    for p in root.iter("plate"):
        meta = {m.get("key"): m.get("value") for m in p.iter("metadata")}
        if meta.get("index") == str(plate):
            filaments = [{"id": int(x.get("id")), "type": x.get("type"),
                          "colour": (x.get("color") or "").lstrip("#").upper() or None,
                          "preset": x.get("tray_info_idx"), "grams": float(x.get("used_g") or 0)}
                         for x in p.iter("filament")]
            return {"plate": plate, "filaments": filaments, "grams": float(meta.get("weight") or 0),
                    "seconds": int(meta.get("prediction") or 0)}
    raise bambu.PrinterError(f"{f.name} has no plate {plate} in slice_info.config")


NO_COLOUR = "colour not set in preset"


def colour(c, missing=NO_COLOUR):
    """'#DBC8B6', or a plain stand-in when there is no colour."""
    return f"#{c}" if c else f"({missing})"


def unset_colours(path, filaments):
    """Drop the colour of a one-filament job sliced from a preset that has none. Returns the filaments.

    Bambu Studio writes its placeholder (#00AE42, Bambu green) into the slice when the flattened filament preset
    has no `filament_colour`, as the profiles' presets do (2026-12-19); shown as the job's colour it is misleading.
    `workshop-print slice` keeps the preset as `filament.json` in the job directory, so the check reads that;
    a bare .3mf, or a job of several filaments (whose presets carry colours to slice at all), is left as it is.
    """
    preset = Path(path) / "filament.json"
    if len(filaments) != 1 or not preset.is_file():
        return filaments
    try:
        colours = [c for c in json.loads(preset.read_text()).get("filament_colour") or [] if c]
    except ValueError:
        return filaments
    return filaments if colours else [{**filaments[0], "colour": None}]


def loaded_spools(report):
    """The report's feeder slots with feeder and slot as integers (the report gives strings)."""
    return [{**m, "feeder": int(m["feeder"]), "slot": int(m["slot"])} for m in bambu.materials(report)]


def slot_code(feeder, slot):
    return int(feeder) * 256 + int(slot)


def auto_map(filaments, loaded):
    """{filament id: (feeder, slot)} where exactly one loaded spool has the filament's type and colour.

    A filament with no colour (`colour` None) matches on type alone, so only when one spool of that type is loaded.
    """
    out, problems = {}, []
    for f in filaments:
        hits = [m for m in loaded if m["type"] == f["type"]
                and (f["colour"] is None or (m["colour"] or "").upper() == f["colour"])]
        if len(hits) == 1:
            out[f["id"]] = (hits[0]["feeder"], hits[0]["slot"])
        elif f["colour"] is None:
            problems.append(f"filament {f['id']} ({f['type']}, {NO_COLOUR}): {'no' if not hits else len(hits)} "
                            f"{f['type']} spool(s) loaded, and type alone picks only a single one")
        else:
            problems.append(f"filament {f['id']} ({f['type']} #{f['colour']}): "
                            f"{'no' if not hits else len(hits)} loaded spool(s) match")
    if problems:
        raise bambu.PrinterError("cannot map by type and colour; give --map:\n  " + "\n  ".join(problems))
    return out


def parse_map(text, filaments, loaded):
    """'4,0' → filament 1 from slot 4, filament 2 from slot 0, on the only feeder (or 'feeder:slot')."""
    feeders = sorted({m["feeder"] for m in loaded})
    parts = [p.strip() for p in text.split(",")]
    if len(parts) != len(filaments):
        raise bambu.PrinterError(f"--map has {len(parts)} slots; the plate uses {len(filaments)} filaments")
    out = {}
    for f, part in zip(filaments, parts):
        feeder, _, slot = part.rpartition(":")
        if not feeder:
            if len(feeders) != 1:
                raise bambu.PrinterError("more than one feeder: write --map as feeder:slot")
            feeder = feeders[0]
        out[f["id"]] = (int(feeder), int(slot))
    return out


def check_map(mapping, filaments, loaded):
    """Refuse a slot that is empty or holds another material. Returns warnings for colour differences.

    Colour is only how a multi-filament job tells its filaments apart; a one-filament job gets no colour warning,
    since slicing keeps the preset's placeholder colour and the person picked the spool. A filament with no colour
    gets none either: there is nothing to compare."""
    by_slot = {(m["feeder"], m["slot"]): m for m in loaded}
    warnings = []
    for f in filaments:
        m = by_slot.get(mapping[f["id"]])
        if not m or not m["type"]:
            raise bambu.PrinterError(f"filament {f['id']} is mapped to feeder slot {mapping[f['id']]}, which is empty")
        if m["type"] != f["type"]:
            raise bambu.PrinterError(f"filament {f['id']} is {f['type']} but slot {mapping[f['id']]} holds {m['type']}")
        if len(filaments) > 1 and f["colour"] and (m["colour"] or "").upper() != f["colour"]:
            warnings.append(f"filament {f['id']} is #{f['colour']}, slot {mapping[f['id']]} holds #{m['colour']}")
    return warnings


def tool_note(mapping, filaments, report):
    """A note when the job's first filament is in a tool that is not on the carriage, or None.

    Feeder slot n feeds tool n (toolchanger.md). A swap adds the change and nozzle offset calibration, about 1 min
    (2026-12-19); naming a spool of the same type already in the mounted tool lets the person choose it instead.
    """
    tools = bambu.tools(report)
    mounted = next((t["slot"] for t in tools if t["mounted"]), None)
    first = mapping[filaments[0]["id"]][1]
    if mounted is None or first == mounted:
        return None
    note = f"tool change: tool {mounted} is on the carriage, the job starts with tool {first}: about 1 min more"
    same = [m for m in loaded_spools(report) if m["slot"] == mounted and m["type"] == filaments[0]["type"]]
    if same and len(filaments) == 1:
        note += f" (slot {mounted} holds {same[0]['type']} {colour(same[0]['colour'], 'colour unknown')}: --map {mounted} would skip it)"
    return note


def remote_name(f):
    stem = f.parent.name if f.name == "job.3mf" else f.stem      # a workshop-print job is named by its directory
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", stem.removesuffix(".gcode"))[:60]
    return f"{name}.gcode.3mf"


def start_command(name, mapping, filaments, plate=1, bed_leveling=False, flow_cali=False, seq=None):
    """The MQTT `project_file` command for a file already in the printer's storage."""
    ordered = [mapping[f["id"]] for f in sorted(filaments, key=lambda f: f["id"])]
    return {"print": {
        "sequence_id": str(seq or random.randint(20000, 29999)),
        "command": "project_file",
        "param": f"Metadata/plate_{plate}.gcode",
        "project_id": "0", "profile_id": "0", "task_id": "0", "subtask_id": "0",
        "subtask_name": name.removesuffix(".gcode.3mf"),
        "file": name,
        "url": f"brtc://emmc/{name}",
        "md5": "from_sd_card",                     # Studio's literal for a file already on the printer
        "bed_type": "textured_plate",              # the only plate owned
        "bed_leveling": bed_leveling, "flow_cali": flow_cali,
        # The three-way switches the P3C acts on: 0 off, 1 on, 2 auto (Studio's PrintOption::getValueInt;
        # the JSON names are those in Bambu's networking plugin). Without them the printer runs its own
        # "auto": it levelled the bed and calibrated flow on 2026-12-19 although both booleans were false.
        "auto_bed_leveling": int(bed_leveling), "extrude_cali_flag": int(flow_cali),
        "nozzle_offset_cali": 2,                   # auto: the printer skips it when unnecessary, as in Studio
        "vibration_cali": False, "timelapse": False,
        "layer_inspect": True,                     # the printer's own first-layer check stays on
        "use_ams": True,
        "ams_mapping": [slot_code(*s) for s in ordered],
        "ams_mapping2": [{"ams_id": int(a), "slot_id": int(b)} for a, b in ordered],
    }}


def publish(cfg, payload, timeout=10.0):
    """Publish one command to the printer's request topic and wait until it is delivered."""
    import paho.mqtt.client as mqtt
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set("bblp", cfg["access_code"])
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    client.tls_set_context(ctx)
    client.connect(cfg["host"], 8883, keepalive=30)
    client.loop_start()
    try:
        info = client.publish(f"device/{cfg['serial']}/request", json.dumps(payload), qos=1)
        info.wait_for_publish(timeout)
        if not info.is_published():
            raise bambu.PrinterError(f"the {payload['print'].get('command', '')} command was not delivered")
    finally:
        client.loop_stop()
        client.disconnect()


def send(path, plate=1, map_text=None, start=True, bed_leveling=False, flow_cali=False,
         cfg=None, fetch=None, tunnel=None, publish_fn=None, out=print):
    """Upload a sliced job and (unless start=False) start it. Refuses unless the printer is idle."""
    cfg = cfg or bambu.load_config()
    fetch = fetch or (lambda: bambu.fetch_report(cfg))
    f = job_file(path)
    info = job_info(f, plate)
    info["filaments"] = unset_colours(path, info["filaments"])
    report = fetch()
    if not bambu.is_idle(report):
        raise bambu.PrinterError(f"the printer is {report.get('gcode_state')} with "
                                 f"'{report.get('subtask_name')}': leave it alone and send when it is idle")
    loaded = loaded_spools(report)
    mapping = parse_map(map_text, info["filaments"], loaded) if map_text else auto_map(info["filaments"], loaded)
    for w in check_map(mapping, info["filaments"], loaded):
        out(f"note: {w}")
    swap = tool_note(mapping, info["filaments"], report)
    if swap:
        out(f"note: {swap}")
    for fil in info["filaments"]:
        out(f"filament {fil['id']} {fil['type']} {colour(fil['colour'])} {fil['grams']} g → feeder "
            f"{mapping[fil['id']][0]} slot {mapping[fil['id']][1]}")
        if fil["colour"] is None and not map_text:
            out(f"note: filament {fil['id']} has no colour of its own, so it went to the only {fil['type']} spool "
                "loaded; check that is the one the person wants")
    name = remote_name(f)
    data = f.read_bytes()
    out(f"uploading {f} as {name} ({len(data) / 1e6:.1f} MB) over port 6000")
    with (tunnel or Tunnel(cfg["host"], cfg["access_code"])) as t:
        t.upload(name, data)
    out("uploaded")
    if not start:
        return name
    command = start_command(name, mapping, info["filaments"], plate, bed_leveling, flow_cali)
    time.sleep(2)                                  # the printer settles the file before it opens it
    (publish_fn or publish)(cfg, command)
    out(f"started plate {plate}: follow it with 'workshop-print watch' (--to-end to the finish)")
    return name
