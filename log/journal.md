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
