"""workshop-print: slice for the Bambu Lab P3C and ask it what it is doing.

    workshop-print slice part.stl --profile pla-basic-standard-0.4-stock [--job scratch/part-20261216]
    workshop-print preview [JOB]        time, grams, layers and heater targets of a sliced job
    workshop-print status               busy or idle, progress, temperatures
    workshop-print materials            what filament is loaded in each feeder slot
    workshop-print watch [--to-end]     after Send: wait until layer 1 prints (or the job ends), or stop on an alert
    workshop-print open [JOB]           the sliced job as a project in Bambu Studio, ready for "Print plate"
    workshop-print send [JOB] [--map 4,0] [--plate N] [--no-start]
                                        upload a sliced job over port 6000 and start it (printer must be idle)
    workshop-print pause | resume       hold the running job, or carry on with a paused one (only when a person asks)
    workshop-print stop --yes           cancel the job for good (only when a person asks)
"""
import argparse
import datetime
import json
import subprocess
import sys
import time
from pathlib import Path

from workshop.printing import bambu, control, overhang, send
from workshop.printing.tunnel import TunnelError


def _hm(seconds):
    return f"{seconds // 3600} h {seconds % 3600 // 60:02d} m" if seconds >= 3600 else f"{seconds // 60} m {seconds % 60:02d} s"


def _latest_job():
    jobs = sorted((p.parent for p in Path("scratch").glob("*/result.json")), key=lambda p: p.stat().st_mtime)
    if not jobs:
        raise bambu.PrinterError("no sliced job under scratch/: run 'workshop-print slice' or name the job directory")
    return jobs[-1]


def _strength(job):
    """'4 walls, 40% infill' from the job's own copy of the process preset, or None."""
    try:
        p = json.loads((Path(job) / "process.json").read_text())
        return f"{p['wall_loops']} walls, {p['sparse_infill_density']} infill"
    except (OSError, ValueError, KeyError):
        return None


def _studio_running():
    return subprocess.run(["pgrep", "-x", "BambuStudio"], capture_output=True, check=False).returncode == 0


def _preview(job):
    print(f"job {job}")
    if _strength(job):
        print(f"  {_strength(job)}")
    for p in bambu.summary(job):
        print(f"  plate {p['plate']}: {', '.join(p['objects'])}")
        print(f"    print {_hm(p['print_s'])}; slicer's start routine {_hm(p['total_s'] - p['print_s'])}, which "
              f"assumes levelling and flow calibration")
        print(f"    as 'send' runs it (both Off): start about {_hm(bambu.SEND_START_S)}, +{_hm(bambu.TOOL_SWAP_S)} if "
              f"the job's first tool is not on the carriage; about {_hm(p['print_s'] + bambu.SEND_START_S)} in all")
        tower = "" if not p["tool_changes"] else f", prime tower {p['tower_g']} g of that"
        print(f"    filament {' + '.join(f'{g} g' for g in p['grams'])}, {p['tool_changes']} tool changes{tower}")
        print(f"    {p['layers']} layers, top at {p['max_z']} mm")
        print(f"    nozzle targets {p['nozzle_targets']} °C, bed targets {p['bed_targets']} °C")
        if p["warning"]:
            print(f"    WARNING: {p['warning']}")
        _overhang(Path(job) / f"plate_{p['plate']}.gcode")


def _overhang(gcode):
    """The first layer with a big area over air, and when it prints."""
    o = overhang.first_big(gcode)
    first, largest, limit = o["first"], o["largest"], overhang.THRESHOLD_MM2
    if not largest:
        print("    overhang: nothing printed over air (no overhang wall or bridge in the G-code)")
        return
    if not first:
        print(f"    overhang: no layer reaches {limit:g} mm² over air; most is {largest['mm2']:.0f} mm² at layer "
              f"{largest['layer']}")
        return
    def mins(m):                                   # the slicer's M73 estimate counts whole minutes
        return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"
    when = "" if o["minutes_in"] is None else (
        f", about {mins(o['minutes_in'])} into the print (about {mins(o['minutes_in'] + bambu.SEND_START_S // 60)} "
        "after Send)")
    print(f"    OVERHANG: layer {first['layer']} at Z {first['z']:g} mm is the first with {first['mm2']:.0f} mm² over "
          f"air{when}; most is {largest['mm2']:.0f} mm² at layer {largest['layer']}")
    print(f"      (overhang wall and bridge lines, length × width; {limit:g} mm² is about a 10 × 10 mm patch with "
          "nothing under it: worth a look in the camera then)")


def _halted(st):
    """What to say when the job pauses or stops: where it was, the stage, and every alert the report carries."""
    layer, total = st["layer"]
    where = f"at layer {layer}/{total}" if (layer or 0) >= 1 else "before layer 1 (in the start routine)"
    alerts = ", ".join(st["alerts"]) or "the report names no print error or HMS entry"
    if st["state"] == "PAUSE":
        return (f"PAUSED {where}, stage {bambu.stage_name(st['stage'])}: {alerts}. The job is held, not cancelled. "
                "Tell the person; resuming is theirs ('workshop-print resume' only if they ask). After a resume, "
                "'workshop-print watch --to-end' picks the job up at its current layer")
    return (f"STOPPED {where} ({st['state']}): {alerts}. Look at Bambu Studio's Device tab or the printer's "
            "screen, and tell the person; do not resume or reprint yourself")


def watch(minutes=20.0, every=15.0, fetch=None, sleep=time.sleep, clock=time.monotonic, grace=120.0, to_end=False):
    """Follow a just-sent job through the start routine. 0: layer 1 is printing; 1: an alert or stop; 2: timed out.

    to_end: after layer 1 keep following until the job finishes (0), stops or pauses (1), or runs 15 min past
    the printer's own estimate without a report of progress (2). Progress is printed every 10 %.
    A job found already past layer 1 (watch started mid-print, or again after a resume) is announced as such, not
    as "layer 1"; a pause names the layer, the stage and every print error and HMS entry the report carries.
    A report that does not arrive (a TLS handshake timeout, 2026-12-17) is retried, not taken as a fault. For
    `grace` seconds after the start an idle or finished state is the previous job's, not the new one ending.
    """
    fetch = fetch or bambu.fetch_report
    start = clock()
    end, last, printing = start + minutes * 60, None, False
    while True:
        try:
            report = fetch()
        except bambu.PrinterError as exc:
            print(f"{datetime.datetime.now():%H:%M:%S} no report ({exc}); trying again", flush=True)
            if clock() >= end:
                print(f"no report for {minutes:g} min: look at Bambu Studio's Device tab")
                return 2
            sleep(every)
            continue
        st = bambu.status(report)
        alerts = "".join(f"; {a}" for a in st["alerts"])
        if printing:
            line = f"{st['state']}, {(st['percent'] or 0) // 10 * 10} %{alerts}"
        else:
            line = (f"{st['state']}, stage {bambu.stage_name(st['stage'])}, layer {st['layer'][0]}/{st['layer'][1]}, "
                    f"{st['remaining_min']} min left" + alerts)
        if line != last:
            extra = f", layer {st['layer'][0]}/{st['layer'][1]}, {st['remaining_min']} min left" if printing else ""
            print(f"{datetime.datetime.now():%H:%M:%S} {line}{extra}", flush=True)
            last = line
        if printing:
            if st["state"] == "FINISH":
                print("finished: the part is ready to come off the plate")
                return 0
            if int(report.get("print_error") or 0) or st["state"] in ("PAUSE", "FAILED", "IDLE"):
                print(_halted(st))
                return 1
            end = max(end, clock() + ((st["remaining_min"] or 0) + 15) * 60)
        else:
            verdict = bambu.start_verdict(report)
            if verdict == "fault" and st["state"] in ("IDLE", "FINISH") and not st["alerts"] and clock() - start < grace:
                verdict = None
            if verdict == "printing":
                hms = [a for a in st["alerts"] if a.startswith("HMS")]
                layer, total = st["layer"]
                head = "layer 1 is printing" if (layer or 0) <= 1 else f"printing at layer {layer}/{total}, past layer 1"
                print(head + (f"; the printer also lists {', '.join(hms)}: tell the person, it did "
                                               "not stop the job" if hms else " with no alert"), flush=True)
                if not to_end:
                    return 0
                printing, last = True, None
                end = clock() + ((st["remaining_min"] or 0) + 15) * 60
                continue
            if verdict == "fault":
                print(_halted(st))
                return 1
        if clock() >= end:
            print("still not finished 15 min past the printer's estimate: look at Bambu Studio's Device tab"
                  if printing else f"still not at layer 1 after {minutes:g} min: look at Bambu Studio's Device tab")
            return 2
        sleep(every)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="workshop-print", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("slice")
    s.add_argument("model")
    s.add_argument("--profile", required=True, help="directory name under equipment/bambulab-p3c/profiles, or a path")
    s.add_argument("--job", help="new job directory (default scratch/<model>-<date-time>)")
    sub.add_parser("preview").add_argument("job", nargs="?")
    sub.add_parser("open").add_argument("job", nargs="?")
    for name in ("status", "materials"):
        sub.add_parser(name).add_argument("--json", action="store_true")
    w = sub.add_parser("watch")
    w.add_argument("--minutes", type=float, default=20.0, help="give up on reaching layer 1 after this long (default 20)")
    w.add_argument("--to-end", action="store_true", help="after layer 1, follow the job until it finishes or stops")
    sd = sub.add_parser("send", help="upload a sliced job and start it")
    sd.add_argument("job", nargs="?", help="job directory or sliced .3mf (default: the latest job under scratch/)")
    sd.add_argument("--plate", type=int, default=1)
    sd.add_argument("--map", help="feeder slot per filament, in filament order, e.g. 4,0 (default: by type and colour)")
    sd.add_argument("--no-start", action="store_true", help="upload only")
    sd.add_argument("--level", action="store_true", help="auto bed levelling (default Off, as the owner keeps it; sent as Studio's three-way Off/On)")
    sd.add_argument("--flow-cali", action="store_true", help="flow dynamics calibration (default Off; sent as Studio's three-way Off/On)")
    sub.add_parser("pause", help="pause the running job (only when a person asks)")
    sub.add_parser("resume", help="resume a paused job (only when a person asks)")
    sub.add_parser("stop", help="cancel the job for good (only when a person asks)").add_argument(
        "--yes", action="store_true", help="confirm: the job cannot be resumed after a stop")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "slice":
            profile = Path(a.profile) if Path(a.profile).is_dir() else bambu.profiles_dir() / a.profile
            if not (profile / "machine.json").exists():
                raise bambu.PrinterError(f"no profile at {profile}")
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            job = Path(a.job) if a.job else Path("scratch") / f"{Path(a.model).stem}-{stamp}"
            job.parent.mkdir(parents=True, exist_ok=True)
            bambu.slice_job(a.model, profile, job)
            _preview(job)
        elif a.cmd == "preview":
            _preview(Path(a.job) if a.job else _latest_job())
        elif a.cmd == "open":
            job = Path(a.job) if a.job else _latest_job()
            project = job / "job.3mf"
            if not project.exists():
                raise bambu.PrinterError(f"no job.3mf in {job}")
            _preview(job)
            if _studio_running():
                # Launching again starts a second copy, and File -> Import would drop the job's settings.
                print("Bambu Studio is already running. In its window use File → Open Project (not Import):")
                print(f"  {project.resolve()}")
            else:
                subprocess.run(["open", "-a", "BambuStudio", str(project)], check=True)
                print(f"opened {project} in Bambu Studio")
            print(f"before Print plate, check the Strength tab shows {_strength(job) or 'the walls and infill the part needs'}")
            print("nothing was sent to the printer")
        elif a.cmd == "watch":
            return watch(a.minutes, to_end=a.to_end)
        elif a.cmd in ("status", "materials"):
            report = bambu.fetch_report()
            data = bambu.status(report) if a.cmd == "status" else {
                "feeder": bambu.materials(report), "tools": bambu.tools(report)}
            if a.json:
                print(json.dumps(data, indent=2))
            elif a.cmd == "status":
                print(f"{data['state']}" + (f": {data['job']}, {data['percent']} %, layer {data['layer'][0]}/"
                      f"{data['layer'][1]}, {data['remaining_min']} min left" if not bambu.is_idle(report) else ""))
                print(f"nozzle {data['nozzle_c']} °C, bed {data['bed_c']} °C, chamber {data['chamber_c']} °C, "
                      f"feeding from slot {data['active_slot']}")
                print(f"local commands: {'locked (Developer mode off)' if data['commands_locked'] else 'open'}; "
                      f"local video: {'on' if data['local_video'] else 'off'}")
                if not bambu.is_idle(report) and data["stage"] not in (None, 0):
                    print(f"stage {bambu.stage_name(data['stage'])}: not printing yet (start routine) or paused")
                for alert in data["alerts"]:
                    print(f"{'notice' if alert.startswith('HMS') else 'ALERT'}: {alert}")
            else:
                for t in data["tools"]:
                    print(f"tool {t['slot']}: {t['nozzle_mm']} mm {t['hotend']}, holds {t['preset'] or 'nothing'} "
                          f"#{t['colour']}" + (", on the carriage" if t["mounted"] else ""))
                for m in data["feeder"]:
                    what = (f"{m['type']} {m['name'] or ''} #{m['colour']}, {m['remaining_percent']} % left"
                            if m["type"] else "empty")
                    print(f"feeder {m['feeder']} slot {m['slot']}: {what}")
        elif a.cmd in control.FROM:
            return control.control(a.cmd, confirmed=getattr(a, "yes", False))
        elif a.cmd == "send":
            send.send(a.job or _latest_job(), a.plate, a.map, not a.no_start, a.level, a.flow_cali)
    except (bambu.PrinterError, TunnelError) as exc:
        print(f"workshop-print: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
