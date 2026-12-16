"""workshop-print: slice for the Bambu Lab P3C and ask it what it is doing.

    workshop-print slice part.stl --profile pla-basic-standard-0.4-stock [--job scratch/part-20261216]
    workshop-print preview [JOB]        time, grams, layers and heater targets of a sliced job
    workshop-print status               busy or idle, progress, temperatures
    workshop-print materials            what filament is loaded in each feeder slot
    workshop-print watch                after Send: wait until layer 1 prints, or stop on the printer's alert
    workshop-print open [JOB]           the sliced job as a project in Bambu Studio, ready for "Print plate"
    workshop-print send --no-start      refuses: the printer takes jobs only from Bambu Studio
    workshop-print start                refuses: same; send and start go through Bambu Studio's window
"""
import argparse
import datetime
import json
import subprocess
import sys
import time
from pathlib import Path

from workshop.printing import bambu

UNVERIFIED = ("is not implemented: with Developer mode off the P3C takes jobs only from Bambu Studio, and this "
              "has not been verified on its firmware. Run 'workshop-print open' and send from Bambu Studio's "
              "window (equipment/bambulab-p3c/automation.md).")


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
        print(f"    print {_hm(p['print_s'])}, with start routine {_hm(p['total_s'])}")
        print(f"    filament {' + '.join(f'{g} g' for g in p['grams'])}, {p['tool_changes']} tool changes")
        print(f"    {p['layers']} layers, top at {p['max_z']} mm")
        print(f"    nozzle targets {p['nozzle_targets']} °C, bed targets {p['bed_targets']} °C")
        if p["warning"]:
            print(f"    WARNING: {p['warning']}")


def watch(minutes=20.0, every=15.0, fetch=None, sleep=time.sleep, clock=time.monotonic):
    """Follow a just-sent job through the start routine. 0: layer 1 is printing; 1: an alert or stop; 2: timed out."""
    fetch = fetch or bambu.fetch_report
    end, last = clock() + minutes * 60, None
    while True:
        report = fetch()
        st = bambu.status(report)
        line = (f"{st['state']}, stage {st['stage']}, layer {st['layer'][0]}/{st['layer'][1]}, "
                f"{st['remaining_min']} min left" + "".join(f"; {a}" for a in st["alerts"]))
        if line != last:
            print(f"{datetime.datetime.now():%H:%M:%S} {line}", flush=True)
            last = line
        verdict = bambu.start_verdict(report)
        if verdict == "printing":
            print("layer 1 is printing with no alert")
            return 0
        if verdict == "fault":
            print("STOPPED: the printer reports a problem or the job is not running. Look at Bambu Studio's "
                  "Device tab or the printer's screen, and tell the person; do not resume or reprint yourself")
            return 1
        if clock() >= end:
            print(f"still not at layer 1 after {minutes:g} min: look at Bambu Studio's Device tab")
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
    w.add_argument("--minutes", type=float, default=20.0, help="give up after this long (default 20)")
    sub.add_parser("send").add_argument("--no-start", action="store_true")
    sub.add_parser("start")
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
            # Nothing here sends. Sending and starting are clicks in Bambu Studio, after a person has said
            # the plate is clear (equipment/bambulab-p3c/README.md).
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
            return watch(a.minutes)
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
                    print(f"stage {data['stage']}: not printing yet (start routine) or paused")
                for alert in data["alerts"]:
                    print(f"ALERT: {alert}")
            else:
                for t in data["tools"]:
                    print(f"tool {t['slot']}: {t['nozzle_mm']} mm {t['hotend']}, holds {t['preset'] or 'nothing'} "
                          f"#{t['colour']}" + (", on the carriage" if t["mounted"] else ""))
                for m in data["feeder"]:
                    what = (f"{m['type']} {m['name'] or ''} #{m['colour']}, {m['remaining_percent']} % left"
                            if m["type"] else "empty")
                    print(f"feeder {m['feeder']} slot {m['slot']}: {what}")
        else:
            raise bambu.PrinterError(f"'{a.cmd}' {UNVERIFIED}")
    except bambu.PrinterError as exc:
        print(f"workshop-print: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
