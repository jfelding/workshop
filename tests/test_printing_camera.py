"""Camera and phone page for the P3C, offline: a fake ffmpeg stands in for the printer's stream."""
import http.client
import json
import os
import threading
import time
from pathlib import Path

import pytest

from workshop.printing import bambu, camera, web

CFG = {"host": "10.9.8.7", "serial": "331FAKESERIAL", "access_code": "s3cr/t@x"}
REPORT = json.loads((Path(__file__).parent / "data_p3c_report.json").read_text())
JPEG = b"\xff\xd8" + b"\x00" * 50 + b"\xff\xd9"


def test_stream_url_takes_port_and_path_from_the_report_and_the_address_from_the_config():
    url = camera.stream_url({"ipcam": {"rtsp_url": "rtsps://192.168.1.2:322/streaming/live/1"}}, CFG)
    assert url == "rtsps://bblp:s3cr%2Ft%40x@10.9.8.7:322/streaming/live/1"
    assert camera.stream_url({}, CFG).endswith("@10.9.8.7:322/streaming/live/1")       # no field: P3C default
    with pytest.raises(bambu.PrinterError, match="local video is off"):
        camera.stream_url({"ipcam": {"rtsp_url": "disable"}}, CFG)
    with pytest.raises(bambu.PrinterError, match="unknown kind"):
        camera.stream_url({"ipcam": {"rtsp_url": "http://x/y"}}, CFG)


def test_redact_hides_the_access_code_address_and_serial_in_any_form():
    url = camera.stream_url({}, CFG)
    text = camera.redact(f"Error opening input {url} for 331FAKESERIAL (s3cr/t@x)", CFG)
    for secret in ("s3cr", "10.9.8.7", "331FAKESERIAL", "%2F"):
        assert secret not in text
    assert camera.redact("rtsps://someone:pw@host/x", {}) == "rtsps://<login>@host/x"


def test_the_address_goes_to_ffmpeg_on_stdin_never_on_its_command_line():
    url = camera.stream_url({}, CFG)
    script = camera.concat_script(url).decode()
    assert f"file '{url}'" in script and "option rtsp_transport tcp" in script
    assert "'\\''" in camera.concat_script("rtsps://a'b").decode()                   # a quote cannot end the name
    for cmd in (camera.snapshot_cmd("x.jpg"), camera.player_cmd(), camera.stream_cmd()):
        assert not any(CFG["access_code"] in a or CFG["host"] in a for a in cmd)
        assert cmd[cmd.index("-i") + 1] == "pipe:0"


def test_snapshot_feeds_the_script_and_reports_errors_redacted(tmp_path):
    seen = {}

    def run(cmd, input, **_kw):
        seen["cmd"], seen["input"] = cmd, input
        return type("R", (), {"returncode": 1, "stderr": f"{camera.stream_url({}, CFG)}: 401 Unauthorized".encode()})

    with pytest.raises(bambu.PrinterError) as err:
        camera.snapshot(CFG, {}, tmp_path / "a.jpg", run=run)
    assert b"s3cr%2Ft%40x" in seen["input"] and "s3cr" not in str(err.value) and "401" in str(err.value)


def test_split_jpegs_keeps_the_unfinished_rest():
    frames, rest = camera.split_jpegs(b"junk" + JPEG + JPEG + b"\xff\xd8partial")
    assert frames == [JPEG, JPEG] and rest == b"\xff\xd8partial"
    assert camera.split_jpegs(b"no frame here") == ([], b"")


class FakeFfmpeg:
    """A stand-in ffmpeg: writes a JPEG every 10 ms on a real pipe until terminated or `frames` run out."""
    started = []

    def __init__(self, cmd, stdin=None, stdout=None, stderr=None, frames=10_000):
        self.cmd, self.returncode = cmd, None
        r, w = os.pipe()
        self.stdout, self._w = os.fdopen(r, "rb"), os.fdopen(w, "wb", buffering=0)
        self.stderr = iter([b"some warning\n"])
        self.stdin = type("In", (), {"write": lambda s, b: setattr(self, "script", b), "close": lambda s: None})()
        self._stop = threading.Event()
        FakeFfmpeg.started.append(self)
        threading.Thread(target=self._run, args=(frames,), daemon=True).start()

    def _run(self, frames):
        for _ in range(frames):
            if self._stop.wait(0.01):
                break
            try:
                self._w.write(JPEG)
            except OSError:
                break
        self._w.close()
        self.returncode = self.returncode if self.returncode is not None else 0

    def poll(self):
        return self.returncode

    def terminate(self):
        self.returncode = -15
        self._stop.set()

    kill = terminate

    def wait(self, timeout=None):
        self._stop.set()
        return self.returncode


@pytest.fixture
def hub():
    FakeFfmpeg.started = []
    h = camera.CameraHub(lambda: camera.stream_url({}, CFG), CFG, idle_s=0.3, stall_s=1.0, popen=FakeFfmpeg)
    yield h
    h.idle_s = 0


def _until(cond, timeout=5.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if cond():
            return True
        time.sleep(0.02)
    return False


def test_one_ffmpeg_serves_every_viewer_and_stops_when_they_leave(hub):
    hub.acquire()
    hub.acquire()
    seq, frame = hub.wait_frame(0, timeout=5)
    assert frame == JPEG and seq > 0
    assert hub.wait_frame(seq, timeout=5)[0] > seq                   # newer frames keep coming
    assert len(FakeFfmpeg.started) == 1 and hub.stats()["viewers"] == 2
    assert b"s3cr%2Ft%40x" in FakeFfmpeg.started[0].script
    hub.release()
    hub.release()
    assert _until(lambda: not hub.stats()["running"] and not hub._thread.is_alive())
    assert hub.wait_frame(0, timeout=0.1)[1] is None                  # an old frame is not served later


def test_the_stream_restarts_after_ffmpeg_exits(hub):
    hub.acquire()
    assert hub.wait_frame(0, timeout=5)[1]
    FakeFfmpeg.started[0].terminate()                                 # the camera dropped
    assert _until(lambda: len(FakeFfmpeg.started) == 2 and hub.stats()["running"])
    assert hub.restarts == 1 and hub.wait_frame(hub._seq, timeout=5)[1]
    hub.release()


def test_an_unreachable_printer_is_retried_and_reported_redacted():
    calls = []

    def source():
        calls.append(1)
        raise bambu.PrinterError(f"cannot reach {CFG['host']}:8883")

    h = camera.CameraHub(source, CFG, idle_s=0.1, popen=FakeFfmpeg)
    h.acquire()
    assert _until(lambda: h.last_error is not None)
    assert CFG["host"] not in h.stats()["error"] and "<host>" in h.stats()["error"]
    h.release()


class FakeFeed:
    connected = True
    serial = CFG["serial"]          # the real feed passes it to the HMS lookup; it must not reach the page

    def report(self, wait_s=0.0):
        return dict(REPORT, ipcam={"rtsp_url": f"rtsps://{CFG['host']}:322/streaming/live/1"},
                    sn=CFG["serial"], net={"info": [{"ip": CFG["host"]}]}), 1.0

    def close_if_idle(self):
        pass


@pytest.fixture
def server(hub):
    srv = web.Server(("127.0.0.1", 0), FakeFeed(), hub, allow_hosts=["printer-box"], first_frame_timeout=3.0,
                     log=lambda msg: None)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv
    srv.shutdown()
    srv.server_close()


def _get(srv, path, method="GET", host=None, read=True):
    c = http.client.HTTPConnection(*srv.server_address, timeout=10)
    c.request(method, path, headers={"Host": host} if host else {})
    r = c.getresponse()
    return r, (r.read() if read else None), c


def test_the_page_and_status_carry_no_secret(server):
    for path in ("/", "/app.js", "/app.css", "/icon.svg", "/api/status", "/healthz"):
        r, body, _c = _get(server, path)
        assert r.status == 200, path
        assert "default-src 'none'" in r.getheader("Content-Security-Policy")
        for secret in CFG.values():
            assert secret.encode() not in body, (path, secret)
    status = json.loads(_get(server, "/api/status")[1])
    assert status["state"] == "RUNNING" and status["nozzle_c"] == 255.0 and status["camera"]["running"] is False
    page = _get(server, "/")[1].decode()
    assert "http://" not in page and "https://" not in page          # no external assets


def test_only_known_host_names_and_only_reading(server):
    assert _get(server, "/api/status", host="evil.example")[0].status == 403
    assert _get(server, "/api/status", host="office.tail1234.ts.net")[0].status == 200
    assert _get(server, "/api/status", host="printer-box:8088")[0].status == 200
    for method in ("POST", "PUT", "DELETE"):
        assert _get(server, "/api/status", method=method)[0].status == 405
    assert _get(server, "/nope")[0].status == 404


def test_stream_and_snapshot_share_the_camera(server, hub):
    r, _b, c = _get(server, "/stream.mjpg", read=False)
    assert r.getheader("Content-Type") == "multipart/x-mixed-replace; boundary=frame"
    head = r.read(200)
    assert head.startswith(b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: 54\r\n\r\n\xff\xd8")
    r2, body, _c2 = _get(server, "/snapshot.jpg?download=1")
    assert body == JPEG and r2.getheader("Content-Disposition").startswith('attachment; filename="p3c-')
    assert len(FakeFfmpeg.started) == 1
    r.close()                                                         # the viewer leaves
    c.close()
    assert _until(lambda: not hub.stats()["running"] and hub.stats()["viewers"] == 0, timeout=30)


def test_public_status_names_the_stage_only_outside_printing():
    assert web.public_status({"gcode_state": "RUNNING", "stg_cur": 13}, 0.5)["stage"] == "Homing toolhead"
    assert web.public_status({"gcode_state": "RUNNING", "stg_cur": 0}, 0.5)["stage"] is None
    assert web.public_status({}, None)["connected"] is False
