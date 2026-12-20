"""Bambu Lab P3C: slice from the command line, and ask the printer what it is doing and what is loaded.

Slicing is verified (Bambu Studio 02.09.02.65, 2026-12-16). The printer side speaks the local MQTT
protocol Bambu's other printers use (TLS on port 8883, user `bblp`, the access code from the printer's
screen as password); status and loaded materials have been read from our P3C since 2026-12-16. This
module only listens for status reports; sending a job is `send.py` (upload over port 6000, `tunnel.py`).

Credentials live outside git, in ~/.config/workshop/printers.toml (mode 600):

    [bambulab-p3c]
    host = "192.168.1.50"
    serial = "331..."
    access_code = "........"
"""
import json
import math
import os
import ssl
import subprocess
import zipfile
import tomllib
from pathlib import Path

MACHINE = "bambulab-p3c"
STUDIO = Path("/Applications/BambuStudio.app/Contents/MacOS/BambuStudio")
CONFIG = Path(os.environ.get("WORKSHOP_PRINTERS", "~/.config/workshop/printers.toml")).expanduser()
#: Usable volume from Bambu Studio's machine preset. Not yet checked against a print at the edges.
BED = (256, 256, 260)


class PrinterError(RuntimeError):
    pass


def profiles_dir(repo=None):
    repo = Path(repo) if repo else Path(__file__).resolve().parents[3]
    return repo / "equipment" / MACHINE / "profiles"


def slice_job(model, profile_dir, job_dir, extra_filaments=()):
    """Slice `model` (STL, STEP or 3MF) with the saved preset set in `profile_dir` into a new `job_dir`.

    Returns the parsed result.json. The profile files are copied into the job directory first, so the
    directory is the whole record of what was sliced. Never reuses a job directory.
    """
    model, profile_dir, job_dir = Path(model).resolve(), Path(profile_dir).resolve(), Path(job_dir).resolve()
    if not STUDIO.exists():
        raise PrinterError(f"Bambu Studio not found at {STUDIO}")
    job_dir.mkdir(parents=True, exist_ok=False)
    for name in ("machine.json", "process.json", "filament.json"):
        (job_dir / name).write_bytes((profile_dir / name).read_bytes())
    filaments = [job_dir / "filament.json", *(Path(f).resolve() for f in extra_filaments)]
    with (job_dir / "slice.log").open("w") as log:
        subprocess.run(
            [str(STUDIO), "--debug", "2",
             "--load-settings", f"{job_dir / 'machine.json'};{job_dir / 'process.json'}",
             "--load-filaments", ";".join(map(str, filaments)),
             "--arrange", "1", "--orient", "0", "--ensure-on-bed", "--slice", "0",
             "--export-3mf", "job.3mf", "--outputdir", str(job_dir), str(model)],
            cwd=job_dir, stdout=log, stderr=subprocess.STDOUT, check=False)
    result = job_dir / "result.json"
    if not result.exists():
        raise PrinterError(f"slicer wrote no result.json; read {job_dir / 'slice.log'}")
    data = json.loads(result.read_text())
    if data.get("return_code") != 0:
        raise PrinterError(f"slice failed: {data.get('error_string')} ({job_dir / 'slice.log'})")
    mark_changed_settings(job_dir, profile_dir.parent)
    return data


def changed_from_stock(process, profiles):
    """Keys where the process preset `process` (a dict) differs from the stock preset of the same name.

    The stock copy is the `process.json` of a `*-stock` profile under `profiles` carrying that name.
    """
    for stock in sorted(Path(profiles).glob("*-stock/process.json")):
        base = json.loads(stock.read_text())
        if base.get("name") == process.get("name"):
            return sorted(k for k in set(base) | set(process) if base.get(k) != process.get(k))
    raise PrinterError(f"no *-stock profile under {profiles} holds the process preset {process.get('name')!r}; "
                       "flatten one, or Bambu Studio cannot be told which settings this job changes")


def mark_changed_settings(job_dir, profiles):
    """Name the job's non-stock process settings in job.3mf, so Bambu Studio keeps them on Open Project.

    The command line writes the full settings but leaves `different_settings_to_system` empty. Studio then
    sees a stock preset name with no listed changes and shows the stock preset: 2 walls for a 4-wall job.
    Returns the keys listed.
    """
    job_dir = Path(job_dir)
    keys = changed_from_stock(json.loads((job_dir / "process.json").read_text()), profiles)
    src, tmp, member = job_dir / "job.3mf", job_dir / "job.3mf.tmp", "Metadata/project_settings.config"
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            body = zin.read(item.filename)
            if item.filename == member:
                cfg = json.loads(body)
                marks = list(cfg.get("different_settings_to_system") or [""])
                marks[0] = ";".join(keys)
                cfg["different_settings_to_system"] = marks
                body = json.dumps(cfg, indent=4, ensure_ascii=False).encode()
            zout.writestr(item, body)
    tmp.replace(src)
    return keys


def summary(job_dir):
    """What a person checks before a job goes anywhere: time, grams, layers, height, heater targets."""
    job_dir = Path(job_dir)
    data = json.loads((job_dir / "result.json").read_text())
    plates = []
    for plate in data["sliced_plates"]:
        gcode = job_dir / f"plate_{plate['id']}.gcode"
        header, nozzle, bed = {}, set(), set()
        tool, changes, feature, tower_mm, mm_to_g = None, 0, "", {}, {}
        for line in gcode.read_text(errors="replace").splitlines():
            if line.startswith("; FEATURE:"):
                feature = line[10:].strip()
            elif line.startswith(("; filament_diameter =", "; filament_density =")):
                key, _, value = line[2:].partition(" =")
                mm_to_g[key] = [float(v) for v in value.split(",")]
            elif line.startswith("; ") and ":" in line and len(header) < 12:
                key, _, value = line[2:].partition(":")
                header[key.strip()] = value.strip()
            word = line.split(";")[0].split()
            if not word:
                continue
            if word[0] in ("M104", "M109", "M140", "M190") and not {"W", "C"} & set(word):
                # W and C mark a tool changer's pre-heat and pre-cool ramps for a parked tool, not a target
                target = next((w[1:] for w in word[1:] if w[0] == "S" and w[1:].isdigit()), None)
                if target and target != "0":
                    (nozzle if word[0] in ("M104", "M109") else bed).add(int(target))
            elif len(word) == 1 and word[0][0] == "T" and word[0][1:].isdigit():
                # T<n> selects the tool for filament n+1. The first select is not a change, nor is the start
                # routine selecting the same tool again; T65535 at the end pulls filament back to the feeder.
                n = int(word[0][1:])
                if n < 255:
                    changes += tool is not None and n != tool
                    tool = n
            elif feature == "Prime tower" and word[0] in ("G1", "G2", "G3"):
                e = next((float(w[1:]) for w in word[1:] if w[0] == "E"), 0.0)   # relative E (M83)
                if e > 0:
                    tower_mm[tool] = tower_mm.get(tool, 0.0) + e
        plates.append({
            "plate": plate["id"],
            "print_s": round(plate["main_predication"]),
            "total_s": round(plate["total_predication"]),   # with the start routine (homing, levelling, heating)
            "grams": [round(f["total_used_g"], 2) for f in plate["filaments"]],
            # Counted from the G-code: on the P3C `filament_change_times` counts changes on one nozzle,
            # so it reads 0 for a tool-changer job (2026-12-17).
            "tool_changes": changes,
            "tower_g": _tower_grams(tower_mm, mm_to_g),
            "layers": int(header.get("total layer number", 0)),
            "max_z": float(header.get("max_z_height", 0)),
            "nozzle_targets": sorted(nozzle), "bed_targets": sorted(bed),
            "objects": [o["name"] for o in plate.get("objects", [])],   # missing from some results (seen 2026-12-18)
            "warning": plate.get("warning_message", ""),
        })
    return plates


def _tower_grams(tower_mm, mm_to_g):
    """Grams of filament the prime tower takes, from its extrusion and the job's filament diameter and density."""
    dia, rho = mm_to_g.get("filament_diameter"), mm_to_g.get("filament_density")
    if not tower_mm:
        return 0.0
    if not dia or not rho:
        return None
    return round(sum(mm * math.pi * (dia[t or 0] / 2) ** 2 * rho[t or 0] / 1000 for t, mm in tower_mm.items()), 1)


def load_config(path=CONFIG):
    if not path.exists():
        raise PrinterError(f"no printer credentials at {path}: see equipment/bambulab-p3c/setup.md")
    if path.stat().st_mode & 0o077:
        raise PrinterError(f"{path} is readable by others: chmod 600 it")
    cfg = tomllib.loads(path.read_text()).get(MACHINE)
    if not cfg or not all(cfg.get(k) for k in ("host", "serial", "access_code")):
        raise PrinterError(f"{path} needs [{MACHINE}] with host, serial and access_code")
    return cfg


def mqtt_client(cfg):
    """A paho client set up for the printer's local MQTT: TLS, user `bblp`, the access code. Not yet connected."""
    try:
        import paho.mqtt.client as mqtt
    except ImportError:
        raise PrinterError("needs the 'printer' extra: uv sync --extra printer") from None
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set("bblp", cfg["access_code"])
    # The printer presents a certificate signed by Bambu's own CA for its serial number, not for its IP.
    # Verification is off; the connection stays on the local network and the access code is the secret.
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    client.tls_set_context(context)
    return client


def fetch_report(cfg=None, timeout=10.0):
    """One full status report from the printer over local MQTT, by listening only.

    The P3C broadcasts a complete report about once a second (observed 2026-12-16, firmware 01.01.00.00,
    during a print), so nothing is published to the printer at all: no `pushall`, no command.
    """
    import threading

    cfg = cfg or load_config()
    got, report = threading.Event(), {}
    client = mqtt_client(cfg)

    def on_connect(c, _u, _f, reason, _p):
        if reason.is_failure:
            report["error"] = str(reason)
            got.set()
            return
        c.subscribe(f"device/{cfg['serial']}/report")

    def on_message(_c, _u, msg):
        body = json.loads(msg.payload).get("print", {})
        report.update(body)                 # later messages are partial updates; keep merging
        if "gcode_state" in report:
            got.set()

    client.on_connect, client.on_message = on_connect, on_message
    try:
        client.connect(cfg["host"], 8883, keepalive=30)
    except OSError as exc:
        raise PrinterError(f"cannot reach {cfg['host']}:8883 ({exc})") from None
    client.loop_start()
    ok = got.wait(timeout)
    client.loop_stop()
    client.disconnect()
    if report.get("error"):
        raise PrinterError(f"printer refused the connection: {report['error']} (wrong access code?)")
    if not ok:
        raise PrinterError(f"no status report from {cfg['host']} in {timeout:.0f} s (serial number wrong?)")
    return report


def status(report):
    """The few fields that say whether the printer is busy."""
    return {
        "state": report.get("gcode_state"),          # IDLE, PREPARE, RUNNING, PAUSE, FINISH, FAILED
        "job": report.get("subtask_name") or None,
        "percent": report.get("mc_percent"),
        "remaining_min": report.get("mc_remaining_time"),
        "layer": (report.get("layer_num"), report.get("total_layer_num")),
        "nozzle_c": report.get("nozzle_temper"), "bed_c": report.get("bed_temper"),
        "chamber_c": report.get("device", {}).get("ctc", {}).get("info", {}).get("temp"),
        "active_slot": report.get("ams", {}).get("tray_now"),
        # Bit 0x20000000 of `fun`: the printer accepts only signed commands, i.e. Developer mode is off
        # (the bit and its meaning are from ha-bambulab's const.py). None when `fun` is absent.
        "commands_locked": bool(int(report["fun"], 16) & 0x20000000) if report.get("fun") else None,
        "local_video": report.get("ipcam", {}).get("rtsp_url") not in (None, "disable"),
        "errors": [h.get("code") for h in report.get("hms", [])],
        "stage": report.get("stg_cur"),               # 0 = printing, 255 = idle; others: start routine or a pause
        "alerts": alerts(report),
    }


# `stg_cur` stage names, from Bambu Studio's get_stage_string (src/slic3r/GUI/DeviceManager.cpp, master e80c5de,
# 2026-12-16). Studio does not name every stage the P3C reports (82 runs about 2 min before the first layer).
STAGES = {
    0: 'Printing',
    1: 'Auto bed leveling',
    2: 'Heatbed preheating',
    3: 'Vibration compensation',
    4: 'Changing filament',
    5: 'M400 pause',
    6: 'Paused (filament ran out)',
    7: 'Heating nozzle',
    8: 'Calibrating dynamic flow',
    9: 'Scanning bed surface',
    10: 'Inspecting first layer',
    11: 'Identifying build plate type',
    12: 'Calibrating Micro Lidar',
    13: 'Homing toolhead',
    14: 'Cleaning nozzle tip',
    15: 'Checking extruder temperature',
    16: 'Paused by the user',
    17: 'Pause (front cover fall off)',
    18: 'Calibrating the micro lidar',
    19: 'Calibrating flow ratio',
    20: 'Pause (nozzle temperature malfunction)',
    21: 'Pause (heatbed temperature malfunction)',
    22: 'Filament unloading',
    23: 'Pause (step loss)',
    24: 'Filament loading',
    25: 'Motor noise cancellation',
    26: 'Pause (AMS offline)',
    27: 'Pause (low speed of the heatbreak fan)',
    28: 'Pause (chamber temperature control problem)',
    29: 'Cooling chamber',
    30: 'Pause (Gcode inserted by user)',
    31: 'Motor noise showoff',
    32: 'Pause (nozzle clumping)',
    33: 'Pause (cutter error)',
    34: 'Pause (first layer error)',
    35: 'Pause (nozzle clog)',
    36: 'Measuring motion precision',
    37: 'Enhancing motion precision',
    38: 'Measure motion accuracy',
    39: 'Nozzle offset calibration',
    40: 'High temperature auto bed levelling',
    41: 'Auto Check: Quick Release Lever',
    42: 'Auto Check: Door and Upper Cover',
    43: 'Laser Calibration',
    44: 'Auto Check: Platform',
    45: 'Confirming BirdsEye Camera location',
    46: 'Calibrating BirdsEye Camera',
    47: 'Auto bed leveling - phase 1',
    48: 'Auto bed leveling - phase 2',
    49: 'Heating chamber',
    50: 'Adjusting heatbed temperature',
    51: 'Printing calibration lines',
    52: 'Auto Check: Material',
    53: 'Live View Camera Calibration',
    54: 'Waiting for heatbed to reach target temperature',
    55: 'Auto Check: Material Position',
    56: 'Cutting Module Offset Calibration',
    57: 'Measuring Surface',
    58: 'Thermal Preconditioning for first layer optimization',
    59: 'Homing Blade Holder',
    60: 'Calibrating Camera Offset',
    61: 'Calibrating Blade Holder Position',
    62: 'Hotend Pick and Place Test',
    63: 'Waiting for the Chamber temperature to equalize',
    64: 'Preparing Hotend',
    65: 'Calibrating the detection position of nozzle clumping',
    66: 'Purifying the chamber air',
    67: 'Measuring Rotary Attachment',
    68: 'The toolhead moves above the purge chute',
    69: 'Cooling down the nozzle',
    70: 'The toolhead moves to the center of the heatbed',
    71: 'Active Arc Fitting',
    72: 'Hotend Type Detection',
    73: 'Build plate alignment detection',
    74: 'Heatbed surface foreign object detection',
    75: 'Heatbed underside foreign object detection',
    76: 'Pre-extrusion before printing',
    77: 'Preparing AMS',
}

# The start routine as `send` runs it (levelling and flow calibration Off), measured on 2026-12-19 with the bed warm:
# Send to layer 1 in about 6 min, of which a tool swap plus nozzle offset calibration (stages 4 and 39) took about
# 1 min. The slicer's own figure assumes levelling and flow calibration (7 min 27 s; measured 7 min 17 s with both).
SEND_START_S = 5 * 60
TOOL_SWAP_S = 60


def stage_name(stage):
    """'13 homing toolhead'-style label for a `stg_cur` value; the bare number when Studio does not name it."""
    if stage in (None, -1, 255):
        return str(stage)
    name = STAGES.get(stage)
    return f"{stage} {name[0].lower() + name[1:]}" if name else str(stage)


def is_idle(report):
    return report.get("gcode_state") in ("IDLE", "FINISH", "FAILED")


def _code(n):
    """A printer code as Bambu Studio and the Bambu wiki write it: groups of four hex digits."""
    h = f"{int(n):X}"
    h = h.zfill(-(-len(h) // 8) * 8)
    return "_".join(h[i:i + 4] for i in range(0, len(h), 4))


def alerts(report):
    """What the printer is complaining about: print_error and HMS entries, as codes to look up.

    A failed plate check (a misaligned or missing plate), a clog or an open door shows here and in
    Bambu Studio's Device tab; the job may still read RUNNING at layer 0 while it waits (2026-12-16).
    """
    out = []
    if int(report.get("print_error") or 0):
        out.append(f"print error {_code(report['print_error'])}")
    for h in report.get("hms") or []:
        out.append(f"HMS {_code((int(h.get('attr', 0)) << 32) | int(h.get('code', 0)))}")
    return out


def start_verdict(report):
    """Whether a just-sent job got through the start routine: 'printing', 'fault' or None (not yet).

    The P3C homes, checks the plate and heats for several minutes before layer 1; RUNNING at layer 0
    means only that the routine began. 'printing' needs layer 1 or later with no print error and no pause;
    HMS entries do not decide it (see `alerts` for what to tell the person).
    """
    if int(report.get("print_error") or 0) or report.get("gcode_state") in ("PAUSE", "FAILED"):
        return "fault"
    # An HMS entry alone is not a fault: 0500_0100_0003_0007 stood from homing to layer 1 on 2026-12-19
    # while the job ran and the printer's screen showed nothing. A real stop also sets print_error or PAUSE.
    # Stage 0 is printing. The first report after Send can still carry the previous job's layer at stage -1
    # (2026-12-17), so a layer number alone is not proof.
    if (report.get("gcode_state") == "RUNNING" and (report.get("layer_num") or 0) >= 1
            and report.get("stg_cur", 0) == 0):
        return "printing"
    if report.get("gcode_state") in ("IDLE", "FINISH"):
        return "fault"                                  # the job ended or never began
    return None


def materials(report):
    """Loaded filament per feeder slot, as the printer reports it (RFID spools, or what a person entered).

    One dict per slot. An open issue in ha-bambulab (2487) says the AMS 3P reports an empty slot
    as not empty, so `type` being blank is the test for an empty slot, not a flag.
    """
    out = []
    for unit in report.get("ams", {}).get("ams", []):
        for tray in unit.get("tray", []):
            kind = tray.get("tray_type") or ""
            out.append({
                "feeder": unit.get("id"), "slot": tray.get("id"),
                "type": kind or None,
                "name": tray.get("tray_sub_brands") or None,
                "colour": (tray.get("tray_color") or "")[:6] or None,
                "remaining_percent": tray.get("remain") if tray.get("remain", -1) >= 0 else None,
                "nozzle_c": (tray.get("nozzle_temp_min"), tray.get("nozzle_temp_max")) if kind else None,
                "preset": tray.get("tray_info_idx") or None,
            })
    return out


def tools(report):
    """The PrintTools in the rack, one dict per slot, from `device.nozzle.info`.

    `mounted` marks the tool on the carriage: its `snow` value equals the extruder's. `preset` is the
    filament the printer believes is in that tool (`GFA00` is Bambu PLA Basic, `GFG00` PETG Basic).
    """
    device = report.get("device", {})
    on_head = {e.get("snow") for e in device.get("extruder", {}).get("info", [])}
    return [{
        "slot": n.get("addr_id"), "nozzle_mm": n.get("diameter"), "hotend": n.get("type"),
        "max_c": n.get("tm"), "preset": n.get("fila_id") or None,
        "colour": (n.get("color_m") or "")[:6] or None,
        "wear": n.get("wear"), "mounted": n.get("snow") in on_head,
    } for n in device.get("nozzle", {}).get("info", [])]
