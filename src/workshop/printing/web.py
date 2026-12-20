"""`workshop-print web`: a read-only page for following a print from a phone: camera, progress, temperatures.

Standard library only (http.server) plus paho-mqtt and the ffmpeg program, which the printer extra and
`camera.py` already need. It listens on 127.0.0.1 by default; reach it from a phone through Tailscale Serve
(equipment/bambulab-p3c/camera.md), which adds HTTPS and lets in only the tailnet's own devices.

What leaves this server: the page, the camera as MJPEG (a run of JPEG pictures in one HTTP response, which
every browser shows in a plain <img>), one JPEG on request, and a short status JSON. Never the access code,
the printer's address or its serial number. There is no route that sends anything to the printer.

The printer is read by listening only, as `workshop-print status` does. The MQTT connection opens with the
first page load and closes `STATUS_IDLE_S` after the last status request; the camera's ffmpeg runs only while
someone watches (`camera.CameraHub`).
"""
import datetime
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from urllib.parse import parse_qs, urlsplit

from workshop.printing import bambu, camera, hms

STATUS_IDLE_S = 120.0
#: Hosts a request may name. Anything else is refused, so a web page elsewhere cannot reach this server
#: through a DNS name pointed at 127.0.0.1 (DNS rebinding).
LOCAL_HOSTS = {"localhost", "127.0.0.1", "[::1]", "::1"}
STATIC = {"/": ("index.html", "text/html; charset=utf-8"), "/app.js": ("app.js", "text/javascript; charset=utf-8"),
          "/app.css": ("app.css", "text/css; charset=utf-8"), "/icon.svg": ("icon.svg", "image/svg+xml")}
CSP = ("default-src 'none'; img-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; "
       "manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
BOUNDARY = "frame"


class StatusFeed:
    """The printer's report, kept current by one listening MQTT connection that is open only while it is used."""

    def __init__(self, cfg, client_factory=bambu.mqtt_client, idle_s=STATUS_IDLE_S, clock=time.monotonic, log=None):
        self._cfg, self._factory, self.idle_s, self._clock = cfg, client_factory, idle_s, clock
        self.serial = cfg.get("serial")
        self._log = log or (lambda msg: None)
        self._lock = threading.Condition()
        self._client, self._report, self._at, self._used = None, {}, None, None
        self.connected, self.error = False, None

    def report(self, wait_s=0.0):
        """A copy of the merged report and its age in seconds (None before the first). Opens the connection."""
        with self._lock:
            self._used = self._clock()
            if self._client is None:
                self._open()
            end = self._clock() + wait_s
            while "gcode_state" not in self._report and self._clock() < end:
                self._lock.wait(0.2)
            age = self._clock() - self._at if self._at else None
            return dict(self._report), age

    def close_if_idle(self):
        with self._lock:
            if self._client is not None and self._clock() - (self._used or 0) > self.idle_s:
                client, self._client, self.connected = self._client, None, False
                self._report, self._at = {}, None
            else:
                return
        client.loop_stop()
        client.disconnect()
        self._log("status: MQTT closed (nobody looking)")

    def _open(self):
        client = self._factory(self._cfg)
        serial = self._cfg["serial"]

        def on_connect(c, _u, _f, reason, _p):
            with self._lock:
                self.connected, self.error = not reason.is_failure, (str(reason) if reason.is_failure else None)
            if not reason.is_failure:
                c.subscribe(f"device/{serial}/report")       # listen only: nothing is ever published

        def on_disconnect(*_a):
            with self._lock:
                self.connected = False

        def on_message(_c, _u, msg):
            try:
                body = json.loads(msg.payload).get("print", {})
            except ValueError:
                return
            with self._lock:
                self._report.update(body)                   # later messages are partial; keep merging
                self._at = self._clock()
                self._lock.notify_all()

        client.on_connect, client.on_disconnect, client.on_message = on_connect, on_disconnect, on_message
        client.reconnect_delay_set(1, 30)
        client.connect_async(self._cfg["host"], 8883, keepalive=30)
        client.loop_start()
        self._client = client
        self._log("status: MQTT opened")


def public_status(report, age_s, cam=None, connected=True, serial=None):
    """The fields the page shows. Built field by field so nothing secret can slip in with a new report key.

    `serial` only picks Bambu Studio's table for this printer model (`hms.lookup`); it is never sent.
    """
    st = bambu.status(report) if report else {}
    stage = st.get("stage")
    return {
        "connected": bool(connected and report),
        "report_age_s": round(age_s, 1) if age_s is not None else None,
        "server_time": int(time.time()),
        "state": st.get("state"),
        "job": st.get("job"),
        "percent": st.get("percent"),
        "remaining_min": st.get("remaining_min"),
        "layer": list(st.get("layer") or (None, None)),
        "nozzle_c": st.get("nozzle_c"), "nozzle_target_c": report.get("nozzle_target_temper"),
        "bed_c": st.get("bed_c"), "bed_target_c": report.get("bed_target_temper"),
        "chamber_c": st.get("chamber_c"),
        "stage": None if stage in (None, -1, 0, 255) else bambu.STAGES.get(stage, f"stage {stage}"),
        "alerts": st.get("alerts") or [],
        "alert_details": [_alert_detail(a, serial) for a in st.get("alerts") or []],
        "print_error": bool(int(report.get("print_error") or 0)),
        "camera": cam,
    }


def _alert_detail(alert, serial):
    """One alert for the page: the code, Studio's meaning (local file, so cleaned and escaped as untrusted), our verdict."""
    e = hms.explain(alert, serial)
    return {"alert": e["alert"], "meaning": e["meaning"], "verdict": e["verdict"], "note": e["note"]}


class Handler(BaseHTTPRequestHandler):
    server_version = "workshop-print"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    # -- plumbing ----------------------------------------------------------------------------------------
    def log_message(self, fmt, *args):
        self.server.log(f"{self.address_string()} {fmt % args}")

    def _host_ok(self):
        host = (self.headers.get("Host") or "").strip().lower()
        name = host.rsplit(":", 1)[0] if not host.endswith("]") else host
        return name in LOCAL_HOSTS or name.endswith(".ts.net") or name in self.server.allow_hosts

    def _headers(self, code, ctype, length=None, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        if length is not None:
            self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", CSP)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def _send(self, code, body, ctype="text/plain; charset=utf-8", extra=None):
        body = body if isinstance(body, bytes) else body.encode()
        self._headers(code, ctype, len(body), extra)
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_HEAD(self):
        self.do_GET()

    def do_POST(self):
        self._send(405, "read-only\n", extra={"Allow": "GET, HEAD"})

    do_PUT = do_DELETE = do_PATCH = do_POST

    # -- routes ------------------------------------------------------------------------------------------
    def do_GET(self):
        if not self._host_ok():
            return self._send(403, "unknown host name: add it with --allow-host\n")
        url = urlsplit(self.path)
        if url.path in STATIC:
            name, ctype = STATIC[url.path]
            return self._send(200, resources.files("workshop.printing").joinpath("web_static", name).read_bytes(), ctype)
        if url.path == "/api/status":
            report, age = self.server.feed.report()
            data = public_status(report, age, self.server.hub.stats(), self.server.feed.connected,
                                 self.server.feed.serial)
            return self._send(200, json.dumps(data), "application/json")
        if url.path == "/stream.mjpg":
            return self._stream()
        if url.path == "/snapshot.jpg":
            return self._snapshot("download" in parse_qs(url.query))
        if url.path == "/healthz":
            return self._send(200, "ok\n")
        return self._send(404, "not found\n")

    def _snapshot(self, download):
        hub = self.server.hub
        hub.acquire()
        try:
            _seq, frame = hub.wait_frame(0, timeout=self.server.first_frame_timeout)
        finally:
            hub.release()
        if frame is None:
            return self._send(503, f"no picture from the camera: {hub.stats()['error'] or 'timed out'}\n")
        extra = {}
        if download:
            extra["Content-Disposition"] = f'attachment; filename="p3c-{datetime.datetime.now():%Y%m%d-%H%M%S}.jpg"'
        self._send(200, frame, "image/jpeg", extra)

    def _stream(self):
        hub = self.server.hub
        self.close_connection = True
        self._headers(200, f"multipart/x-mixed-replace; boundary={BOUNDARY}", extra={"Connection": "close"})
        if self.command == "HEAD":
            return
        self.connection.settimeout(20)                    # a phone that went away without closing is dropped
        hub.acquire()
        try:
            seq, waited = 0, 0.0
            while waited < self.server.first_frame_timeout * 2:
                seq, frame = hub.wait_frame(seq, timeout=5.0)
                if frame is None:
                    waited += 5.0                         # the browser's watchdog reconnects after this ends
                    continue
                waited = 0.0
                self.wfile.write(f"--{BOUNDARY}\r\nContent-Type: image/jpeg\r\nContent-Length: {len(frame)}"
                                 f"\r\n\r\n".encode() + frame + b"\r\n")
                self.wfile.flush()
        except (OSError, ValueError):                     # BrokenPipe, reset, timeout: the viewer left
            pass
        finally:
            hub.release()


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, feed, hub, allow_hosts=(), first_frame_timeout=15.0, log=None):
        super().__init__(address, Handler)
        self.feed, self.hub, self.first_frame_timeout = feed, hub, first_frame_timeout
        self.allow_hosts = {h.lower() for h in allow_hosts}
        self.log = log or _log


def _log(msg):
    print(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {msg}", file=sys.stderr, flush=True)


def build(cfg, host="127.0.0.1", port=8088, fps=5, width=1280, allow_hosts=(), log=_log):
    """The server, its status feed and its camera hub, wired together; not yet serving."""
    def safe_log(msg):
        log(camera.redact(msg, cfg))

    feed = StatusFeed(cfg, log=safe_log)

    def url_source():
        report, _age = feed.report(wait_s=10.0)
        if "gcode_state" not in report:
            raise bambu.PrinterError("no status report from the printer, so no stream address")
        return camera.stream_url(report, cfg)

    hub = camera.CameraHub(url_source, cfg, fps=fps, width=width, log=safe_log)
    return Server((host, port), feed, hub, allow_hosts, log=safe_log)


def serve(cfg, host="127.0.0.1", port=8088, fps=5, width=1280, allow_hosts=()):
    server = build(cfg, host, port, fps, width, allow_hosts)

    def reaper():
        while True:
            time.sleep(10)
            server.feed.close_if_idle()

    threading.Thread(target=reaper, daemon=True).start()
    shown = f"[{host}]" if ":" in host else host
    server.log(f"serving on http://{shown}:{port}/ (read-only; camera {width} px wide at {fps} fps)")
    if host not in ("127.0.0.1", "localhost", "::1"):
        server.log("WARNING: listening beyond this machine. Prefer 127.0.0.1 behind Tailscale Serve")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0
