# AeroPress accessories

![The classic stack pulled apart: cap, one-scoop, two two-scoop containers](exports/preview.png)

Owner: Jacob Felding. Started 2026-12-25. Status: the grinder
adapter is printed and works well; the classic containers' fit is not reported yet. The Go set is designed, not printed.

Printed accessories for the AeroPress: stacking bean containers, and an adapter that lets a 1Zpresso Q Air grind
straight into it.

The **bean containers** travel inside the hollow plunger of the
classic AeroPress (now sold as the Original) or the AeroPress Go. They stack: a container's floor is the lid of the
one below, and one cap closes the top. The cap is wider than the plunger's opening, so the stack cannot drop in and
get stuck; lift it by the bevelled edge.

**The plunger sizes come from other owners' posts, not from our own calipers** (`cad/measurements.py`), and no PETG
sliding fit has been measured for this printer. The first print is the test. The adapter's sizes come from other
people's models (below).

## Parts

One set is for the classic, the other for the Go. They do not mix.

| Picture | Part | File | Classic stack | Go stack | Holds |
|---|---|---|---|---|---|
| <img src="exports/cap_classic.png" width="220"> | Cap, classic | `exports/cap_classic.stl` | 1 | | |
| <img src="exports/one_scoop_classic.png" width="220"> | One-scoop, classic | `exports/one_scoop_classic.stl` | 1 | | 30 ml, 45 under the cap |
| <img src="exports/two_scoop_classic.png" width="220"> | Two-scoop, classic | `exports/two_scoop_classic.stl` | 2 | | 60 ml, 75 under the cap |
| <img src="exports/cap_go.png" width="220"> | Cap, Go | `exports/cap_go.stl` | | 1 | |
| <img src="exports/one_scoop_go.png" width="220"> | One-scoop, Go | `exports/one_scoop_go.stl` | | optional | 30 ml, 46 under the cap |
| <img src="exports/two_scoop_go.png" width="220"> | Two-scoop, Go | `exports/two_scoop_go.stl` | | 2 | 60 ml, 76 under the cap |
| <img src="exports/grinder_adapter.png" width="220"> | Grinder adapter, 1Zpresso Q Air to AeroPress | `exports/grinder_adapter.stl` | separate | | |

A scoop here is 30 ml, level. The container under the cap gets about 15 ml more, because the cap is hollow. Any order
works. The full classic stack holds 165 ml, the Go's 136 ml.

![The classic stack shut, cut in half](exports/section_classic.png)

## Using it

Drop a piece into the mouth of the one below, turning until it falls in, then turn it clockwise about a sixth of a
turn until it is snug. Take the stack out of the plunger before you open it, and before you brew.

## Grinder adapter

<img src="images/on-aeropress-inverted.jpg" alt="The adapter between the Q Air and an inverted AeroPress" width="360">

Screws into the 1Zpresso Q Air where its catch cup goes, so it grinds straight into the AeroPress. Slip it over the
plain end of the chamber, or, brewing inverted, over the filter end, where four lugs turn under the flange like the
filter cap's. Keep one hand on the crank and the
other on the grinder body, or grinding is awkward. The way through is 40.2 mm, as wide as the catch cup, and only widens downwards: no ledge holds grounds.

![The adapter on a chamber, cut in half](exports/section_grinder_adapter.png)

The geometry is redrawn from numbers read off other people's working models; none of their meshes are in it.

| Side | Read from | Licence |
|---|---|---|
| Thread and shoulder | [Q-air original catch cup](https://www.printables.com/model/999920-1zpresso-q-air-original-catch-cup-15-20g) and [35 g catch cup](https://www.printables.com/model/910856-1zpresso-q-air-35-gram-catch-cup), Alexander Pieman; the same neck on both | public domain |
| Socket, skirt, lugs | [Timemore C2 AeroPress adapter](https://www.thingiverse.com/thing:5162300), survivalpanda | CC BY-NC |
| Chamber size, second opinion on the socket (63.8 against 64.0) | [Timemore Whirly adapter](https://makerworld.com/en/models/3814257), willyrosner | CC BY-NC-ND |

The [replacement grinder body](https://makerworld.com/en/models/2448835-q-air-body-replacement) (Bigslug333) was no
help: its thread has a 2 mm pitch in a 44.6 mm bore, and the cup's has 4 mm and 45.5 mm. It mates with another part.

## Printing

PETG on the Bambu Lab P3C, 0.4 mm nozzle, 0.2 mm layers, Textured PEI plate. As the files lie, **no supports**:
containers mouth up, cap top down, adapter thread up. Slice from the profile `petg-basic-4wall-20-0.4` (Bambu PETG
Basic) or `petg-generic-4wall-20-0.4` (any other PETG) with these changes:

| Setting | Bean containers and cap | Grinder adapter | Why |
|---|---|---|---|
| Walls | 3 | 4 | the containers' 1.2 mm wall is exactly three lines; the adapter comes out solid |
| Wall generator | Arachne (variable-width lines) | Arachne | fills thin walls without gaps |
| Bottom layers | 6 | stock | makes the containers' 1.2 mm floor solid |
| Infill | 15 % gyroid | 15 % gyroid | grid lines cross in the same layer, and PETG piles up there |
| Outer wall speed | 100 mm/s | 100 mm/s | cleaner surfaces where parts slide or screw together |
| First layer | 35 mm/s, infill 60 | the same | holds better; matters most on a full plate |
| Avoid crossing walls | on | on | fewer strings inside |

Print the classic cap and one one-scoop first if you want to test cheaply: together they carry every fit of the containers.

To sand and varnish the inside, try the fits first, and keep varnish off the lugs, the sloped seats, the threads and
the inside of the adapter's skirt. That makes a part easier to wipe clean; it does not make it food-safe.

| If | Change in `cad/measurements.py` |
|---|---|
| it is tight or loose in the plunger | `BORE_GAP` |
| the pieces will not drop together, or bind while turning | `JOINT_GAP` up by 0.1 |
| your scoop is heaped | `SCOOP_ML` |
| the adapter is tight or loose on the grinder | `CUP_NECK` and `CUP_THREAD_OD` together, 0.2 at a time |
| the adapter is tight or loose on the AeroPress | `C2_SOCKET` |
| the stack stands up out of the plunger | `CLASSIC_DEPTH` or `GO_DEPTH` |

Wash by hand, not in the dishwasher: hot water can warp PETG, and layer lines hold coffee oil.

## Build

```sh
./check.sh     # rebuilds everything into exports/ and checks fit, closure, walls and printability
```

## Licence

- **Bean containers and caps**, pictures and text: our own design,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Grinder adapter** (`exports/grinder_adapter.stl`, `.step`):
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), so not for sale. Its socket, skirt and lugs follow
  survivalpanda's Timemore C2 adapter, which is CC BY-NC: remixes are allowed with credit, for non-commercial use.
  Changed: a Q Air catch cup neck instead of the C2 thread, a thicker cone, a shoulder for the grinder. The neck follows
  Alexander Pieman's catch cups, which are public domain; credited anyway.
- The Whirly adapter does not allow remixes. Nothing of its shape is used: it only confirmed the chamber's size.
- The scripts are MIT, like the rest of the repo.
