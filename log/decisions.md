# Decisions

Choices for the workshop as a whole, dated, with what would make us revisit them. Append; supersede with a new
entry. Started 2026-12-18.

## In force

| Date | Decision |
|---|---|
| 2026-12-20 | P3C camera page: MJPEG from the standard library, 127.0.0.1 only, reached through Tailscale Serve; read-only |
| 2026-12-19 | P3C: a print starts when a person asks for it, from Studio or from code; no plate-clear word needed |
| 2026-12-18 | P3C runs LAN-only with Developer mode on (its no-code-send rule superseded 2026-12-19) |
| 2026-12-18 | P3C PETG `outer_shrink` stays unset until outside-diameter readings agree |

## 2026-12-20 P3C camera page: MJPEG, localhost, Tailscale Serve

`workshop-print web` turns the camera's H.264 into JPEGs with one ffmpeg and serves them as MJPEG from Python's
own HTTP server. Any browser plays MJPEG in an `<img>`, so the page needs no player library and the server no new
dependency; the cost is bandwidth (0.3 to 0.6 MB/s at the default 1280 px, 5 fps), against perhaps a tenth of that
for passing the H.264 on through WebRTC or HLS (a browser video protocol), which would need a media server.
It listens on 127.0.0.1 only and is reached through Tailscale Serve, which adds HTTPS and limits it to the tailnet;
no login of its own, so anyone in the tailnet who can reach the machine can watch. It has no control of any kind.
The access code goes to ffmpeg on stdin, not in its arguments. Revisit if the data rate matters on mobile, if
people outside the tailnet need it, or if anyone wants buttons on it.

## 2026-12-19 P3C: no plate-clear word, sending from code allowed

The owner dropped two rules: a person no longer has to say the plate is clear, and a job may be sent and started
from code as well as from Bambu Studio's window. A print still starts only when a person asks for that job.
Sending from code is not built: the printer refuses our FTPS upload (2026-12-19).
Supersedes the no-code-send part of the 2026-12-18 entry.

## 2026-12-18 P3C LAN-only with Developer mode on

The printer was bound to a Bambu account; a second person with the access code could not connect from Studio,
and Bambu does not share one printer between accounts. The owner switched it to LAN-only with Developer mode and
the local video on. The printer would now accept a job from code; the `AGENTS.md` rule that it never does stays,
and `workshop-print send`/`start` stay refusals. Revisit only if that rule changes.

## 2026-12-18 P3C PETG outside diameters stay uncharacterised

`shaft_for()` and `Process.outer_shrink` are kept as API, with `outer_shrink=None` for P3C PETG: a boss printed
0.3 under, a thread crest 0.15 and a Ø11.55 cylinder 0.05. One number would be wrong for two of three parts.
Revisit when a part with a larger pin, calipered, agrees with one of them.
