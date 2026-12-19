"""workshop-print send: the port-6000 framing, filament mapping and the start command, without a printer."""
import hashlib
import json
import zipfile

import pytest

from workshop.printing import bambu, cli, send, tunnel


def reply(cmdtype, seq, result, **extra):
    body = json.dumps({"mtype": 12289, "cmdtype": cmdtype, "sequence": seq, "result": result, **extra}).encode()
    return tunnel.frame(tunnel.CTRL_REPLY, 0, body)


class FakeSocket:
    """Plays the printer's side: canned frames out, everything the client writes kept."""

    def __init__(self, *frames):
        self.incoming = b"".join(frames)
        self.sent = b""

    def sendall(self, data):
        self.sent += data

    def recv(self, n):
        out, self.incoming = self.incoming[:n], self.incoming[n:]
        return out

    def close(self):
        pass

    def frames(self):
        """The client's frames as (magic, payload)."""
        out, buf = [], self.sent
        while buf:
            length, magic, _seq, _ = tunnel.HEADER.unpack(buf[:16])
            out.append((magic, buf[16:16 + length]))
            buf = buf[16 + length:]
        return out


def session(*after_login):
    setup = tunnel.frame(tunnel.CTRL_REPLY, 0, json.dumps({"mtype": 12291, "sequence": 0, "result": 0}).encode())
    return FakeSocket(tunnel.frame(tunnel.LOGIN_ACK, 0, b"\0" * 4), setup, *after_login)


def test_frame_header_is_little_endian_length_magic_sequence():
    f = tunnel.frame(tunnel.CTRL, 7, b"abc")
    assert f[:16] == bytes.fromhex("03000000" "3f010201" "07000000" "00000000") and f[16:] == b"abc"


def test_login_pads_user_and_code_to_eight_bytes():
    assert tunnel.login_payload("12ab34cd") == b"bblp\0\0\0\0" + b"12ab34cd"


def test_chunks_cover_the_file_and_only_the_last_carries_its_md5():
    data = bytes(range(256)) * 10                     # 2560 bytes in 1 KiB chunks: 3 fragments
    parts = list(tunnel.chunks(data, 1024))
    assert [r["offset"] for r, _ in parts] == [0, 1024, 2048] and b"".join(p for _, p in parts) == data
    assert [("file_md5" in r) for r, _ in parts] == [False, False, True]
    assert parts[-1][0]["file_md5"] == hashlib.md5(data).hexdigest() and parts[-1][0]["size"] == 512


def test_upload_sends_every_fragment_before_reading_the_final_reply():
    data = b"x" * 2500
    sock = session(reply(5, 2, 1, reply={"chunk_size": 1, "offset": 0}), reply(5, 2, 0))
    with tunnel.Tunnel("h", "code1234", sock=sock) as t:
        assert t.upload("job.gcode.3mf", data)["result"] == 0
    frames = sock.frames()
    assert frames[0] == (tunnel.LOGIN, tunnel.login_payload("code1234"))
    init = json.loads(frames[2][1])
    assert init["cmdtype"] == 5 and init["req"] == {"type": "model", "storage": "emmc", "path": "job.gcode.3mf",
                                                    "total": 2500}
    pieces = [f[1].split(b"\n\n", 1) for f in frames[3:]]
    assert [json.loads(h)["req"]["frag_id"] for h, _ in pieces] == [0, 1, 2]
    assert b"".join(p for _, p in pieces) == data


def test_upload_overwrites_an_existing_name_and_reports_a_failure():
    sock = session(reply(5, 2, 19, reply={"chunk_size": 255}), reply(5, 2, -9203))
    with pytest.raises(tunnel.TunnelError, match="-9203"):
        with tunnel.Tunnel("h", "c", sock=sock) as t:
            t.upload("a.gcode.3mf", b"abc")


def test_a_refused_login_names_the_access_code():
    with pytest.raises(tunnel.TunnelError, match="access code"):
        with tunnel.Tunnel("h", "c", sock=FakeSocket(tunnel.frame(tunnel.CTRL_REPLY, 0, b"{}"))):
            pass


def test_a_stale_reply_is_skipped():
    sock = session(reply(7, 99, 0), reply(7, 1, 0, reply={"upload_storage": ["emmc"]}))
    with tunnel.Tunnel("h", "c", sock=sock) as t:
        assert t.abilities() == {"upload_storage": ["emmc"]}


# ---- the job and the printer's spools ---------------------------------------------------------------------

SLICE_INFO = """<config><plate><metadata key="index" value="1"/><metadata key="prediction" value="2627"/>
<metadata key="weight" value="17.81"/>
<filament id="1" tray_info_idx="GFG00" type="PETG" color="#DBC8B6" used_g="7.93"/>
<filament id="2" tray_info_idx="GFG99" type="PETG" color="#000000" used_g="9.88"/></plate></config>"""


def tray(i, kind, colour):
    return {"id": str(i), "tray_type": kind, "tray_color": colour + "FF", "remain": 50} if kind else \
        {"id": str(i), "tray_type": "", "remain": -1}


IDLE = {"gcode_state": "FINISH", "subtask_name": "last", "ams": {"ams": [{"id": "33", "tray": [
    tray(0, "PETG", "000000"), tray(1, "PETG", "000000"), tray(2, "PLA", "00AE42"), tray(3, "PETG", "688197"),
    tray(4, "PETG", "DBC8B6"), tray(5, "", ""), tray(6, "", "")]}]}}


@pytest.fixture
def job(tmp_path):
    f = tmp_path / "Horse Kit (custom).3mf"
    with zipfile.ZipFile(f, "w") as z:
        z.writestr("Metadata/plate_1.gcode", "G28\n")
        z.writestr("Metadata/slice_info.config", SLICE_INFO)
    return f


def test_job_info_reads_the_plate_filaments(job):
    info = send.job_info(job)
    assert [(f["id"], f["colour"], f["grams"]) for f in info["filaments"]] == [(1, "DBC8B6", 7.93), (2, "000000", 9.88)]
    with pytest.raises(bambu.PrinterError, match="plate 2"):
        send.job_info(job, plate=2)


def test_auto_map_refuses_two_spools_of_the_same_colour(job):
    loaded = send.loaded_spools(IDLE)
    with pytest.raises(bambu.PrinterError, match="filament 2 .*2 loaded"):
        send.auto_map(send.job_info(job)["filaments"], loaded)


def test_map_by_hand_and_check_it(job):
    fil, loaded = send.job_info(job)["filaments"], send.loaded_spools(IDLE)
    mapping = send.parse_map("4,0", fil, loaded)
    assert mapping == {1: (33, 4), 2: (33, 0)} and send.check_map(mapping, fil, loaded) == []
    with pytest.raises(bambu.PrinterError, match="empty"):
        send.check_map(send.parse_map("4,5", fil, loaded), fil, loaded)
    with pytest.raises(bambu.PrinterError, match="holds PLA"):
        send.check_map(send.parse_map("2,0", fil, loaded), fil, loaded)
    assert "holds #688197" in send.check_map(send.parse_map("3,0", fil, loaded), fil, loaded)[0]
    one = fil[:1]                                   # one filament: the colour is the person's pick, not a mismatch
    assert send.check_map({1: (33, 3)}, one, loaded) == []


def test_start_command_matches_what_studio_sent(job):
    """Studio's job of 2026-12-19 read back from the printer as mapping [8452, 8448]."""
    fil = send.job_info(job)["filaments"]
    p = send.start_command("Horse_Kit_custom.gcode.3mf", {1: (33, 4), 2: (33, 0)}, fil, seq=20001)["print"]
    assert p["ams_mapping"] == [8452, 8448]
    assert p["ams_mapping2"] == [{"ams_id": 33, "slot_id": 4}, {"ams_id": 33, "slot_id": 0}]
    assert p["url"] == "brtc://emmc/Horse_Kit_custom.gcode.3mf" and p["param"] == "Metadata/plate_1.gcode"
    assert (p["bed_type"], p["bed_leveling"], p["flow_cali"], p["layer_inspect"]) == ("textured_plate", False, False, True)
    assert (p["auto_bed_leveling"], p["extrude_cali_flag"], p["nozzle_offset_cali"]) == (0, 0, 2)
    on = send.start_command("x.gcode.3mf", {1: (33, 4), 2: (33, 0)}, fil, bed_leveling=True, flow_cali=True)["print"]
    assert (on["auto_bed_leveling"], on["extrude_cali_flag"]) == (1, 1)
    assert p["sequence_id"] == "20001" and p["command"] == "project_file"


def test_remote_name_is_safe_and_names_a_job_by_its_directory(tmp_path):
    assert send.remote_name(tmp_path / "knob-20261219-1100" / "job.3mf") == "knob-20261219-1100.gcode.3mf"
    assert send.remote_name(tmp_path / "Horse Kit (custom).3mf") == "Horse_Kit_custom_.gcode.3mf"


def test_send_refuses_while_a_job_is_running(job):
    busy = {**IDLE, "gcode_state": "RUNNING", "subtask_name": "butterflies"}
    with pytest.raises(bambu.PrinterError, match="RUNNING with 'butterflies'"):
        send.send(job, map_text="4,0", cfg={"host": "h", "access_code": "c", "serial": "s"}, fetch=lambda: busy)


def test_send_uploads_then_starts(job, monkeypatch):
    monkeypatch.setattr(send.time, "sleep", lambda s: None)
    sock, sent = session(reply(5, 2, 1, reply={"chunk_size": 255}), reply(5, 2, 0)), []
    cfg = {"host": "h", "access_code": "c", "serial": "s"}
    name = send.send(job, map_text="4,0", cfg=cfg, fetch=lambda: IDLE, out=lambda *a: None,
                     tunnel=tunnel.Tunnel("h", "c", sock=sock), publish_fn=lambda c, p: sent.append(p))
    assert name == "Horse_Kit_custom_.gcode.3mf"
    assert sent[0]["print"]["file"] == name and sent[0]["print"]["ams_mapping"] == [8452, 8448]


def test_cli_send_reports_a_refusal(job, monkeypatch, capsys):
    monkeypatch.setattr(send.bambu, "load_config", lambda: {"host": "h", "access_code": "c", "serial": "s"})
    monkeypatch.setattr(send.bambu, "fetch_report", lambda cfg: {**IDLE, "gcode_state": "RUNNING"})
    assert cli.main(["send", str(job), "--map", "4,0"]) == 1
    assert "leave it alone" in capsys.readouterr().err


def _with_tools(mounted):
    """IDLE plus a rack of tools 2-4, `mounted` on the carriage (its snow equals the extruder's)."""
    return {**IDLE, "device": {"extruder": {"info": [{"snow": f"t{mounted}"}]},
                               "nozzle": {"info": [{"addr_id": n, "snow": f"t{n}"} for n in (2, 3, 4)]}}}


def test_tool_note_names_a_swap_and_the_spool_already_mounted(job):
    """2026-12-19: slate (slot 3) sent with beige's tool 4 on the carriage; the swap and offset calibration cost ~1 min."""
    one = send.job_info(job)["filaments"][:1]
    note = send.tool_note({1: (33, 3)}, one, _with_tools(4))
    assert "tool 4 is on the carriage" in note and "--map 4 would skip it" in note
    assert send.tool_note({1: (33, 4)}, one, _with_tools(4)) is None
    assert send.tool_note({1: (33, 3)}, one, IDLE) is None          # no tool data: say nothing


# ---- a filament preset with no colour ---------------------------------------------------------------------

def _one_filament_job(directory, colour_attr):
    """A workshop-print job directory: job.3mf with one PETG filament and the preset as filament.json."""
    directory.mkdir()
    with zipfile.ZipFile(directory / "job.3mf", "w") as z:
        z.writestr("Metadata/plate_1.gcode", "G28\n")
        z.writestr("Metadata/slice_info.config", '<config><plate><metadata key="index" value="1"/>'
                   f'<filament id="1" tray_info_idx="GFG00" type="PETG" {colour_attr} used_g="9.45"/></plate></config>')
    (directory / "filament.json").write_text(json.dumps({"name": "Bambu PETG Basic @BBL P3C"}))
    return directory


def test_a_job_without_a_colour_says_so(tmp_path):
    job = _one_filament_job(tmp_path / "bare", "")
    fil = send.job_info(job / "job.3mf")["filaments"]
    assert fil[0]["colour"] is None and send.colour(None) == "(colour not set in preset)"
    assert send.colour("DBC8B6") == "#DBC8B6"


def test_studio_placeholder_colour_from_a_preset_without_one_is_dropped(tmp_path):
    """2026-12-19: the profiles' presets carry no filament_colour; Studio then writes #00AE42 into the slice."""
    job = _one_filament_job(tmp_path / "xa-bumper", 'color="#00AE42"')
    fil = send.job_info(send.job_file(job))["filaments"]
    assert fil[0]["colour"] == "00AE42" and send.unset_colours(job, fil)[0]["colour"] is None
    (job / "filament.json").write_text(json.dumps({"filament_colour": ["#DBC8B6"]}))
    assert send.unset_colours(job, fil)[0]["colour"] == "00AE42"             # a preset with a colour keeps it
    assert send.unset_colours(job / "job.3mf", fil)[0]["colour"] == "00AE42"  # a bare .3mf: nothing to read


def test_no_colour_maps_by_type_alone_and_never_warns_about_colour():
    loaded = send.loaded_spools(IDLE)
    pla = [{"id": 1, "type": "PLA", "colour": None, "grams": 1.0}]
    assert send.auto_map(pla, loaded) == {1: (33, 2)}                       # the only PLA spool
    petg = [{"id": 1, "type": "PETG", "colour": None, "grams": 1.0}]
    with pytest.raises(bambu.PrinterError, match=r"\(PETG, colour not set in preset\): 4 PETG spool"):
        send.auto_map(petg, loaded)
    two = [{"id": 1, "type": "PETG", "colour": None}, {"id": 2, "type": "PETG", "colour": "000000"}]
    assert send.check_map({1: (33, 3), 2: (33, 0)}, two, loaded) == []


def test_send_prints_the_stand_in_not_a_blank(tmp_path, monkeypatch):
    monkeypatch.setattr(send.time, "sleep", lambda s: None)
    job = _one_filament_job(tmp_path / "bumper", 'color="#00AE42"')
    sock, lines = session(reply(5, 2, 1, reply={"chunk_size": 255}), reply(5, 2, 0)), []
    send.send(job, map_text="4", cfg={"host": "h", "access_code": "c", "serial": "s"}, fetch=lambda: IDLE,
              out=lines.append, tunnel=tunnel.Tunnel("h", "c", sock=sock), publish_fn=lambda c, p: None)
    assert "filament 1 PETG (colour not set in preset) 9.45 g → feeder 33 slot 4" in lines
    assert not any("#00AE42" in line or "# " in line for line in lines)
