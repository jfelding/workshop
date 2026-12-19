# AGENTS.md

Read the workshop repo's `AGENTS.md` first. Its machine rules (print only when asked) apply here. Then read `README.md`, `log/status.md` and `log/todo.md`.

## This project

Hang a woven seagrass basket from cords, with a plastic bag liner, using one small PETG part that is hidden from
outside. Done when three printed anchors hold the planted basket level for a week, with the bag still in place.

The owner said no more measurements for this project (2026-12-19): keep the design independent of unmeasured
sizes rather than adding `None` values.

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
