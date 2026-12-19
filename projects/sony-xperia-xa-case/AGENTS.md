# AGENTS.md

Read the workshop repo's `AGENTS.md` first. Its machine rules (print only when asked) apply here. Then read `README.md`, `log/status.md` and `log/todo.md`.

## This project

A PETG bumper for the original Sony Xperia XA (2016) with backplates that slide in on rails and click home, so
the decoration can change without touching the phone's fit. The measure: a printed plate slides in, clicks,
does not rattle, and the bumper fits the phone as CrocodileGene's did.

- The phone is a surprise gift and cannot be measured: `measurements.py` labels values SPEC / VENDOR / PHOTO
  instead of leaving them `None` (the owner's call, 2026-12-19).
- **Do not print anything without the owner's explicit go.** The test sequence is in the README.
- Not XA1, XA Ultra or XA2 geometry.
- `bumper*` is CC BY-NC-SA (derived from Thingiverse 2440228); keep that licence on anything made from it.

## Rules

- Every physical dimension is in `cad/measurements.py`, read through `workshop.measure.mm()`. An unmeasured
  value is `None` and listed in `inventory/to-measure.md` (methods/cad-in-code.md).
- Fits come from `workshop.fits`, with the target printer named once per part
  (`PROCESS = process("<machine>", "<material>", <nozzle>)`). When you measure a new fit, add it to the workshop repo.
- Logging: `log/journal.md` (append, dated), `log/decisions.md` (made choices),
  `log/status.md` (snapshot), `log/todo.md` (next, ordered). See methods/agent-workflow.md.
- **Pictures, always.** Every part has a 3D picture (`exports/<part>.png`, written by `workshop.cad.export`
  or `ws-preview`), committed and shown in the README's parts table, with `exports/preview.png` of the whole
  thing at the top. A file name alone tells a person nothing. `./check.sh` fails without them. Re-export
  and commit the pictures whenever a part changes.
- Photos of the real thing go in `images/`, as JPEG.
