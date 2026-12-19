"""Pause, resume or stop the job the P3C is running, with the standard Bambu LAN MQTT `print` commands.

Each is one message on `device/<serial>/request`: `{"print": {"command": "pause"|"resume"|"stop",
"sequence_id": ..., "param": ""}}`, as Bambu Studio and ha-bambulab send it, published with `send.publish`.
The P3C takes unsigned local commands only with Developer mode on (it is, since 2026-12-18; `status` says
"local commands: open"). Agents use these only when a person asks (README, "Leave a running print alone").

Each command reads the printer first and refuses when it makes no sense (pause an idle printer, resume a job
that is not paused), then reads it again until the report shows the new state.
"""
import random
import time

from workshop.printing import bambu, send

#: The states each command acts from, and the states that show it took effect.
FROM = {"pause": ("RUNNING",), "resume": ("PAUSE",), "stop": ("RUNNING", "PREPARE", "PAUSE")}
TO = {"pause": ("PAUSE",), "resume": ("RUNNING",), "stop": ("IDLE", "FINISH", "FAILED")}
DOING = {"pause": "pausing", "resume": "resuming", "stop": "stopping"}


def command(action, seq=None):
    """The MQTT payload for pause, resume or stop."""
    if action not in FROM:
        raise ValueError(f"unknown print command {action!r}")
    return {"print": {"sequence_id": str(seq or random.randint(20000, 29999)), "command": action, "param": ""}}


def _where(report):
    st = bambu.status(report)
    return f"'{st['job']}' at layer {st['layer'][0]}/{st['layer'][1]} ({st['state']})"


def control(action, confirmed=False, cfg=None, fetch=None, publish_fn=None, sleep=time.sleep,
            clock=time.monotonic, wait_s=60.0, every=3.0, out=print):
    """Send one command and confirm it from the printer's report. 0: confirmed; 1: refused; 2: not confirmed.

    `stop` cancels the job for good and needs `confirmed` (the CLI's --yes).
    """
    cfg = cfg or bambu.load_config()
    fetch = fetch or (lambda: bambu.fetch_report(cfg))
    report = fetch()
    state = report.get("gcode_state")
    if state not in FROM[action]:
        out(f"nothing to {action}: the printer is {state}" + (f" with '{report.get('subtask_name')}'"
                                                              if report.get("subtask_name") else ""))
        return 1
    if action == "stop" and not confirmed:
        out(f"stop cancels {_where(report)} for good: it cannot be resumed, and the part on the plate is lost "
            "unless it is reprinted from the start. Run 'workshop-print stop --yes' when the person has asked for that")
        return 1
    out(f"{DOING[action]} {_where(report)}")
    (publish_fn or send.publish)(cfg, command(action))
    end = clock() + wait_s
    while True:
        sleep(every)
        try:
            report = fetch()
        except bambu.PrinterError as exc:
            out(f"no report ({exc}); trying again")
            report = {}
        if report.get("gcode_state") in TO[action]:
            alerts = "".join(f"; {a}" for a in bambu.alerts(report))
            out(f"done: the printer reports {report['gcode_state']}, stage {bambu.stage_name(report.get('stg_cur'))}"
                + alerts)
            return 0
        if clock() >= end:
            out(f"sent, but after {wait_s:g} s the printer still reports {report.get('gcode_state')}: "
                "look at Bambu Studio's Device tab or the printer's screen")
            return 2
