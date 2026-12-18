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
