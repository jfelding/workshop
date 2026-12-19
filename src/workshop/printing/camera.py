"""The P3C's own camera, over the local network: a still, a desktop window, and one shared stream for viewers.

The printer reports its stream address in every status report (`ipcam.rtsp_url`); on our P3C it reads
`rtsps://<printer>:322/streaming/live/1` with no credentials in it (firmware 01.01.00.00, 2026-12-20). The
server is LIVE555 with Digest login, user `bblp` and the access code; it sends H.264 at 1680 x 1080, 30 fps,
inside TLS. RTSPS is RTSP (a video-stream protocol) wrapped in TLS. ffmpeg decodes it, with the video carried
inside the RTSP TCP connection (`rtsp_transport tcp`), which is steadier over Wi-Fi than separate UDP.

The access code never goes on a command line, where `ps` shows it to every user of the machine. ffmpeg reads
the address from a one-line concat script on its standard input instead (`-f concat -i pipe:0`). Everything
ffmpeg prints goes through `redact`, because it names the full address, access code included, in errors.
"""
import re
import subprocess
import sys
import threading
import time
from urllib.parse import quote, urlsplit

from workshop.printing.bambu import PrinterError

#: What our P3C reports. Used only when a report has no `ipcam.rtsp_url` at all.
DEFAULT_PATH = "/streaming/live/1"
DEFAULT_PORT = 322
#: Socket timeout for ffmpeg, in microseconds: a printer that stops answering ends ffmpeg instead of hanging it.
IO_TIMEOUT_US = 10_000_000


def stream_url(report, cfg):
    """The authenticated stream address: the reported scheme, port and path, on the address in printers.toml.

    The reported host is the printer's own LAN address. We use the configured one instead, which is the
    address we already reach the printer by (the same one over a VPN route); the path and port come from
    the printer, so a firmware that moves the stream is followed.
    """
    raw = (report.get("ipcam") or {}).get("rtsp_url")
    if raw == "disable":
        raise PrinterError("the printer's local video is off: switch on LAN-only liveview on its screen "
                           "(equipment/bambulab-p3c/camera.md)")
    parts = urlsplit(raw) if raw else None
    if parts and parts.scheme not in ("rtsps", "rtsp"):
        raise PrinterError(f"the printer reports a stream of an unknown kind ({parts.scheme!r})")
    scheme = parts.scheme if parts else "rtsps"
    port = (parts.port if parts else None) or DEFAULT_PORT
    path = (parts.path if parts and parts.path else DEFAULT_PATH)
    return f"{scheme}://bblp:{quote(cfg['access_code'], safe='')}@{cfg['host']}:{port}{path}"


def redact(text, cfg):
    """`text` with the access code, address and serial number replaced, and any user:password@ masked."""
    text = str(text)
    for key in ("access_code", "host", "serial"):
        value = str(cfg.get(key) or "")
        if value:
            text = text.replace(quote(value, safe=""), f"<{key}>").replace(value, f"<{key}>")
    return re.sub(r"(rtsps?://)[^/@\s]*@", r"\1<login>@", text)


def concat_script(url):
    """A one-file ffconcat script naming `url`: how ffmpeg gets the address without it on the command line."""
    quoted = url.replace("'", "'\\''")
    return (f"ffconcat version 1.0\nfile '{quoted}'\noption rtsp_transport tcp\n"
            f"option timeout {IO_TIMEOUT_US}\n").encode()


def input_args():
    """ffmpeg/ffplay arguments that read the stream named in the concat script on standard input."""
    return ["-f", "concat", "-safe", "0", "-protocol_whitelist", "pipe,rtsp,rtsps,tcp,tls,udp,rtp,crypto",
            "-i", "pipe:0"]


def snapshot_cmd(output):
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", *input_args(), "-an",
            "-frames:v", "1", "-q:v", "2", "-update", "1", "-y", str(output)]


def player_cmd(title="P3C camera"):
    """ffplay with as little buffering as it allows; late frames are dropped rather than queued."""
    return ["ffplay", "-hide_banner", "-loglevel", "error", "-fflags", "nobuffer", "-flags", "low_delay",
            "-framedrop", "-window_title", title, *input_args()]


def stream_cmd(fps=10, width=1280, quality=6):
    """ffmpeg decoding to a run of JPEGs on standard output: `fps` a second, `width` pixels wide."""
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-fflags", "nobuffer", *input_args(),
            "-an", "-vf", f"fps={fps},scale={width}:-2", "-q:v", str(quality), "-f", "mjpeg", "pipe:1"]


def _ffmpeg_missing(name):
    return PrinterError(f"{name} not found: install ffmpeg (it ships ffplay), e.g. 'nix profile install "
                        f"nixpkgs#ffmpeg', 'brew install ffmpeg' or 'apt install ffmpeg'")


def snapshot(cfg, report, output, run=subprocess.run, timeout=30):
    """Save one full-resolution frame to `output`. Returns the seconds it took."""
    start = time.monotonic()
    try:
        res = run(snapshot_cmd(output), input=concat_script(stream_url(report, cfg)), capture_output=True,
                  timeout=timeout, check=False)
    except FileNotFoundError:
        raise _ffmpeg_missing("ffmpeg") from None
    except subprocess.TimeoutExpired:
        raise PrinterError(f"no picture from the camera in {timeout} s") from None
    if res.returncode != 0:
        err = (res.stderr or b"").decode(errors="replace").strip().splitlines()
        raise PrinterError(redact(f"ffmpeg failed: {err[-1] if err else res.returncode}", cfg))
    return time.monotonic() - start


def play(cfg, report, popen=subprocess.Popen, err=None):
    """Open a desktop window with the live picture; returns ffplay's exit code when the window closes."""
    err = err or sys.stderr
    try:
        proc = popen(player_cmd(), stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError:
        raise _ffmpeg_missing("ffplay") from None
    proc.stdin.write(concat_script(stream_url(report, cfg)))
    proc.stdin.close()
    try:
        for line in proc.stderr:
            err.write(redact(line.decode(errors="replace"), cfg))
        return proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        return proc.wait()


def split_jpegs(buffer):
    """Whole JPEGs in `buffer` (start marker FFD8 to end marker FFD9) and the unfinished rest.

    ffmpeg's MJPEG encoder writes no embedded thumbnails, so the first end marker after a start ends the frame.
    """
    frames = []
    while True:
        start = buffer.find(b"\xff\xd8")
        if start < 0:
            return frames, b""
        end = buffer.find(b"\xff\xd9", start + 2)
        if end < 0:
            return frames, buffer[start:]
        frames.append(buffer[start:end + 2])
        buffer = buffer[end + 2:]


class CameraHub:
    """One ffmpeg for any number of viewers, started by the first and stopped `idle_s` after the last leaves.

    `url_source()` returns the authenticated address; it is called on every (re)start, so a changed access
    code or address is picked up. While anyone watches, an ffmpeg that exits or sends nothing for `stall_s`
    is restarted, waiting 1, 2, 4 ... up to 15 s between tries.
    """

    def __init__(self, url_source, cfg, fps=10, width=1280, quality=6, idle_s=5.0, stall_s=10.0,
                 popen=subprocess.Popen, clock=time.monotonic, log=None):
        self._source, self._cfg, self._popen, self._clock = url_source, cfg, popen, clock
        self._cmd = stream_cmd(fps, width, quality)
        self.idle_s, self.stall_s = idle_s, stall_s
        self._log = log or (lambda msg: None)
        self._cond = threading.Condition()
        self._viewers, self._idle_since = 0, None
        self._frame, self._seq, self._frame_at = None, 0, None
        self._proc, self._thread = None, None
        self.started_at = self.first_frame_s = None
        self.restarts, self.last_error = 0, None
        self._times = []                                   # arrival times of recent frames, for the fps figure

    # -- viewers -------------------------------------------------------------------------------------------
    def acquire(self):
        with self._cond:
            self._viewers += 1
            self._idle_since = None
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(target=self._supervise, name="camera", daemon=True)
                self._thread.start()

    def release(self):
        with self._cond:
            self._viewers = max(0, self._viewers - 1)
            if self._viewers == 0:
                self._idle_since = self._clock()
            self._cond.notify_all()

    def wait_frame(self, after_seq=0, timeout=15.0):
        """The newest frame with a sequence number above `after_seq`, as (seq, jpeg); (after_seq, None) on timeout."""
        deadline = self._clock() + timeout
        with self._cond:
            while self._seq <= after_seq or self._frame is None:
                left = deadline - self._clock()
                if left <= 0:
                    return after_seq, None
                self._cond.wait(min(left, 1.0))
            return self._seq, self._frame

    def stats(self):
        with self._cond:
            now = self._clock()
            recent = [t for t in self._times if now - t <= 5.0]
            return {
                "running": self._proc is not None and self._proc.poll() is None,
                "viewers": self._viewers,
                "fps": round((len(recent) - 1) / (recent[-1] - recent[0]), 1) if len(recent) > 1 and recent[-1] > recent[0] else 0.0,
                "frame_age_s": round(now - self._frame_at, 1) if self._frame_at else None,
                "first_frame_s": round(self.first_frame_s, 2) if self.first_frame_s else None,
                "restarts": self.restarts,
                "error": self.last_error,
            }

    # -- the ffmpeg process ---------------------------------------------------------------------------------
    def _wanted(self):
        with self._cond:
            if self._viewers > 0:
                return True
            return self._idle_since is not None and self._clock() - self._idle_since < self.idle_s

    def _supervise(self):
        backoff = 1.0
        while self._wanted():
            got_frame = self._run_once()
            if not self._wanted():
                break
            self.restarts += 1
            backoff = 1.0 if got_frame else min(backoff * 2, 15.0)
            self._log(f"camera: stream ended ({self.last_error or 'no reason given'}); retrying in {backoff:g} s")
            end = self._clock() + backoff
            while self._clock() < end and self._wanted():
                time.sleep(0.2)
        with self._cond:
            self._frame, self._frame_at, self._times = None, None, []
            self._cond.notify_all()
        self._log("camera: stopped (no viewers)")

    def _run_once(self):
        """Run ffmpeg until it exits, stalls or nobody wants it. True if it delivered at least one frame."""
        try:
            script = concat_script(self._source())
        except Exception as exc:                            # printer unreachable, video off
            self.last_error = redact(exc, self._cfg)
            return False
        try:
            proc = self._popen(self._cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except FileNotFoundError:
            self.last_error = str(_ffmpeg_missing("ffmpeg"))
            return False
        proc.stdin.write(script)
        proc.stdin.close()
        with self._cond:
            self._proc, self.started_at, self.first_frame_s = proc, self._clock(), None
        errors = []
        threading.Thread(target=self._drain, args=(proc, errors), daemon=True).start()
        reader = threading.Thread(target=self._read, args=(proc,), daemon=True)
        reader.start()
        self._log("camera: ffmpeg started")
        got = False
        while proc.poll() is None and self._wanted():
            time.sleep(0.2)
            with self._cond:
                got = got or self.first_frame_s is not None
                last = self._frame_at or self.started_at
            if self._clock() - last > self.stall_s:
                errors.append(f"no frame for {self.stall_s:g} s")
                break
        self._stop(proc)
        reader.join(timeout=5)
        with self._cond:
            got = got or self.first_frame_s is not None
            self._proc = None
        if errors:
            self.last_error = redact(errors[-1], self._cfg)
        elif self._wanted():
            self.last_error = f"ffmpeg exited ({proc.returncode})"
        return got

    def _read(self, proc):
        rest = b""
        while True:
            chunk = proc.stdout.read1(256 * 1024) if hasattr(proc.stdout, "read1") else proc.stdout.read(65536)
            if not chunk:
                return
            frames, rest = split_jpegs(rest + chunk)
            if frames:
                now = self._clock()
                with self._cond:
                    if self.first_frame_s is None:
                        self.first_frame_s = now - self.started_at
                        self._log(f"camera: first frame after {self.first_frame_s:.2f} s")
                    self._frame, self._frame_at = frames[-1], now
                    self._seq += 1
                    self._times = [t for t in self._times if now - t <= 5.0] + [now] * len(frames)
                    self.last_error = None
                    self._cond.notify_all()

    def _drain(self, proc, errors):
        for line in proc.stderr:
            text = redact(line.decode(errors="replace").strip(), self._cfg)
            if text:
                errors.append(text)
                del errors[:-5]
                self._log(f"ffmpeg: {text}")

    @staticmethod
    def _stop(proc):
        """End ffmpeg. The reader thread keeps draining its output meanwhile: an ffmpeg blocked writing to a
        full pipe nobody reads ignores SIGTERM (seen 2026-12-20), hence the kill after 3 s."""
        if proc.poll() is not None:
            return
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)
