# Journal

What happened in the workshop as a whole, by date; append-only. Projects keep their own `log/journal.md`.
Started 2026-12-18; earlier history is in the projects' journals, `CHANGELOG.md` and git.

## 2026-12-18 P3C knowledge reconciled with a sibling setup

The same P3C, spools and Bambu Studio install are documented in a second, private workshop repo. Compared and
merged both ways (branch `reconcile-p3c`):
- `workshop-print preview` counted 0 tool changes on P3C jobs (`filament_change_times` counts one nozzle). It now
  counts `T<n>` selections in the G-code and prime-tower grams: a real 2-PLA slice gives 166 changes and 10.4 g,
  a 3-PETG one 219 and 12.7 g, matching `toolchanger.md`. Parked-tool pre-heat (`M104 ... W`/`C`) no longer shows
  as a heater target. `watch` survives a missed report and the stale first report after Send.
- `send`/`start` now say they refuse by rule: Developer mode has been on since 2026-12-18 (LAN-only, local video
  on), so no printer lock stands behind the rule any more. Setup, automation and README pages updated.
- `workshop.fits`: P3C PETG `outer_shrink` was 0.3 from one boss, contradicted by the Eaton screw (0.05 and 0.15
  under). Now unset; `shaft_for()` raises. Side-entry M4 nut slots added from the other repo's spacer prints.
- In from the other repo: the 20 % PETG profiles, the plain Bambu Studio workflow, nut slot numbers.
- Re-running pass 2 of the multi-colour route on the 2026-12-17 job worked; a fresh pass 1 gave a job whose pass 2
  crashed, so the route is recorded as not reliably reproduced. Pass 1 needs `--outputdir`.
- Spools straightened out: the carrier and Eaton prints 1-2 were untagged black PETG, print 3 PETG Basic, all
  sliced as Generic PETG.
No print was started and no printer setting was changed.

## 2026-12-19 First real `workshop-print send` (P3C, port 6000): plant-basket-anchor ×3, PETG Basic beige

Sent 13:44:42 with `--map 4`, bed still at 69 °C from the previous job; upload 0.4 MB and start took 6 s.
Layer 1 at 13:51:59: 7 min 17 s of start routine, against the slicer's 7 min 27 s estimate. Stages seen
(stage id → first seen): 13 homing 13:45:04, 74 bed foreign-object detection, 72 hotend detection, 4 heating
13:46:11, 8 extrusion calibration 13:46:23, 14 nozzle wipe 13:47:22, 82 bed temperature settle 13:48:23,
1 bed levelling 13:50:34, 51 13:51:47.
Findings:
- The start command sent bed_leveling false and flow_cali false, yet the printer ran extrusion calibration
  (~1 min) and bed levelling (~1 min). The P3C either ignores these MQTT fields or decides for itself
  (a printer-side "auto" setting). Not yet settled; until it is, do not claim `send` turns them off.
- The 2-minute bed-settle wait (stage 82) ran although the bed was already at 70 °C.
- HMS 0500_0100_0003_0007 appeared at homing and stayed through layer 1 while the job carried on. Meaning not
  confirmed (likely the no-storage-card notice). `workshop-print watch` stops on any HMS code, so it reported
  STOPPED at 13:45:04 although the job was running; status polling followed it to layer 1.
## 2026-12-19 Horse kit card on the P3C; slot 0 confirmed

- The owner confirmed the untagged black spool in feeder slot 0 is **Elegoo PETG Pro** (sliced as Generic PETG).
  It shows `None % left` because it has no tag; check it has enough left by eye.
- Job: `Horse_Kit_Card_Frameless_AMS_Optimized_custom.3mf` (a downloaded model, not in the repo), 2 PETG
  colours (beige PETG Basic, slot 4; black Elegoo PETG Pro, slot 0), 17.8 g, about 44 min.
- After the switch to LAN-only (2026-12-18), Bambu Studio's *Send print job* dialog opened blank. Studio had
  been running since 2026-12-17, still connected to the printer through the old cloud account.
- The owner then asked for the job to be sent from code, overriding the "never send from code" rule for this
  job. It sliced fine from the command line (`--slice 0 --export-3mf` on the Studio-made 3MF: 17.81 g, 43 m 47 s,
  2 tool changes, the same as the window). The upload failed: the printer's file server refuses writes (`553`)
  with no storage card fitted, so nothing was sent. `automation.md` updated with the finding and the filament
  map format read from the report.
- After adding the printer to Studio over LAN, Studio said the job was sent and the printer failed it at once;
  the printer's report still showed the previous job. Cause, as far as the evidence goes: no storage card, so
  there is nowhere for a LAN-only job to land (`setup.md`). Next: fit a card and send again.
- The owner dropped the plate-clear word and the no-send-from-code rule (`log/decisions.md`, 2026-12-19).
- Correction: the storage card was not the cause. After a restart the same job printed from Studio with no card
  (`sdcard: false`); the filament map read `[8452, 8448]` as predicted. `setup.md` now says to restart Studio
  after the switch to LAN-only.

## 2026-12-19 P3C: levelling and flow calibration Off now hold (second real send)

Oral-B snug case, PETG on slot 3, sent 14:21:5x with the three-way fields Off. Stages: 13 homing 14:22:23, 74
14:22:40, 29 14:23:13, 4 14:23:30, 14 14:23:46, 3 14:24:36, 82 14:24:53, 39 14:26:49, 51 14:27:39, layer 1
14:27:56. No stage 8 (flow calibration) and no stage 1 (bed levelling): the fix works. Send to layer 1 about
5 min 55 s, down from 7 min 17 s. Stages 29, 3 and 39 did not appear on the first send; not yet named. HMS
0500_0100_0003_0007 again stood from homing to layer 1, and watch went past it as a notice, as it should.
What is left is homing, the printer's own detection, heating, the wipe and the 2 min bed settle (82): not ours to skip.
Tool notes: watch prints stage numbers only (names would help); slice keeps the preset's placeholder colour, so
send notes a colour mismatch on every job.

## 2026-12-19 — P3C: XA Nala plate (three colours, command-line two-pass job)

Sent `scratch/xa-nala/pass2` with `--map 1,0,4` (clear, black, beige; 48 min print, 6 tool changes). It paused at
the nozzle offset calibration with print error 0300_8042 and HMS 0300_9600_0001_0001: a speck of dust on the bed.
The person removed it and resumed from the printer; layer 1 started at 20:19, 12 min after Send.

## 2026-12-20 P3C: camera from code, snapshot, desktop window and phone page

The report's `ipcam.rtsp_url` names RTSPS on port 322, path `/streaming/live/1`; LIVE555 with Digest login (`bblp`
and the access code), H.264 1680 x 1080 at 30 fps. Bambu Studio's viewer stayed open throughout, so the printer
takes at least two clients. Built `workshop-print snapshot`, `camera` and `web` (`equipment/bambulab-p3c/camera.md`).
Measured on the Mac (Apple M5), during and just after the "pass2" print, nothing sent to the printer: snapshot
1.6 s from the camera; phone page first picture 2.2 to 3.5 s, 5.0 fps at the default (1280 px), ffmpeg 22 % of
one core and 170 MB, server 1 % and 30 MB, 0.3 to 0.6 MB/s per viewer; one ffmpeg for two viewers, stopped 5.4 s
after they left; back 3.4 s after killing ffmpeg. ffmpeg's `-/i` does not take inputs, so the URL with the access
code goes in on stdin as an ffconcat script. Not yet tried: an Android phone over Tailscale Serve, the service
files, a long run.

## 2026-12-20 — P3C camera page in use from a phone

The phone page (`workshop-print web`, PR #20) ran first on the Mac behind Tailscale Serve and opened on an
Android phone away from the office. It then went on an always-on Ubuntu 24.04 machine as a systemd user
service with its own Tailscale Serve HTTPS port, since that machine's plain address was taken. Two things
found there: the unit's bare `ExecStart=uv` failed with 203/EXEC (systemd does not search `PATH` for it; now
started through `/bin/sh`), and `tailscale serve` on Linux needs root unless an operator is set. uv came from
Nix. Not yet tried: days of running, a reboot.

## 2026-12-20 — The 0300_8042 pause was the door, opened for the dust

Correction to 2026-12-19: Bambu Studio's HMS tables give print error 0300_8042 and HMS 0300_9600_0001_0001 as
"front door open". The person saw a speck of dust or filament on the bed and opened the door to remove it;
the open door, not the dust, is what paused the job. Both codes are in `hms_notes.py` as stop-and-tell.
