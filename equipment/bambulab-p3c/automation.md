# P3C automation: what works from code

Tested on this Mac on 2026-12-16 with Bambu Studio 02.09.02.65, printer firmware 01.01.00.00. Reading the
printer works. Nothing has ever been sent to it from this repo.

| Operation | State | Evidence |
|---|---|---|
| Command-line slicing, one material | **works** | three single-body STLs sliced; `result.json` return code 0 |
| Time and material estimate | **works** (slicer's figure) | `result.json`: print time, time with start routine, grams per filament. Not compared with a real print |
| Flatten stock presets for the command line | **works** | `flatten.py`; slicer accepts the result |
| Command-line slicing, two materials | **fails** | see below |
| Status over local MQTT | **works**, listen-only | `workshop-print status` during a running cloud job: state, job, percent, layer, minutes left, temperatures. Printer bound to a Bambu account, not LAN-only; the access code alone was enough |
| Loaded materials and installed tools | **works**, listen-only | `workshop-print materials`: 7 feeder slots (type, name, colour, percent left) and 5 tools (nozzle, hotend, filament, which is on the carriage) |
| Developer mode | **off**, read from the report | Bit `0x20000000` of the report's `fun` field is set: the printer takes only commands signed by Bambu's own software. `workshop-print status` prints it as "local commands: locked" |
| File server (FTPS, port 990) | **login works**, nothing uploaded | User `bblp` and the access code log in with Developer mode off; the top folder lists empty (no storage card: `sdcard: false`). Upload itself is untested |
| Start a job from our code | **not possible as configured** | Starting is an MQTT command, and those are locked. It would need Developer mode, which on Bambu's other printers requires LAN-only mode and so ends cloud and phone-app use. Untested on purpose; a person starts prints anyway |
| Open ports | checked | 8883 (MQTT), 990 (FTPS), 6000, 3000, 3002 answer; 322 (local video) refuses; no web or SSH |
| Camera | off locally | The report says `rtsp_url: disable` and port 322 refuses: the local video stream ("LAN Only Liveview" on Bambu's other printers) is switched off. Turning it on is a setting on the printer's screen; it cannot be done from here because commands are locked. Port 6000 is open but on this family it serves job files, not pictures (per ha-bambulab) |
| Tool and filament assignment from code | untested | in the window, the send dialog maps filaments to slots |

MQTT is the small publish/subscribe protocol the printer uses to report its state; FTPS is file transfer
over an encrypted connection; RTSP is a video stream protocol.

## `workshop-print`

`src/workshop/printing/` (`bambu.py`, `cli.py`), installed as `workshop-print`.

```sh
uv run workshop-print slice part.stl --profile pla-basic-standard-0.4-stock   # new job under scratch/
uv run workshop-print preview [job]      # time, grams, layers, heater targets
uv run workshop-print status [--json]    # asks the printer for one report
uv run workshop-print materials [--json] # filament per feeder slot
uv run workshop-print open [job]         # the sliced job in Bambu Studio's window; sends nothing
uv run workshop-print send --no-start    # refuses: only Bambu Studio can hand the printer a job
uv run workshop-print start              # refuses: same
```

`status` and `materials` connect to port 8883 with TLS, user `bblp` and the access code, subscribe to the
printer's report topic and read the next report. They publish nothing: the P3C broadcasts a complete report
(about 16 kB) roughly once a second, so the `pushall` request older Bambu printers need is not sent.
That makes them safe during a print; they were first run during one. The printer's certificate is issued for its
serial number by Bambu's own authority, so it is not verified; the access code is the secret.

No third-party library is used. `bambulabs_api` and `Bambu-Lab-Cloud-API` show no P3C support or testing
(2026-12-16); `ha-bambulab` supports the P3C from v3.0.0 but is a Home Assistant integration, not a library.
Its code is the best reference for the P3C's report format.

## The report format

A trimmed real report, identities removed, is `tests/data_p3c_report.json` at the repo root, and the parser
is tested against it. Where things are: feeder slots in `ams.ams[].tray[]`; tools in `device.nozzle.info[]`
(`addr_id` is the rack slot, `fila_id` the filament preset, `wear`, `tm` the temperature limit); the tool
on the carriage is the one whose `snow` equals `device.extruder.info[0].snow`; `ams.tray_now` is the slot
being fed. Empty slots report a blank `tray_type`.

Next, with the printer idle and a person present: the same read with a slot physically emptied, then
upload (FTPS) of a file that is not started, then decide about starting.

## Reaching the printer from another network

| Route | Good for | Limits |
|---|---|---|
| A VPN that routes to the printer's address | Agents and scripts: status, materials, and (once switched on) the local video, with the same `workshop-print` and `printers.toml` | Cannot start a job while Developer mode is off (checked 2026-12-16: it is off) |
| Bambu cloud (Studio, the Handy phone app) | A person sending a job and watching the camera from anywhere; works today | No supported interface for programs: third-party cloud libraries are unofficial, need the account login, and do not list the P3C. The cloud video uses Bambu's own streaming, which only their apps open |

Tested 2026-12-16 over a Tailscale subnet route: `status` and `materials` answered from another network.
Studio's automatic discovery does not cross networks (it listens for a local broadcast), so there the
printer is added by IP address and access code; untested.

For an agent to supervise by camera, the local video stream has to be switched on at the printer's screen
(the report shows `rtsp_url: disable`). So the two routes do different jobs and both stay: a person sends,
starts and watches through Bambu's apps, and an agent follows with `workshop-print status`. Leave Developer
mode off: it would trade the cloud and phone app for something the rules do not want an agent doing alone
anyway.

## Multi-colour slicing from the command line

Loading STLs with several filaments assigned (`--load-filaments "a.json;b.json" --load-filament-ids "1,2"`)
still fails: a segmentation fault (exit 139) in `FilamentGroup::calc_one_change_budget`, or "Failed slicing
the model" with `--filament-map-mode "Manual"` (Bambu Studio 02.09.02.65; tracker issue 13360). What works,
found on 2026-12-17 slicing three toys in five filaments onto one plate:

1. **Pass 1.** Slice the plate with every filament loaded but every object on filament 1:
   `--load-settings "machine.json;process.json" --load-filaments "f1.json;...;f5.json" --arrange 0
   --slice 0 --export-3mf job.3mf <plate>`. The job.3mf it writes is a complete P3C project.
2. **Pass 2.** Edit the filaments into that job.3mf with [`colours.py`](colours.py) (objects, parts, colour
   bands by height, per-object supports, project overrides), then slice the result with no other settings:
   `--slice 0 --export-3mf job.3mf pass2_in.3mf`.

Traps on the way:

- **A 3MF made for another printer crashes pass 2**, even unedited (exit 139). Leftover settings from its own
  project (the stickman came from an A1 mini file with `filament_map ['1','1']`) are the likely cause. Export
  such models to STL, or write a plain 3MF from the meshes, and start pass 1 from that.
- Parts that interlock (rings through a figure's hands) must be parts of **one object**, or the slicer stops
  with "G-code conflicts detected". A plain 3MF with one object of several components does that.
- Only one 3MF may be loaded, and it must come before any STL ("3mf must be first").
- Colour bands by height go in `Metadata/layer_config_ranges.xml`, objects numbered from 1 in the order of
  `model_settings.config`. Written into `model_settings.config` they are silently ignored.
- `--arrange 1` separated a support strut from the pipe it held up. Merge such meshes first, or place parts
  by hand and use `--arrange 0`.
- `workshop-print preview` reports **0 tool changes** for P3C jobs: it reads `filament_change_times`, which
  counts changes on one nozzle. Count `T<n>` commands in the G-code, and tower grams from the extrusion
  under `; FEATURE: Prime tower`.
- The thumbnails in the pass-2 3MF keep pass 1's colours (all one colour). Open it in the window to see the
  colours.

## Credentials

`~/.config/workshop/printers.toml`, mode 600, outside the repo (`setup.md`).
