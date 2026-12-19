# P3C automation: what works from code

Tested on this Mac on 2026-12-16 with Bambu Studio 02.09.02.65, printer firmware 01.01.00.00. Reading the
printer works. Nothing has ever been sent to it from this repo.

| Operation | State | Evidence |
|---|---|---|
| Command-line slicing, one material | **works** | three single-body STLs sliced; `result.json` return code 0 |
| Time and material estimate | **works** (slicer's figure) | `result.json`: print time, time with start routine, grams per filament. Not compared with a real print |
| Flatten stock presets for the command line | **works** | `flatten.py`; slicer accepts the result |
| Command-line slicing, several materials | **fails** in one pass; **works** in two passes with coloured filament presets | "Multi-colour slicing" below |
| Status over local MQTT | **works**, listen-only | `workshop-print status` during a running cloud job: state, job, percent, layer, minutes left, temperatures. First read 2026-12-16 while the printer was bound to a Bambu account; the access code alone was enough. Unchanged in LAN-only mode since 2026-12-18 |
| Loaded materials and installed tools | **works**, listen-only | `workshop-print materials`: 7 feeder slots (type, name, colour, percent left) and 5 tools (nozzle, hotend, filament, which is on the carriage) |
| Developer mode | **on since 2026-12-18**, read from the report | Bit `0x20000000` of the report's `fun` field is now clear: the printer takes unsigned local commands. `workshop-print status` prints "local commands: open" (it printed "locked" while the bit was set, 2026-12-16 to 2026-12-18) |
| File server (FTPS, port 990) | **login works, upload refused** | User `bblp` and the access code logged in (2026-12-16, Developer mode still off). 2026-12-19, LAN-only with Developer mode on: an upload to the top folder is refused with `553`, and `data`, `cache`, `model`, `sdcard`, `usb`, `udisk` cannot be entered. The printer has no storage card (`sdcard: false`), yet Studio's LAN-only jobs arrive (`gcode_file` `/data/Metadata/plate_1.gcode`, 2026-12-19), presumably through its network plugin on ports 6000/3000. FTPS is not the way in |
| Start a job from our code | **works** (2026-12-19) | `workshop-print send`: upload through the port-6000 tunnel, then MQTT `project_file` (section below). First real send 2026-12-19: 0.4 MB uploaded and started in 6 s, `ams_mapping` slot codes accepted, layer 1 after 7 min 17 s |
| Open ports | checked 2026-12-18 | 8883 (MQTT), 990 (FTPS), 322 (local video), 6000, 3000, 3002 answer; no web or SSH. 322 refused before the local video was switched on |
| Camera | **on locally since 2026-12-18** | The report's `rtsp_url` is no longer `disable` and port 322 answers. Not yet viewed from Studio or an agent. Port 6000 is open but on this family it serves job files, not pictures (per ha-bambulab) |
| Pause, resume, stop from code | **built 2026-12-19, not yet tried on the P3C** | `workshop-print pause`, `resume`, `stop --yes`: the standard Bambu LAN MQTT `print` commands (below). Only when a person asks |
| Tool and filament assignment from code | read; `send` writes it, works for one filament (2026-12-19) | The report's `mapping` lists each job filament's source as feeder id × 256 + slot (feeder 33 slot 0 = 8448), 65535 for none. Confirmed 2026-12-19: a job mapped beige to slot 4 and black to slot 0 read `[8452, 8448]`. Otherwise untested | in the window, the send dialog maps filaments to slots |

MQTT is the small publish/subscribe protocol the printer uses to report its state; FTPS is file transfer
over an encrypted connection; RTSP is a video stream protocol.

## `workshop-print`

`src/workshop/printing/` (`bambu.py`, `cli.py`), installed as `workshop-print`.

```sh
uv run workshop-print slice part.stl --profile pla-basic-standard-0.4-stock   # new job under scratch/
uv run workshop-print preview [job]      # time, grams, layers, tool changes, heater targets
uv run workshop-print status [--json]    # asks the printer for one report
uv run workshop-print materials [--json] # filament per feeder slot
uv run workshop-print open [job]         # the sliced job in Bambu Studio's window; sends nothing
uv run workshop-print send [job] --map 4,0   # upload over port 6000 and start; printer must be idle
uv run workshop-print send [job] --no-start  # upload only
uv run workshop-print watch              # follows a sent job until it prints, fails or ends
uv run workshop-print pause              # only when a person asks; resume carries on
uv run workshop-print resume
uv run workshop-print stop --yes         # cancels the job for good; without --yes it only says what it would stop
```

`preview` also names the first layer with 100 mm² or more printed over air, with its Z height and about when it
prints ("Overhang in preview" below).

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

Next, with the printer idle and a person present: the same read with a slot physically emptied. Upload and
start from code: `workshop-print send`, below.

## Sending from code: the port-6000 route (built 2026-12-19, not yet tried on the P3C)

Printers without a card slot keep jobs in internal memory (eMMC). Bambu Studio writes there through a TLS
tunnel on port 6000, not FTPS. On the H2D, FTPS answers `553` with no USB stick, exactly as on our P3C. The
route below is reverse-engineered by the community, mostly on a P2S, with reports from H2C and X2D. Nothing here
is checked on a P3C yet.

- **Connection:** TCP 6000, TLS straight away; the certificate is issued for the serial number. Every frame has a
  16-byte header in little-endian: payload length (u32), magic (u32), sequence (u32), 0 (u32). The payload is
  written separately. Magic `0x0101013f` = login, `0x0102013f` = commands from the client.
- **Login:** 16 bytes, `bblp` then the access code, each NUL-padded to 8. Then a setup JSON
  (`mtype` 12291 wrapping `mtype` 12289, `peer_t` 3). Commands are `{"mtype":12289,"cmdtype":N,"sequence":N,"req":{...}}`;
  `cmdtype` 7 asks what storage the printer has (`upload_storage`, e.g. `["emmc"]`).
- **Upload (`cmdtype` 5):** first `{"type":"model","storage":"emmc","path":"<name>","total":<bytes>}`. The reply
  gives the chunk size in KiB (255). Then every chunk back-to-back, with no waiting for replies in between:
  the JSON (`frag_id`, `offset`, `size`), `\n\n`, then the raw bytes. The last chunk carries `file_md5`. One
  final reply with `result` 0 ends it. Waiting between chunks gives `-9203`. The file lands in
  `/userdata/model/history/`, a ring of 8 that silently drops the oldest.
- **Start:** MQTT `device/<serial>/request`, `command` `project_file`, `param` `Metadata/plate_1.gcode`,
  `url` `brtc://emmc/<name>.gcode.3mf`, `md5` `from_sd_card` (Studio's literal), a fresh `sequence_id` string,
  `bed_type` `textured_plate`, `use_ams` true. Map each filament with `ams_mapping` and, in LAN mode,
  `ams_mapping2` `[{"ams_id":33,"slot_id":4}, ...]`. With Developer mode on, a plain `url` is accepted.
  Leave levelling and flow calibration as the owner keeps them (off). The booleans `bed_leveling` and
  `flow_cali` are not enough: the P3C acts on Studio's three-way fields `auto_bed_leveling`,
  `extrude_cali_flag` and `nozzle_offset_cali`, each 0 off, 1 on, 2 auto (Bambu Studio's
  `PrintOption::getValueInt`; the names are those in Bambu's networking plugin). With them absent the printer
  ran its own auto on 2026-12-19: it levelled the bed and calibrated flow, about 1 min each.

Sources: [open-bamboo-networking research notes](https://github.com/ClusterM/open-bamboo-networking) (AGPL-3.0:
write our own code from the description, copy none), [bambuddy issue 2762](https://github.com/maziggy/bambuddy/issues/2762)
(completed prints on P2S and H2C with no storage, Oct 2026).

`workshop-print send` (`src/workshop/printing/tunnel.py`, `send.py`) does this. It refuses unless the printer is idle.
It maps each filament to the one loaded spool of the same type and colour, or takes `--map` (feeder slots in
filament order, `4,0`). It refuses an empty slot or another material, and notes a colour that differs. A one-filament job sliced from a preset without `filament_colour` (the profiles' presets have none) carries Studio's placeholder #00AE42; `send` shows it as "colour not set in preset" and maps it by type alone when one spool of that type is loaded. Levelling and
flow calibration are Off unless `--level` or `--flow-cali` is given; nozzle offset calibration is auto, as in
Studio. After it, run `workshop-print watch`. Worked as written on 2026-12-19 (one filament, slot 4). That the
three-way fields switch levelling and flow calibration off is read from Studio's source, not yet seen on the
printer: the next send will tell (stage 1 is levelling, stage 8 extrusion calibration).

## Pause, resume and stop (built 2026-12-19, not yet tried on the P3C)

`src/workshop/printing/control.py`. Each is one MQTT message on `device/<serial>/request`,
`{"print": {"command": "pause" | "resume" | "stop", "sequence_id": "<n>", "param": ""}}`, the standard Bambu LAN
command as Bambu Studio and ha-bambulab send it; it needs Developer mode on (it is). The command reads the printer
first and refuses what makes no sense: `pause` only a RUNNING job, `resume` only a PAUSE, `stop` a RUNNING,
PREPARE or PAUSE one, and `stop` only with `--yes`, since a stopped job cannot be resumed. Then it reads the
report every 3 s until the new state shows (PAUSE; RUNNING; IDLE, FINISH or FAILED). Exit codes: 0 the printer
reports the new state; 1 refused (wrong state, no `--yes`, no connection), nothing sent; 2 sent, but the state had
not changed after 60 s: look at the Device tab. Agents use these only when a person asks (`printing.md`, step 9).

## Overhang in preview

`preview` (`src/workshop/printing/overhang.py`) reads the plate's G-code. Bambu Studio labels each stretch of
extrusion `; FEATURE: <name>` with its `; LINE_WIDTH:`; `Overhang wall` (a perimeter past the layer below) and
`Bridge` (lines across a gap) are the two with nothing under them. Their path length times line width, summed per
layer (`; CHANGE_LAYER`, `; Z_HEIGHT:`), is the area laid over air. The first layer with **100 mm² or more** is
flagged: about a 10 × 10 mm patch, or 220 mm of 0.45 mm overhang wall. That is a judgement, not a measured limit;
it says when to look at the camera. The time is from the slicer's `M73 R` (minutes left): minutes left at layer 1
minus those at that layer, to the minute, plus the start routine as `send` runs it for "after Send". Checked on
the XA bumper (2026-12-19): layer 49, 926 mm² of overhang wall where its lip steps out, about 12 min in.

## Reaching the printer from another network

Since 2026-12-18 the printer runs in LAN-only mode with Developer mode and the local video on, so there is one
way in for everyone: its own network, or that network reached through a VPN route to the printer's single
address. The cloud and the Handy phone app no longer reach it.

| Route | Good for | Limits |
|---|---|---|
| A VPN route to the printer's address | People in Bambu Studio and agents with `workshop-print`: status, materials, local video; credentials stay on our machines | Studio over the route untested; the printer needs a fixed address in the router, or the route goes stale |
| Bambu cloud (Studio, the Handy phone app) | Nothing since 2026-12-18 (LAN-only) | No supported interface for programs: third-party cloud libraries are unofficial, need the account login, and do not list the P3C. The cloud video uses Bambu's own streaming, which only their apps open |

Tested 2026-12-16 over a Tailscale subnet route (Tailscale is a private network between one's own machines):
`status` and `materials` answered from another network. An approved route also needs an access rule for the
printer's ports (8883, 990, 322, 6000, 3000, 3002); without one, packets are dropped silently and the read
times out. Studio's automatic discovery does not cross networks (it listens for a local broadcast), so there
the printer is added by IP address and access code; untested.

## Multi-colour slicing from the command line

Loading STLs with several filaments assigned (`--load-filaments "a.json;b.json" --load-filament-ids "1,2"`)
fails in one pass: a segmentation fault (exit 139) in `FilamentGroup::calc_one_change_budget` with the default
grouping, or "Failed slicing the model" with `--filament-map-mode "Manual"` or `"Nozzle Manual"`;
`--enable-prime-tower=0` and `--no-check` do not help (Bambu Studio 02.09.02.65; tracker issue 13360). Two
objects on one filament slice fine, and so does loading several filaments while using one. What worked on
2026-12-17, slicing three toys in five filaments onto one plate:

1. **Pass 1.** Write a plain 3MF from the meshes (no settings of its own), placed by hand around the plate's
   centre. Slice it with every filament loaded but every object on filament 1, flattened filament presets
   with distinct colours: `--load-settings "machine.json;process.json" --load-filaments "f1.json;...;f5.json"
   --arrange 0 --orient 0 --slice 0 --export-3mf job.3mf --outputdir pass1 plate.3mf`. The job.3mf it writes
   is a complete P3C project. Without `--outputdir` the outputs land somewhere else. If it slices but exits 243 with
   "Unable to open the file job.3mf.tmp", run it from inside the output folder (`cd pass1`, absolute paths to
   the rest, `--outputdir` included: a relative one there writes the G-code but no job.3mf): that is how `workshop-print slice` runs it, and it fixed the XA Norah plate on 2026-12-19.
2. **Pass 2.** Edit the filaments into that job.3mf with [`colours.py`](colours.py) (objects, parts, colour
   bands by height, per-object supports, project overrides), then slice the result with no other settings:
   `--slice 0 --export-3mf job.3mf --outputdir pass2 pass2_in.3mf`.

**Filament presets need distinct colours.** On 2026-12-18 pass 2 sliced the 2026-12-17 pass-1 job again (exit 0, 166 tool
changes), but a fresh pass 1, built from STLs or from a plain 3MF with the profiles' filament presets, gave a
job whose pass 2 crashed (exit 139) whenever more than one filament was used; its project settings listed one
filament colour although three were loaded. A pass 1 from flattened coloured filaments hung in thumbnail
generation. The cause: the profiles' filament presets carry no `filament_colour`. Copying each `filament.json` with
`"filament_colour": ["#RRGGBB"]` added, a different colour each, fixed it on 2026-12-19 (the XA Nala plate:
three filaments, pass 2 exit 0, 7 tool changes), and so did the colour-carrying presets of the Norah plate.

Traps on the way:

- **A 3MF made for another printer crashes pass 2**, even unedited (exit 139). Leftover settings from its own
  project (one came from an A1 mini file with `filament_map ['1','1']`) are the likely cause. Export such
  models to STL, or write a plain 3MF from the meshes, and start pass 1 from that.
- Objects at the origin give "plate is empty" (-50): place them on the plate.
- Parts that interlock (rings through a figure's hands) must be parts of **one object**, or the slicer stops
  with "G-code conflicts detected". A plain 3MF with one object of several components does that.
- Only one 3MF may be loaded, and it must come before any STL ("3mf must be first").
- Colour bands by height go in `Metadata/layer_config_ranges.xml`, objects numbered from 1 in the order of
  `model_settings.config`. Written into `model_settings.config` they are silently ignored.
- `--arrange 1` separated a support strut from the pipe it held up. Merge such meshes first, or place parts
  by hand and use `--arrange 0`.
- `result.json`'s `filament_change_times` is 0 on P3C jobs (it counts changes on one nozzle). `workshop-print
  preview` counts the `T<n>` tool selections in the G-code instead, and the prime tower's grams from the
  extrusion under `; FEATURE: Prime tower` (`toolchanger.md`, "Prime tower").
- The thumbnails in the pass-2 3MF keep pass 1's colours (all one colour). Open it in the window to see the
  colours.

## Credentials

`~/.config/workshop/printers.toml`, mode 600, outside the repo (`setup.md`).
