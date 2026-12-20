"""HMS and print-error meanings. The tables here are made up: Bambu's own text is not ours to copy."""
import json

from workshop.printing import cli, hms, web
from workshop.printing.hms_notes import HARMLESS, NOTES


def _table(path, ver, hms_rows=(), error_rows=()):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"result": 0, "ver": ver, "data": {
        "device_hms": {"ver": ver, "en": [{"ecode": c, "intro": t} for c, t in hms_rows]},
        "device_error": {"ver": ver, "en": [{"ecode": c, "intro": t} for c, t in error_rows]}}}))


def _studio(root):
    _table(root / "local" / "hms_en_331.json", 202601010000,
           [("0500010000030007", "old words"), ("0C00010000010004", "")], [("03008042", "fake door text")])
    _table(root / "cloud" / "hms_en_331.json", 202612010000, [("0500010000030007", "new words\nline two\x1b[31m")])
    _table(root / "local" / "hms_en_32X.json", 202612150000,
           [("0500010000030007", "other model"), ("0C00010000010004", "fake camera text")])
    _table(root / "local" / "hms_de_331.json", 202612310000, [("0500010000030007", "deutsch")])
    return [root]


def test_the_newest_table_for_our_model_wins_and_its_text_is_cleaned(tmp_path):
    roots = _studio(tmp_path)
    assert hms.lookup("HMS 0500_0100_0003_0007", "331ABC", root_dirs=roots) == (
        "new words line two [31m", "Bambu Studio cloud table 202612010000")


def test_print_errors_come_from_the_device_error_section(tmp_path):
    assert hms.lookup("print error 0300_8042", "331ABC", root_dirs=_studio(tmp_path))[0] == "fake door text"


def test_another_models_table_is_the_fallback_and_says_so(tmp_path):
    roots = _studio(tmp_path)
    meaning, source = hms.lookup("HMS 0C00_0100_0001_0004", "331ABC", root_dirs=roots)  # empty in ours
    assert meaning == "fake camera text" and "another model" in source
    assert hms.lookup("HMS 0500_0100_0003_0007", None, root_dirs=roots)[0] == "other model"   # newest of all


def test_no_tables_and_unlisted_codes_degrade_to_words(tmp_path):
    assert hms.explain("HMS 0500_0100_0003_0007", "331", root_dirs=[tmp_path / "missing"])["meaning"] == hms.NO_TABLES
    assert hms.explain("HMS FFFF_0000_0000_0001", "331", root_dirs=_studio(tmp_path))["meaning"] == hms.NOT_LISTED
    (tmp_path / "bad").mkdir()
    (tmp_path / "bad" / "hms_en_331.json").write_text("{not json")
    assert hms.explain("HMS 0500_0100_0003_0007", "331", root_dirs=[tmp_path / "bad"])["meaning"] == hms.NOT_LISTED


def test_bambu_hms_dir_points_at_a_copied_folder(tmp_path, monkeypatch):
    _studio(tmp_path)
    monkeypatch.setenv(hms.ENV, str(tmp_path / "cloud"))
    assert hms.lookup("HMS 0500_0100_0003_0007", "331ABC")[0] == "new words line two [31m"


def test_long_text_is_capped():
    assert len(hms.clean("x" * 5000)) == hms.MAX_TEXT


def test_our_verdicts_are_keyed_as_alerts_writes_them():
    assert NOTES["HMS 0500_0100_0003_0007"].verdict == HARMLESS
    for alert, note in NOTES.items():
        kind, _, code = alert.rpartition(" ")
        assert kind in ("HMS", "print error") and len(code.replace("_", "")) == (16 if kind == "HMS" else 8)
        assert note.verdict in (hms_notes_verdicts := {"harmless", "stop and tell the person"}), hms_notes_verdicts
        assert len(note.date) == 10


def test_watch_explains_each_alert_once_without_changing_its_verdict(tmp_path, monkeypatch, capsys):
    _studio(tmp_path)
    monkeypatch.setenv(hms.ENV, str(tmp_path))
    notice = [{"attr": 0x05000100, "code": 0x00030007}]
    reports = iter([{"gcode_state": "RUNNING", "layer_num": 0, "stg_cur": 13, "hms": notice},
                    {"gcode_state": "RUNNING", "layer_num": 0, "stg_cur": 14, "hms": notice},
                    {"gcode_state": "RUNNING", "layer_num": 1, "stg_cur": 0, "hms": notice}])
    assert cli.watch(fetch=lambda: next(reports), sleep=lambda s: None, serial="331ABC") == 0
    out = capsys.readouterr().out
    assert out.count("new words") == 1 and "ours (2026-12-19): harmless" in out
    reports = iter([{"gcode_state": "PAUSE", "layer_num": 0, "print_error": 0x03008042}])
    assert cli.watch(fetch=lambda: next(reports), sleep=lambda s: None, serial="331ABC") == 1
    out = capsys.readouterr().out
    assert "fake door text" in out and "stop and tell the person" in out and "STOPPED" in out


def test_the_phone_page_gets_meanings_but_never_the_serial(tmp_path, monkeypatch):
    _studio(tmp_path)
    monkeypatch.setenv(hms.ENV, str(tmp_path))
    data = web.public_status({"gcode_state": "RUNNING", "hms": [{"attr": 0x05000100, "code": 0x00030007}]},
                             0.5, serial="331SECRETSERIAL")
    assert data["alerts"] == ["HMS 0500_0100_0003_0007"]
    assert data["alert_details"] == [{"alert": "HMS 0500_0100_0003_0007", "meaning": "new words line two [31m",
                                      "verdict": HARMLESS, "note": NOTES["HMS 0500_0100_0003_0007"].note}]
    assert "SECRET" not in json.dumps(data)
