"""Our own verdicts on P3C alert codes, from what happened on our printer. Bambu's meaning is in `hms.py`.

Key: the alert exactly as `bambu.alerts` writes it ("HMS 0500_0100_0003_0007", "print error 0300_8042").
Verdict: HARMLESS (carry on, mention it) or STOP (tell the person; clearing, resuming and reprinting are theirs).
To add one: a line here with the date it was seen and what happened, and the story in log/journal.md.
A verdict informs; it never changes what `workshop-print watch` counts as a stop.
"""
from typing import NamedTuple

HARMLESS = "harmless"
STOP = "stop and tell the person"


class Note(NamedTuple):
    verdict: str
    note: str
    date: str


NOTES = {
    "HMS 0500_0100_0003_0007": Note(
        HARMLESS, "No USB drive or card in the printer, so no time-lapse. Stands from homing through the whole job "
                  "at every start; the job runs and the screen shows nothing.", "2026-12-19"),
    "print error 0300_8042": Note(
        STOP, "Front door open: the door check paused the XA Nala plate at nozzle offset calibration, with HMS "
              "0300_9600_0001_0001. The person had opened the door to pick a speck of dust off the bed; door "
              "shut and resumed, the job ran on.", "2026-12-19"),
    "HMS 0300_9600_0001_0001": Note(
        STOP, "Came with print error 0300_8042 (the pause at nozzle offset calibration); see that code.", "2026-12-19"),
}
