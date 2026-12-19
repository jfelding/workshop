# Printing-site listing

The text, files and settings for this project's page on Printables, MakerWorld and Thingiverse. Change it here
first, then update each site. The pages, once they exist, go in `publish-state.json`. A new version updates each
page in place (same link, likes and remix credit) and replaces the old files.

| Field | Value |
|---|---|
| Title | Oral-B single brush head travel case (print-in-place) |
| Title, MakerWorld (50 characters) | Oral-B single brush head travel case, print-in-place |
| Summary | One-head, print-in-place travel case for an Oral-B brush head, cut down from DrJones's 2/4/6-head case. |
| Licence | CC BY 4.0, remix of DrJones's model (also CC BY 4.0) |
| Remix of | Printables 272148, "Oral-B Electric 2/4/6 Toothbrush Head Travel Case and Stand (PIP)" by DrJones: https://www.printables.com/model/272148-oral-b-electric-246-toothbrush-head-travel-case-an |
| Category | Printables: Household > Bathroom; the closest bathroom / travel category elsewhere |
| Tags | oral-b, toothbrush, brush head, travel case, print in place, hinge, petg, remix |
| Price | Free |
| AI used | Yes, AI-assisted: the mesh edits were scripted with an AI agent; printed and checked by hand |

The MakerWorld title is 52 characters; drop ", print-in-place" there if it refuses.

## Files, in this order

Model files, from `exports/` after `./check.sh`:

1. `snug_case_widetol.stl` (the one to print)
2. `snug_case.stl` (tighter hinge gap, for printers that do fine-gap print-in-place hinges well)

Pictures, the first is the cover. The real photos first, then the part pictures:

1. `images/snug-closed.jpg` (shut)
2. `images/snug-open.jpg` (open on the plate, as it prints)
3. `exports/snug_case_widetol.png`

## Print settings fields

| | |
|---|---|
| Printer | Bambu Lab P3C |
| Material | PETG |
| Nozzle | 0.4 mm |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 20 % infill (otherwise Bambu's 0.20 mm Standard) |
| Supports | No |
| Time | About 35 minutes |
| Weight | About 14 g |

## Description

Kept short on purpose; the details are in the README.

I only ever travel with one brush head, and DrJones's lovely print-in-place case starts at two. So I cut it
down to one: one lane narrower past the clip, no stand pegs, and 20 mm shorter. The hinge, latch and clip are
DrJones's, untouched.

It fits the regular Oral-B heads (Vitality, Pro, Smart and the like), not iO or Pulsonic.

### Printing

Print it open, flat as it comes, no supports. I used PETG at 0.2 mm with 4 walls and 20 % infill
on a Bambu Lab P3C, about 35 minutes and 14 g.
Then snap the hinge free gently, one end at a time.

Print the widetol file. Its hinge gap is about 0.22 mm, which frees up on most printers; the normal one is about
0.16 mm, and in the original's comments it fused for some people. Both are here in case your printer does fine
gaps well.

### What I'd change

I sized it from a photo of a head lying in my first, bigger version, not from calipers. It came out fine, but a
measured head could make it a little smaller still.

### Source and licence

Remix of "Oral-B Electric 2/4/6 Toothbrush Head Travel Case and Stand (PIP)" by DrJones
(https://www.printables.com/model/272148-oral-b-electric-246-toothbrush-head-travel-case-an), CC BY 4.0.
This remix is CC BY 4.0 too. Scripts and more detail:
https://github.com/jfelding/workshop/tree/main/projects/oral-b-single-head-case

Not affiliated with Oral-B or Procter & Gamble.
