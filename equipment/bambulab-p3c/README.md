# Bambu Lab P3C (FDM printer with a tool changer)

Added 2026-12-16.

The workshop's **primary printer for new work**: an enclosed CoreXY machine (the head moves in X and Y, the
bed only in Z) with a tool changer. One carriage picks up one of up to seven PrintTools (Bambu's name for a
complete print head: its own hotend, heater and filament path), so a material change is a tool swap, not a
purge. Sliced with **Bambu Studio 02.09.02.65** on the Mac. OrcaSlicer has no P3C support in any release
(checked 2026-12-16), so the Neptune's Orca workflow does not carry over.

The [Neptune 3 Pro](../neptune-3-pro/) stays a separate, supported machine. Most measured fits belong to it.
**On the P3C only PETG has first numbers** (hole and slot shrink, side-entry nut slots; `materials/fits.md`);
PLA is unmeasured. The rest below comes from Bambu Studio's own files, Bambu's announcement and the
printer's own status report, and each page says what is unverified.

## Rules (agents and people)

- **Start a print only when a person asks for that job and says the plate is clear.** They can check it in
  Bambu Studio's camera view (Device tab) instead of walking to the printer.
- **After that word, an agent may send and start the job through Bambu Studio's window**
  (`workshop-print open`, then *Print plate*). First run 2026-12-16: the agent set up the job and the send
  dialog, the person pressed send. `workshop-print send`
  and `start` refuse. Developer mode is on (2026-12-18), so the printer would take a job from code; the rule
  against sending from code is what holds, not a lock.
- **Assume the printer changed since the last job.** Read `status` and `materials` fresh, and ask a person
  what any untagged spool is. The plate is always Textured PEI, the only one owned
  ([`printing.md`](printing.md), step 4).
- **Reading is free.** `workshop-print status` and `materials` only ask the printer for a report.
- **Leave a running print alone.** Do not pause, stop, change speed or send G-code to it.
- **Never switch off the printer's own checks** to get a job running: plate detection, hotend detection,
  foreign-object detection, door and thermal protection. Flag anything that would need it.
- **Slice with the stock presets** until a print shows a reason to change one. A changed preset is a new
  profile directory, never an edit.
- **XY hole compensation stays 0** in every profile. Allowances live in CAD (`materials/fits.md`).
- The access code is a password. It lives in `~/.config/workshop/printers.toml`, never in git or chat.
- After a print, measure it and record the result in the project's log and in `materials/fits.md`.

## Machine facts

| | | Source |
|---|---|---|
| Build volume | 256 × 256 × 260 mm, no excluded bed area in the preset | Studio machine preset |
| Motion | CoreXY, enclosed. Input shaping (vibration compensation) on, unlike the Neptune | Studio capability file `N11.json`, start G-code |
| Tools | 7 slots. The Combo ships five 0.4 mm hardened-steel PrintTools | `N11.json`, Bambu's announcement |
| Nozzle sizes | 0.2, 0.4, 0.6, 0.8 mm; different sizes can be mixed in one print | Studio presets |
| Hotend kinds | Standard, High Flow, and a 2.85 mm TPU tool | Studio preset |
| Temperatures | Nozzle to 300 °C, bed to 110 °C. Chamber is measured but not heated | `N11.json` |
| Plate | Textured PEI is the default. Cool Plate, Smooth PEI and 3D Effect are not supported | Studio preset |
| Feeder | AMS 3P: 7 sealed spool slots, manual loading to the tools, no dryer as standard | Bambu's announcement |
| Camera | 1080p | `N11.json` |
| Network | Wi-Fi and USB | review, not checked on the unit |
| Slicer ids | model `Bambu Lab P3C`, model id `N11`, presets end in `@BBL P3C` | Studio presets |
| Firmware | 01.01.00.00 (2026-12-16) | status report |

```python
BED = (256, 256, 260)   # Studio's preset; not yet checked with a print at the edges. checks.fits_bed(part, BED)
```

**Our unit** (read from the printer, 2026-12-16): the standard Combo with five 0.4 mm tools, two free rack
positions and one AMS 3P feeder; PLA in two tools, PETG in three. No other nozzle size, no High Flow, no TPU
tool. Details and what is still to check by eye: [`toolchanger.md`](toolchanger.md). For what is loaded
right now, ask the printer: `uv run workshop-print materials`.

## Quick start

```sh
cd projects/<name>
uv run workshop-print slice exports/part.stl --profile pla-basic-standard-0.4-stock
uv run workshop-print preview          # time, grams, layers, heater targets
uv run workshop-print status           # is the printer idle? (needs setup.md done)
uv run workshop-print materials        # what is loaded
uv run workshop-print open             # the job, in Bambu Studio's window; sends nothing
```

`uv run workshop-print open` puts the job in Bambu Studio's window. A person, or an agent operating the window
after the person's word, checks the plate preview and presses *Print plate*.

## Pages

| Page | What |
|---|---|
| [`setup.md`](setup.md) | **How to connect** (local network, VPN), software, credentials, firmware, recovery |
| [`printing.md`](printing.md) | CAD → slice → preview → send → inspect |
| [`toolchanger.md`](toolchanger.md) | Installed tools, nozzles, prime tower, filament routing, calibration |
| [`maintenance.md`](maintenance.md) | Cleaning, intervals, spares, known faults |
| [`automation.md`](automation.md) | What works from code, with the evidence; multi-colour slicing from the command line |
| [`flatten.py`](flatten.py), [`colours.py`](colours.py) | Flatten stock presets for the command line; assign filaments for a multi-colour slice |
| [`profiles/`](profiles/) | Saved preset sets |
| [`reference/`](reference/) | Links and source documents |
| [`tests/`](tests/) | The characterisation prints and their results |

## Fits

`workshop.fits.process('bambulab-p3c', 'pla', 0.4)` exists and every allowance in it raises `Uncharacterised`.
The Neptune's 0.2 mm hole shrink is not inherited. The plan to measure is in [`tests/`](tests/README.md).

## Materials

[`../../materials/pla.md`](../../materials/pla.md), [`../../materials/petg.md`](../../materials/petg.md). Both
describe the Neptune; P3C results get their own dated sections.
