# Printing-site listing

The text, files and settings used for this project's page on Printables, MakerWorld and Thingiverse.
Change it here first, then update each site. The pages that exist will go in `publish-state.json`.
Each site's page is updated in place for a new version (same link, likes and remix credit); the old files
are removed from it, not left beside the new ones.

| Field | Value |
|---|---|
| Title | Eaton / Klöckner-Moeller enclosure cover screw (8 × 55) |
| Title, MakerWorld (50 characters) | Eaton / Klöckner-Moeller cover screw 8×55 |
| Summary | Printable replacement for the grey captive lid screw on Klöckner-Moeller / Eaton insulated enclosures, with a 6 mm hex socket. |
| Licence | Creative Commons Attribution 4.0 (CC BY 4.0). Our own design, no remix |
| Category | Printables: Hobby & Makers > Electronics, or the closest to replacement parts / hardware elsewhere |
| Tags | eaton, moeller, klockner-moeller, enclosure, screw, replacement, spare part, petg |
| Price | Free |
| AI used | Yes, AI-assisted: the code-CAD was written with an AI agent; measured, printed and checked by hand |

## Files, in this order

Model files, from `exports/` after `./check.sh`:

1. `screw.stl`
2. `screw.step`
3. `thread_gauges.stl` (optional, only if the screw binds or rattles)

Pictures, the first is the cover. Only the real photos; the PNG renders stay in the README:

1. `images/fitted-in-box.jpg` (the printed screws in the real box)
2. `images/fitted-close-up.jpg` (a printed screw going in, beside a chewed-out original)
3. `images/print-3-beside-original.jpg` (print 3 beside the original, whole length)
4. `images/print-3-thread.jpg` (thread and tip, close up)
5. `images/print-3-thread-flat-light.jpg` (the same in flat light, ridge count easy to compare)
6. `images/drive-end.jpg` (the original's worn cross recess: why the hex socket)
7. `images/side.jpg`
8. `images/box-threads.jpg` (the box's moulded threads)

Leave `images/print-1-beside-original.jpg` out: it shows the first print, whose thread was wrong.

## Print settings fields

| | |
|---|---|
| Printer | Bambu Lab P3C |
| Material | PETG |
| Nozzle | 0.4 mm |
| Layer height | 0.2 mm |
| Walls / infill | 4 walls, 40 % infill |
| Supports | No (5 mm brim) |
| Time | About 40 minutes per screw |
| Weight | 3.6 g per screw |

## Description

The owner's wording (2026-12-25), used as written.

Replacement plastic captive screw that holds the lid on my Klöckner-Moeller (now Eaton) insulated enclosure/electric. Working perfectly so far.

I swapped the cross for a 6 mm hex socket to avoid it from being damaged over time like the original. For added strength and simplicity, the shank is round instead of fluted (I think that was made because of injection molding concerns only).

It works perfectly: the printed screws are in my box and holding the cover.

### Printing

PETG, head down, no supports, with a brim (it's 56 mm tall on a 12 mm foot). I used 0.2 mm layers, 4 walls and 40 % infill on a Bambu Lab P3C; about 40 minutes and 3.6 g.

If it doesn't fit your box, `thread_gauges.stl` has four short thread sizes in one print (the notches count them, 2 notches is the screw), so you can find the right size before printing another full screw.

### Source and licence

CAD source, dimensions and more detail:
https://github.com/jfelding/workshop/tree/main/projects/eaton-moeller-cover-screw

CC BY 4.0. Not affiliated with Eaton or Klöckner-Moeller.
