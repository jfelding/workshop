# AGENTS.md

Read the workshop repo's `AGENTS.md` first. Its machine rules (print only when asked) apply here. Then read `README.md`, `log/status.md` and `log/todo.md`.

## This project

A printed copy of a Klöckner-Moeller / Eaton insulated-enclosure cover screw ("8 × 55"), whose drive recess
wore out. Done when a printed screw holds the lid and survives being tightened.

## Rules

- **Exception to the workshop rule, by the owner's request (2026-12-12):** the dimensions in
  `cad/measurements.py` are estimates from photos, not `None`. Each says which photo and how. When a value
  is measured, replace the estimate and note the date and tool; do not add new photo estimates without asking.
- Fits come from `workshop.fits`. When you measure a new fit, add it to the workshop repo. The thread
  clearance is a choice tested by `thread_gauges.stl`, since `workshop.fits` has no external-thread fit.
- Logging: `log/journal.md` (append, dated), `log/decisions.md` (made choices),
  `log/status.md` (snapshot), `log/todo.md` (next, ordered). See methods/agent-workflow.md.
- **Pictures, always.** Every part has a 3D picture (`exports/<part>.png`, written by `workshop.cad.export`
  or `ws-preview`), committed and shown in the README's parts table, with `exports/preview.png` of the whole
  thing at the top. A file name alone tells a person nothing. `./check.sh` fails without them. Re-export
  and commit the pictures whenever a part changes.
- Photos of the real thing go in `images/`, as JPEG.
