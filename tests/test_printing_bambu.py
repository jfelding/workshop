import json

import pytest

from workshop.printing import bambu, cli

# A small hand-written report; the real one is tests/data_p3c_report.json.
REPORT = {
    "gcode_state": "RUNNING", "subtask_name": "knob", "mc_percent": 40, "mc_remaining_time": 7,
    "layer_num": 16, "total_layer_num": 40, "nozzle_temper": 220.0, "bed_temper": 55.0, "hms": [],
    "ams": {"ams": [{"id": "33", "tray": [
        {"id": "0", "tray_type": "PLA", "tray_sub_brands": "PLA Basic", "tray_color": "00AE42FF", "remain": 80,
         "nozzle_temp_min": "190", "nozzle_temp_max": "230", "tray_info_idx": "GFA00"},
        {"id": "1", "tray_type": "", "remain": -1},
    ]}]},
}


def test_status_and_materials_read_a_report():
    assert bambu.status(REPORT)["state"] == "RUNNING" and not bambu.is_idle(REPORT)
    assert bambu.is_idle({"gcode_state": "FINISH"})
    assert not bambu.is_idle({})                      # no state is not proof of idle
    loaded, empty = bambu.materials(REPORT)
    assert (loaded["type"], loaded["colour"], loaded["remaining_percent"]) == ("PLA", "00AE42", 80)
    assert empty["type"] is None and empty["remaining_percent"] is None


def test_a_real_p3c_report_parses():
    # Captured by listening on 2026-12-16 (firmware 01.01.00.00, mid-print), trimmed, identities removed.
    from pathlib import Path
    report = json.loads((Path(__file__).parent / "data_p3c_report.json").read_text())
    st = bambu.status(report)
    assert st["state"] == "RUNNING" and st["nozzle_c"] == 255.0 and st["active_slot"] == "4"
    assert st["chamber_c"] == 33 and st["commands_locked"] is True and st["local_video"] is False
    slots = bambu.materials(report)
    assert [m["type"] for m in slots] == ["PETG", "PLA", "PLA", "PETG", "PETG", None, None]
    tools = bambu.tools(report)
    assert len(tools) == 5 and {t["nozzle_mm"] for t in tools} == {0.4}
    assert [t["slot"] for t in tools if t["mounted"]] == [4]


def test_summary_reads_a_sliced_job(tmp_path):
    (tmp_path / "result.json").write_text(json.dumps({"sliced_plates": [{
        "id": 1, "main_predication": 215.5, "total_predication": 660.4, "filament_change_times": 0,
        "filaments": [{"total_used_g": 1.256}], "objects": [{"name": "knob.stl"}], "warning_message": ""}]}))
    (tmp_path / "plate_1.gcode").write_text(
        "; total layer number: 40\n; max_z_height: 8.00\nM140 S55\nM104 S0 A\nM109 S220\nM104 I0 S140\n")
    (p,) = bambu.summary(tmp_path)
    assert (p["layers"], p["max_z"], p["grams"]) == (40, 8.0, [1.26])
    assert p["nozzle_targets"] == [140, 220] and p["bed_targets"] == [55]


def test_credentials_must_exist_and_be_private(tmp_path):
    cfg = tmp_path / "printers.toml"
    with pytest.raises(bambu.PrinterError, match="no printer credentials"):
        bambu.load_config(cfg)
    cfg.write_text('[bambulab-p3c]\nhost = "h"\nserial = "s"\naccess_code = "c"\n')
    cfg.chmod(0o644)
    with pytest.raises(bambu.PrinterError, match="chmod 600"):
        bambu.load_config(cfg)
    cfg.chmod(0o600)
    assert bambu.load_config(cfg)["serial"] == "s"


@pytest.mark.parametrize("argv", [["send", "--no-start"], ["start"]])
def test_send_and_start_refuse(argv, capsys):
    assert cli.main(argv) == 1
    assert "not been verified" in capsys.readouterr().err


def test_open_hands_the_job_to_bambu_studio_and_sends_nothing(tmp_path, monkeypatch, capsys):
    ran = []
    monkeypatch.setattr(cli.subprocess, "run", lambda cmd, check: ran.append(cmd))
    monkeypatch.setattr(cli.bambu, "summary", lambda job: [])
    monkeypatch.setattr(cli, "_studio_running", lambda: False)
    assert cli.main(["open", str(tmp_path)]) == 1          # no job.3mf there
    (tmp_path / "job.3mf").write_bytes(b"")
    (tmp_path / "process.json").write_text('{"wall_loops": "4", "sparse_infill_density": "40%"}')
    assert cli.main(["open", str(tmp_path)]) == 0
    assert ran == [["open", "-a", "BambuStudio", str(tmp_path / "job.3mf")]]
    out = capsys.readouterr().out
    assert "nothing was sent" in out and "Strength tab shows 4 walls, 40% infill" in out


def test_open_does_not_start_a_second_bambu_studio(tmp_path, monkeypatch, capsys):
    ran = []
    monkeypatch.setattr(cli.subprocess, "run", lambda cmd, check: ran.append(cmd))
    monkeypatch.setattr(cli.bambu, "summary", lambda job: [])
    monkeypatch.setattr(cli, "_studio_running", lambda: True)
    (tmp_path / "job.3mf").write_bytes(b"")
    assert cli.main(["open", str(tmp_path)]) == 0
    assert ran == []
    out = capsys.readouterr().out
    assert "Open Project (not Import)" in out and str((tmp_path / "job.3mf").resolve()) in out


def test_a_job_names_its_non_stock_settings_for_bambu_studio(tmp_path):
    import zipfile
    profiles, job = tmp_path / "profiles", tmp_path / "job"
    (profiles / "x-stock").mkdir(parents=True)
    job.mkdir()
    (profiles / "x-stock" / "process.json").write_text(
        json.dumps({"name": "std", "wall_loops": "2", "sparse_infill_density": "15%", "layer_height": "0.2"}))
    (job / "process.json").write_text(
        json.dumps({"name": "std", "wall_loops": "4", "sparse_infill_density": "20%", "layer_height": "0.2"}))
    with zipfile.ZipFile(job / "job.3mf", "w") as z:
        z.writestr("Metadata/project_settings.config",
                   json.dumps({"wall_loops": "4", "different_settings_to_system": ["", "", ""]}))
        z.writestr("Metadata/plate_1.gcode", "G1 X1\n")
    assert bambu.mark_changed_settings(job, profiles) == ["sparse_infill_density", "wall_loops"]
    with zipfile.ZipFile(job / "job.3mf") as z:
        cfg = json.loads(z.read("Metadata/project_settings.config"))
        assert cfg["different_settings_to_system"] == ["sparse_infill_density;wall_loops", "", ""]
        assert z.read("Metadata/plate_1.gcode") == b"G1 X1\n"
    (job / "process.json").write_text(json.dumps({"name": "other"}))
    with pytest.raises(bambu.PrinterError):
        bambu.mark_changed_settings(job, profiles)


def test_alerts_are_codes_bambu_studio_shows():
    assert bambu.alerts(REPORT) == []
    r = dict(REPORT, print_error=0x0C008016, hms=[{"attr": 0x0C000100, "code": 0x00010004}])
    assert bambu.alerts(r) == ["print error 0C00_8016", "HMS 0C00_0100_0001_0004"]


@pytest.mark.parametrize("report, verdict", [
    ({"gcode_state": "RUNNING", "layer_num": 0}, None),                      # start routine: not proof
    ({"gcode_state": "PREPARE", "layer_num": 0}, None),
    ({"gcode_state": "RUNNING", "layer_num": 1}, "printing"),
    ({"gcode_state": "RUNNING", "layer_num": 0, "hms": [{"attr": 1, "code": 2}]}, "fault"),
    ({"gcode_state": "RUNNING", "layer_num": 0, "print_error": 5}, "fault"),
    ({"gcode_state": "PAUSE", "layer_num": 0}, "fault"),
    ({"gcode_state": "FAILED"}, "fault"),
])
def test_start_verdict(report, verdict):
    assert bambu.start_verdict(report) == verdict


def test_watch_stops_on_an_alert_during_the_start_routine(capsys):
    reports = iter([{"gcode_state": "RUNNING", "layer_num": 0, "stg_cur": 13},
                    {"gcode_state": "RUNNING", "layer_num": 0, "stg_cur": 14},
                    {"gcode_state": "PAUSE", "layer_num": 0, "print_error": 0x0C008016}])
    assert cli.watch(fetch=lambda: next(reports), sleep=lambda s: None) == 1
    out = capsys.readouterr().out
    assert "0C00_8016" in out and "STOPPED" in out


def test_watch_succeeds_at_layer_one_and_times_out_otherwise(capsys):
    assert cli.watch(fetch=lambda: {"gcode_state": "RUNNING", "layer_num": 1}, sleep=lambda s: None) == 0
    t = iter(range(0, 10_000, 600))
    assert cli.watch(minutes=20, fetch=lambda: {"gcode_state": "RUNNING", "layer_num": 0},
                     sleep=lambda s: None, clock=lambda: next(t)) == 2
