# To measure

The phone is a surprise gift, so none of this can be measured before it is handed over. Every value below
is in `cad/measurements.py` today, labelled SPEC, VENDOR or PHOTO, so the design builds anyway. Measure these
once the phone is at hand, or once the first bumper has been tried on it.

| Name in measurements.py | What | How | Blocks |
|---|---|---|---|
| `PHONE_LENGTH`, `PHONE_WIDTH`, `PHONE_THICKNESS` | overall size (SPEC 143.6 × 66.8 × 7.9) | calipers, at the middle of each side | nothing: the vendor cavity is the working fit |
| `CAVITY_CORNER_R` | plan corner radius of the phone | radius gauge, or a photo square on a mm grid | only a tighter corner fit |
| `CAMERA_LENS_X`, `CAMERA_LENS_Y`, `CAMERA_LENS_D` | lens ring centre from the bottom end and from the left edge seen from the screen, ring Ø | calipers to the ring's edges, average | a smaller camera window (now ±2 mm from a photo) |
| `FLASH_X`, `FLASH_D` | flash centre and size | as above | as above |
| — | whether the camera ring stands proud of the back, and by how much | depth gauge, or calipers across the back with and without the ring | whether the plate may rest on the back |
| `CAMERA_KEY_SLOT`, `VOLUME_SLOT`, `POWER_HOLE_X` | button positions (VENDOR) | only if the first bumper fouls a button | — |
| `USB_SLOT`, `SPEAKER_SLOT`, `JACK_HOLE_Y`, `MIC_HOLE_Y` | port positions (VENDOR) | only if a plug or the speaker is blocked | — |
| `printed_slide` (P3C, PETG, in `workshop.fits`) | plate-to-rail sliding fit | print `rail_coupon` + `plate_coupons`, pick the clearance that slides and clicks, then record it | choosing the plate variant |
