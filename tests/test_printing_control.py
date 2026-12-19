"""workshop-print pause / resume / stop, and watch around a pause, without a printer."""
import pytest

from workshop.printing import cli, control

CFG = {"host": "h", "access_code": "c", "serial": "s"}
RUNNING = {"gcode_state": "RUNNING", "subtask_name": "knob", "layer_num": 57, "total_layer_num": 120, "stg_cur": 0}
PAUSED = {**RUNNING, "gcode_state": "PAUSE", "stg_cur": 16}


def run(action, reports, confirmed=False):
    reports, sent, lines = iter(reports), [], []
    t = iter(range(0, 10_000, 3))
    code = control.control(action, confirmed, cfg=CFG, fetch=lambda: next(reports),
                           publish_fn=lambda cfg, p: sent.append(p), sleep=lambda s: None,
                           clock=lambda: next(t), out=lines.append)
    return code, sent, "\n".join(lines)


def test_commands_are_the_standard_bambu_print_commands():
    assert control.command("pause", seq=20001) == {"print": {"sequence_id": "20001", "command": "pause", "param": ""}}
    assert control.command("stop")["print"]["command"] == "stop"
    with pytest.raises(ValueError):
        control.command("skip_objects")


def test_pause_sends_once_and_confirms_from_the_report():
    code, sent, out = run("pause", [RUNNING, RUNNING, PAUSED])
    assert code == 0 and [p["print"]["command"] for p in sent] == ["pause"]
    assert "pausing 'knob' at layer 57/120" in out and "reports PAUSE, stage 16 paused by the user" in out


def test_resume_refuses_a_job_that_is_not_paused():
    code, sent, out = run("resume", [RUNNING])
    assert code == 1 and sent == [] and "nothing to resume: the printer is RUNNING" in out


def test_pause_refuses_an_idle_printer():
    code, sent, _ = run("pause", [{"gcode_state": "FINISH"}])
    assert code == 1 and sent == []


def test_stop_needs_yes_and_then_waits_for_the_job_to_end():
    code, sent, out = run("stop", [PAUSED])
    assert code == 1 and sent == [] and "--yes" in out and "cannot be resumed" in out
    code, sent, _ = run("stop", [PAUSED, {"gcode_state": "FAILED", "stg_cur": 255}], confirmed=True)
    assert code == 0 and sent[0]["print"]["command"] == "stop"


def test_a_command_the_report_never_confirms_exits_2():
    code, sent, out = run("resume", [PAUSED] + [PAUSED] * 100)
    assert code == 2 and len(sent) == 1 and "still reports PAUSE" in out


def test_cli_stop_without_yes_publishes_nothing(monkeypatch, capsys):
    monkeypatch.setattr(control.bambu, "load_config", lambda: CFG)
    monkeypatch.setattr(control.bambu, "fetch_report", lambda cfg: RUNNING)
    monkeypatch.setattr(control.send, "publish", lambda cfg, p: pytest.fail("published"))
    assert cli.main(["stop"]) == 1
    assert "--yes" in capsys.readouterr().out


# ---- watch around a pause ---------------------------------------------------------------------------------

def test_watch_names_a_mid_print_pause_and_its_alerts(capsys):
    hms = [{"attr": 0x05000100, "code": 0x00030007}]
    reports = iter([RUNNING, {**PAUSED, "print_error": 0x0C008016, "hms": hms}])
    assert cli.watch(fetch=lambda: next(reports), sleep=lambda s: None, to_end=True) == 1
    out = capsys.readouterr().out
    assert "PAUSED at layer 57/120, stage 16 paused by the user" in out
    assert "print error 0C00_8016, HMS 0500_0100_0003_0007" in out and "not cancelled" in out


def test_watch_on_a_job_already_paused_says_so(capsys):
    assert cli.watch(fetch=lambda: PAUSED, sleep=lambda s: None) == 1
    out = capsys.readouterr().out
    assert "PAUSED at layer 57/120" in out and "names no print error" in out


def test_watch_after_a_resume_does_not_announce_layer_one_again(capsys):
    """After a resume the printer may heat first (a stage other than 0) before it prints on at the same layer."""
    reports = iter([{**RUNNING, "stg_cur": 7}, RUNNING, {**RUNNING, "gcode_state": "FINISH", "stg_cur": 255}])
    assert cli.watch(fetch=lambda: next(reports), sleep=lambda s: None, to_end=True) == 0
    out = capsys.readouterr().out
    assert "layer 1 is printing" not in out and "printing at layer 57/120, past layer 1" in out and "finished" in out
