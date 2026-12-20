# P3C camera: snapshot, desktop window, phone page

The printer's own camera, read over the local network with no Bambu cloud and nothing from a third party.
Code: `src/workshop/printing/camera.py` (the stream) and `web.py` (the phone page). Tested on our P3C on
2026-12-20, firmware 01.01.00.00, from a Mac (Apple M5, macOS 27) on the printer's network, during a print and
just after it.

```sh
uv run workshop-print snapshot [-o plate.jpg]   # one full-resolution JPEG (1680 x 1080)
uv run workshop-print camera                    # live picture in a desktop window (ffplay); q closes it
uv run workshop-print web [--port 8088]         # read-only phone page on http://127.0.0.1:8088/
```

All three need ffmpeg (it brings ffplay): `nix profile install nixpkgs#ffmpeg`, `brew install ffmpeg` or
`apt install ffmpeg`. Nothing else beyond the `printer` extra (`uv sync --extra printer`). None of them sends
anything to the printer: they listen to its status reports and open its video stream, as Bambu Studio's
Device tab does.

## What is verified and what is not

| What | State | Evidence (2026-12-20, our P3C) |
|---|---|---|
| Stream address from MQTT | **works** | `ipcam.rtsp_url` reads `rtsps://<printer>:322/streaming/live/1`, no login in it. The report also says `resolution: 1080p` |
| The stream itself | **works** | RTSPS (RTSP inside TLS) on port 322, LIVE555 server, Digest login with user `bblp` and the access code. H.264, 1680 x 1080, 30 fps, video only. RTP over the RTSP TCP connection works |
| `snapshot` | **works** | 1.6 s from the camera to the file (three runs); 3.7 to 4.1 s for the whole command, which first reads one status report. 145 to 160 kB per JPEG |
| `camera` (desktop window) | **works** on macOS | ffplay played for 9 s with no error: 38 % of one core, 125 MB. Not tried on Linux or Windows |
| `web`: one shared camera connection | **works** | Two viewers, one ffmpeg; each gets 5.0 fps at the default, 10.0 fps at `--fps 10` |
| `web`: start-up | **works** | First picture 2.2 s after the first viewer connects with status already open, 3.2 to 3.5 s from a cold server. A second viewer gets a picture at once |
| `web`: stops when nobody watches | **works** | ffmpeg ended 5.4 s after the last viewer left; the server idles at 0 % CPU, 30 MB |
| `web`: reconnects | **works** for a dead ffmpeg | ffmpeg killed mid-stream: the viewer got pictures again 3.4 s later on the same connection. A real Wi-Fi drop of the printer has not been tried |
| `web`: secrets stay on the server | **checked** | No response and no log line contains the access code, address or serial number; no process command line contains the access code (`ps -ax`) |
| Two clients at once on the printer | **works** | Bambu Studio's own viewer was open during all the tests above |
| Page on Android Chrome over Tailscale | **works** | Opened from an Android phone away from the office: live picture and status. Fullscreen, landscape lock and "pause when the tab is hidden" not checked one by one |
| Tailscale Serve in front of it | **works** | On a Mac and on an Ubuntu 24.04 box, each on its own HTTPS port; page and snapshot load through the ts.net address from another tailnet machine (snapshot 3.4 s) |
| As a service | **works**; days and reboots **awaiting a test** | systemd user unit enabled and running on Ubuntu 24.04 (linger on), launchd agent on macOS. Neither has yet run for days or been through a reboot |
| Latency from the plate to the screen | not measured | No clock was in the picture to compare against |

Other Bambu models are not assumed to match: the path, port and login here are what our P3C reports.

## Measured cost (Apple M5, ffmpeg 8.0.1)

| Setting | Data per viewer | ffmpeg CPU | ffmpeg memory |
|---|---|---|---|
| default: 1280 px wide, 5 fps | 0.3 to 0.6 MB/s (1 to 2 GB an hour) | 22 % of one core | 170 MB |
| `--fps 10` | 0.6 to 0.7 MB/s | 30 % of one core | 173 MB |
| `--width 960` (at 5 fps) | 0.24 MB/s (0.9 GB an hour) | not measured | not measured |

Most of the CPU is decoding the camera's full 1680 x 1080 at 30 fps, which happens whatever is sent on; a
second viewer adds about 0 %. The data rate depends on the picture: a lit, detailed plate gave 117 kB per frame,
the dim chamber mid-print 57 kB. On mobile data use `--width 960`. A slower machine than the M5 will need more
of a core; measure it there with `top` while a viewer is open.

## How it works

- **The address.** From the latest status report: scheme, port and path as the printer reports them, on the
  address in `printers.toml` (the one we already reach the printer by, also over a VPN route). `disable` there
  means the local video is off on the printer's screen.
- **The access code stays off command lines.** ffmpeg would take it inside the URL, and on a shared machine
  `ps` shows every process's command line to every user. So ffmpeg reads a one-line concat script on its
  standard input (`-f concat -i pipe:0`) that names the address instead. Everything ffmpeg prints passes
  through `redact()`, because ffmpeg echoes the full URL, access code included, in its errors.
- **One camera connection.** `CameraHub` starts one ffmpeg with the first viewer. It decodes the H.264 and
  writes JPEGs at the chosen rate and width to a pipe; the newest one goes to every viewer. A slow viewer skips
  pictures instead of building a backlog. If ffmpeg exits or sends nothing for 10 s while someone watches, it
  is started again after 1, 2, 4 ... up to 15 s. Five seconds after the last viewer leaves it is stopped.
- **MJPEG to the browser.** One HTTP response carries a run of JPEGs (`multipart/x-mixed-replace`), which any
  browser shows in an ordinary `<img>`, with no player and no script library. The page drops the stream when the
  tab is hidden or the phone locks, so a phone in a pocket does not keep the camera running. It reconnects by
  itself after an error or a stall.
- **Status.** One MQTT connection, opened with the first page load and closed 2 min after the last; it only
  subscribes to the report topic. The page asks the server every 2 s and gets a short JSON built field by field
  (state, job, percent, minutes left, layer, temperatures, stage, alert codes with their meaning and our
  verdict), never the raw report.

## The phone page

![The page at phone width (500 px), just after a print finished](camera-page.jpg)

State and job name, the live picture with *Pause*, *Snapshot* (downloads a JPEG) and *Fullscreen*, alert
codes, progress with the finish time, layer, and nozzle, bed and chamber temperatures with their targets. Dark,
no external fonts, scripts or images, no analytics. There is no button that does anything to the printer; the
server answers every write request with 405. HMS codes (Bambu's "health management system" numbers) show with
Bambu's words under them and our verdict when we have one (`printing.md`, step 9, "What a code means"). The
words come from a file on the serving machine, so the page treats them as untrusted text (never as HTML); on a
machine without Bambu Studio's tables it says "meaning unknown".

## Running it on an always-on machine

Use a machine on the printer's network, or one that reaches it over the VPN route (`setup.md`). The server
listens only on 127.0.0.1; Tailscale Serve (below) is the way in from a phone.

1. Check out this repo and set up the credentials exactly as in `setup.md` ("Credentials"), then:
   ```sh
   uv sync --extra printer
   uv run workshop-print status          # the printer answers
   uv run workshop-print snapshot        # ffmpeg is found and the camera answers
   ```
2. Install the service.
   - **Linux (systemd):** copy [`service/workshop-print-web.service`](service/workshop-print-web.service) to
     `~/.config/systemd/user/`, set `WorkingDirectory` to the checkout if it is not `~/code/workshop`, then
     ```sh
     systemctl --user daemon-reload
     systemctl --user enable --now workshop-print-web
     loginctl enable-linger "$USER"        # keep user services running with nobody logged in
     journalctl --user -u workshop-print-web -f
     ```
   - **macOS (launchd):** copy [`service/workshop.print-web.plist`](service/workshop.print-web.plist) to
     `~/Library/LaunchAgents/`, replace each `/Users/YOU` in it with your home folder, then
     `launchctl load -w ~/Library/LaunchAgents/workshop.print-web.plist`. The log is
     `~/Library/Logs/workshop-print-web.log`.
3. Check it on the machine itself: `curl -s http://127.0.0.1:8088/api/status`.

uv can come from its installer (`~/.local/bin`) or Nix (`nix profile add nixpkgs#uv`, `~/.nix-profile/bin`):
both are on the unit's `PATH`. The unit starts uv through `/bin/sh` because systemd looks a bare `ExecStart`
command up in its own fixed path, not in `PATH`: without the shell it fails with status `203/EXEC`.

## From a phone over Tailscale

Tailscale is a private network between one's own devices. **Tailscale Serve** passes a local port on to the
other devices of the same tailnet over HTTPS, with a certificate for the machine's tailnet name. **Never use
Funnel**: that publishes to the whole internet.

1. Once per tailnet, in the Tailscale admin console under DNS: MagicDNS on and HTTPS certificates on.
2. On the always-on machine (this setting survives reboots; `tailscale serve reset` removes it):
   ```sh
   tailscale serve status                                  # what the machine already serves
   tailscale serve --bg http://127.0.0.1:8088              # if its plain https://<machine>... address is free
   tailscale serve --bg --https=3300 http://127.0.0.1:8088 # otherwise, on a port of its own
   ```
   On Linux it needs root (`sudo tailscale serve ...`) unless `tailscale set --operator=$USER` was run once.
   With a port of its own the address below gets `:3300` on the end.

   **Ours** runs on the always-on office machine that is also the tailnet's subnet router, on port 3300:
   `https://<that machine>.<tailnet>.ts.net:3300/`. Anyone on the tailnet finds both names in the Tailscale
   app's machine list. The real address stays out of this repo.
3. On the Android phone: the Tailscale app, signed in to the same tailnet and connected. Open Chrome at

   **`https://<machine>.<tailnet>.ts.net/`**

   `<machine>` is the always-on machine's name in the tailnet, `<tailnet>` the tailnet's DNS name (both shown
   by `tailscale serve status`). Chrome's menu, *Add to home screen*, makes it an icon.

Who can open it: every device the tailnet's access rules let reach that machine. Narrow the rules if that is
too many. The server accepts only the host names `localhost`, `127.0.0.1` and `*.ts.net`, so a web page
elsewhere cannot reach it through a DNS trick; add others with `--allow-host NAME`. Over Tailscale Serve the
picture is HTTPS end to end from the phone to the machine; from the machine to the printer it is the printer's
own TLS.

## When it does not work

| Symptom | Likely cause |
|---|---|
| `local video is off` | The printer's report says `rtsp_url: disable`: switch the LAN-mode live view on at the printer's screen |
| `ffmpeg not found` | Install ffmpeg; a service may have a shorter `PATH` than your shell (see the unit file) |
| The camera note or footer shows an error with `401` in it | Wrong access code in `printers.toml` (it changes if regenerated on the screen) |
| The page loads, the picture stays black | Port 322 not reachable from this machine: over a VPN route, the access rules must allow 322 as well as 8883 |
| `403 unknown host name` | The page was opened by a name the server does not know: `--allow-host NAME` |
| The phone shows nothing at the ts.net address | `tailscale serve status` on the machine; the phone's Tailscale app connected |
