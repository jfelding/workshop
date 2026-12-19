"""The printer's file tunnel on TCP 6000: how Bambu Studio puts a job into a card-less printer's own storage.

Printers without a card slot (H2 series, P2S, and our P3C) refuse an FTPS upload (`553`); Bambu Studio writes
the job to internal storage (eMMC) through this TLS tunnel instead. Written from the community's description of
the protocol (equipment/bambulab-p3c/automation.md, "Sending from code"), which was worked out on a P2S, H2C and
X2D. No code was copied. Not yet run against a P3C.

Every frame: a 16-byte little-endian header (payload length, magic, sequence, 0), then the payload.
"""
import hashlib
import json
import socket
import ssl
import struct

PORT = 6000
LOGIN = 0x0101013F            # client → printer, login subchannel
LOGIN_ACK = 0x0001013F        # printer → client
CTRL = 0x0102013F             # client → printer, command subchannel
CTRL_REPLY = 0x0002013F       # printer → client
HEADER = struct.Struct("<IIII")
CMD_UPLOAD, CMD_ABILITY = 5, 7
CHUNK = 255 * 1024            # what P2S, H2C and X2D answer; the printer's own answer wins


class TunnelError(RuntimeError):
    pass


def frame(magic, seq, payload=b""):
    return HEADER.pack(len(payload), magic, seq, 0) + payload


def login_payload(access_code):
    user, code = b"bblp", access_code.encode()
    if len(code) > 8:
        raise TunnelError("the access code is longer than 8 characters")
    return user.ljust(8, b"\0") + code.ljust(8, b"\0")


def command(cmdtype, seq, req):
    return json.dumps({"mtype": 12289, "cmdtype": cmdtype, "sequence": seq, "req": req},
                      separators=(",", ":")).encode()


def chunks(data, size):
    """(json request, bytes) for each fragment; the last request carries the whole file's MD5."""
    md5 = hashlib.md5(data).hexdigest()
    count = max(1, -(-len(data) // size))
    for i in range(count):
        piece = data[i * size:(i + 1) * size]
        req = {"frag_id": i, "offset": i * size, "size": len(piece)}
        if i == count - 1:
            req["file_md5"] = md5
        yield req, piece


class Tunnel:
    """One session on port 6000. Use as a context manager; `sock` may be injected for tests."""

    def __init__(self, host, access_code, timeout=30.0, sock=None):
        self.host, self.code, self.timeout = host, access_code, timeout
        self.sock, self.seq = sock, 0

    def __enter__(self):
        if self.sock is None:
            # Like the MQTT connection: the certificate is Bambu's, issued for the serial, not the address.
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            try:
                raw = socket.create_connection((self.host, PORT), self.timeout)
            except OSError as exc:
                raise TunnelError(f"cannot reach {self.host}:{PORT} ({exc})") from None
            self.sock = ctx.wrap_socket(raw)
        self._login()
        return self

    def __exit__(self, *exc):
        try:
            self.sock.close()
        except OSError:
            pass

    # framing --------------------------------------------------------------------------------------------

    def _send(self, magic, payload):
        self.sock.sendall(frame(magic, self.seq, payload))
        self.seq += 1

    def _recv_exact(self, n):
        buf = b""
        while len(buf) < n:
            part = self.sock.recv(n - len(buf))
            if not part:
                raise TunnelError("the printer closed the tunnel")
            buf += part
        return buf

    def _recv(self):
        length, magic, _seq, _ = HEADER.unpack(self._recv_exact(HEADER.size))
        return magic, self._recv_exact(length) if length else b""

    def _reply(self, cmdtype, seq):
        """The reply to one command; stale replies to other commands are skipped."""
        for _ in range(64):
            magic, body = self._recv()
            if magic != CTRL_REPLY or not body:
                continue
            msg = json.loads(body.split(b"\n\n", 1)[0])
            if msg.get("cmdtype", cmdtype) == cmdtype and msg.get("sequence") == seq:
                return msg
        raise TunnelError(f"no reply to command {cmdtype}")

    # session --------------------------------------------------------------------------------------------

    def _login(self):
        self._send(LOGIN, login_payload(self.code))
        magic, _ = self._recv()
        if magic != LOGIN_ACK:
            raise TunnelError(f"login refused (frame {magic:#x}): wrong access code?")
        setup = {"sequence": 0, "mtype": 12291,
                 "req": {"t_av": 1, "mtype": 12289, "peer_t": 3, "pid": "workshop-print", "ver": "02.09.02.65"}}
        self._send(CTRL, json.dumps(setup, separators=(",", ":")).encode())
        msg = json.loads(self._recv()[1] or b"{}")
        if msg.get("result") != 0:
            raise TunnelError(f"tunnel setup refused: {msg}")

    def call(self, cmdtype, req, seq):
        self._send(CTRL, command(cmdtype, seq, req))
        return self._reply(cmdtype, seq)

    def abilities(self):
        """What the printer can store to, e.g. {'upload_storage': ['emmc'], ...}."""
        msg = self.call(CMD_ABILITY, {"peer": "studio", "api_version": 2}, seq=1)
        return msg.get("reply", {})

    def upload(self, name, data, storage="emmc", seq=2):
        """Write `data` as `name` in the printer's storage. Returns the printer's final reply."""
        init = self.call(CMD_UPLOAD, {"type": "model", "storage": storage, "path": name, "total": len(data)}, seq)
        if init.get("result") not in (1, 19):          # 1: go on; 19: the name exists, overwrite
            raise TunnelError(f"upload refused: {init}")
        size = int(init.get("reply", {}).get("chunk_size") or CHUNK // 1024) * 1024
        # All fragments back to back: waiting for a reply between them fails with -9203 (P2S, files > 255 KiB).
        for req, piece in chunks(data, size):
            self._send(CTRL, command(CMD_UPLOAD, seq, req) + b"\n\n" + piece)
        done = self._reply(CMD_UPLOAD, seq)
        if done.get("result") != 0:
            raise TunnelError(f"upload failed: {done}")
        return done
