# Journal

## 2026-12-25 Project started

From the workshop repo's templates/project.

No published inside diameter or depth for any AeroPress plunger was found. What was found, for orientation only:

- The makers give the plunger with seal as 5.26 in tall and 3.28 in wide, outside (help.aeropress.com).
- A MakerWorld listing (model 847224) says about 55 g of beans fit in the plunger. Read in a search summary; the page
  itself refused to load, so its AeroPress version and licence are unknown.
- A Go scoop is 30 ml (ro-che.info). Reported weights for a scoop of whole beans run from 14 to 16.5 g.

If the 55 g holds, that is three to four scoops, which points to a stack.

## 2026-12-25 Plunger figures from other owners

| Source | Original, inside diameter | Go, inside diameter | Full-width depth, Original / Go |
|---|---|---|---|
| Reddit r/AeroPress 1134syg, passed on by the owner from ChatGPT; the page refused to load here | 49.8 | 51.6 | 117.2 (then a 10.1 narrower recess) / 96.5 |
| CoffeeSnobs forum, "Aeropress GO" thread, read in a search summary | 50 | 51.5 | not given |

The two agree within 0.2 mm. A stepped gauge was modelled to find
our own bore, then dropped before printing: the owner prefers to print the real part and reprint. With the first-try wall and gap they give about 196 ml in the classic and 174 ml in the Go before the joints: five
to six and a half scoops at 30-35 ml each. So it will be a stack.

More figures the owner passed on the same day (pages not opened here): Go bore 52 (coffeetime.freeflarum.com d/851),
classic bore 50 and **108 deep before it tapers** (Reddit r/AeroPress lsaahi), against 117.2 above. Plan the classic
stack for 108 until ours is measured: about 180 ml before the joints, five to six scoops.

## 2026-12-25 One plate for the P3C: classic set plus three downloaded models (sliced, not printed)

Ten parts, one PETG, Textured PEI, 0.20 mm: the classic cap, one one-scoop, two two-scoops, and three models from
other people for the owner's own use. Those stay out of git: an AeroPress filter case (William B-P, Standard Digital
File License), a 1Zpresso Q Air crank cap (RetroGamerBluts, BY-NC) and a coffee clip with lid (source not in the zip).
Job: `scratch/coffee-plate-petg/job.3mf` (git-ignored), Bambu Studio 02.09.02.65. Slicer's figures: 6 h 27 min with
the start routine, 184 g, no supports, no warnings; parts at least 13 mm apart. The unchanged
`petg-generic-4wall-20-0.4` profile gave 5 h 43 min (without the start routine; 6 h 19 min for this one) and 192 g.

| Changed from `petg-generic-4wall-20-0.4` | Why |
|---|---|
| gyroid infill, not grid | grid lines cross in the same layer and PETG piles up where the nozzle hits them |
| outer walls 100 mm/s, not 200 | smaller jump down to the slow overhang stretches; several small PETG parts on one plate came out ragged before (`methods/lessons.md`, 2026-12-17) |
| first layer 35 / 60 mm/s, not 50 / 105 | one lifted part can spoil all ten |
| travel avoids crossing walls | fewer strings inside the containers |
| no brim | a brim would weld the clip's print-in-place joints |
| bean parts: Arachne (variable-width wall generator), 3 walls, 6 bottom layers | a 1.2 mm wall becomes exactly three lines, a 1.2 mm floor is solid; checked in the G-code |
| clip 4 walls 20 %, everything else 3 walls 15 % | the clip is squeezed by hand, the rest is not loaded |

The crank cap's lettering was a separate inlay for a second colour; it is left out, so the text is engraved.
The clip's joints have 0.19-0.24 mm gaps in the model. The Oral-B case's 0.22 mm hinge came free in PETG on this printer.

**Clip dropped the same day** (owner): the clip and its lid took 3 h 4 min and 86 g of the plate. The job to print is
now `scratch/coffee-plate-petg-no-clip/job.3mf`: eight parts, same recipe, regrouped 12 mm apart round the middle of
the plate, 3 h 23 min with the start routine, 98 g. Sliced, not printed.

**Sanding and varnish.** The owner may sand and varnish what touches beans, to make it a little easier to keep clean;
no food-safety claim. The recipe already suits it, so it is unchanged: three solid lines in a 1.2 mm wall, a solid
1.2 mm floor, seams aligned in one line, hardened steel nozzles (no brass). Coat the inside, the cap's hollow and the
flat undersides. Keep varnish off the lugs, the 45 degree seats and the outside: the joint has 0.3 mm to spare per
side, the lugs 0.05 mm in height, the plunger 0.4 mm per side. Try the fit before sanding or coating.

## 2026-12-25 Grinder adapter, 1Zpresso Q Air to AeroPress (sliced, not printed)

`cad/grinder_adapter.py`. Neck as the Q-air catch cups (two files, identical necks), base as the Timemore C2 adapter,
both redrawn from measurements; sources and licences in the README. Level cuts differ from the donors by at most
2 mm2 at the neck and 9 mm2 at the skirt. Printed skirt down: the thread lies as it does on the cups, and the only
flat overhang is the 0.77 mm tooth, which the cups have too. The Whirly's inner lip was left out: it would start in
mid-air this way up. Rejected as a donor: the replacement body, whose thread is another joint (2 mm pitch).

Job to print: `scratch/coffee-plate-petg-adapter/job.3mf`, which replaces the two earlier plates: the eight parts plus the
adapter (Arachne, 4 walls: solid but for a little infill in the lugs), 11 mm apart. The owner skipped a thread test piece.

**Sent to the P3C the same day.** Supports considered and dropped: with automatic supports the slicer puts 2.1 g on the
plate, 1.5 g of it under the adapter's 0.8 mm thread tooth, where they would scar the thread. The owner chose Bambu
PETG Basic; grey-blue, feeder slot 3. Re-sliced with `petg-basic-4wall-20-0.4` and the same changes:
`scratch/coffee-plate-petg-basic/job.3mf`, 3 h 37 min with the start routine, 115 g, no supports, no warnings. Sent with
`workshop-print send --map 3` from a machine on the printer's network. This job replaces every earlier one above.

## 2026-12-26 Grinder adapter works

Owner: the 1Zpresso Q Air to AeroPress adapter printed and works well (PETG Basic, P3C). Not said yet: whether the
lugs were tried at the filter end (inverted), or how the bean containers fit. Photos to follow; to be published as a
remix of survivalpanda's Timemore C2 adapter.
