# Equipment

One directory per machine, holding its rules, facts, saved settings and the software that drives it.
A new machine starts as a copy of [`_template/`](_template/).

| Machine | Kind | Driven by |
|---|---|---|
| [Bambu Lab P3C](bambulab-p3c/) (primary printer for new work) | FDM printer, enclosed, tool changer | Bambu Studio and its command line through `workshop-print`; a person sends and starts jobs |
| [Elegoo Neptune 3 Pro](neptune-3-pro/) | FDM printer (fused-filament, the usual hobby 3D printer) | OrcaSlicer CLI plus `usb-host/` over USB, or the SD card |

## Who may do what

| Action | Agent alone | Needs a person's word |
|---|---|---|
| Slice, check G-code, write profiles | yes | |
| Read the P3C's status and loaded materials | yes | |
| Send and start a job on the P3C, through Bambu Studio's window | | yes: "print it, plate is clear" for that job (check the camera view) |
| Open the Neptune's serial port | only if no host is running | |
| Start a print on the Neptune | | yes, after the bed is checked |
