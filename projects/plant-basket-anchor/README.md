# Hanging plant basket anchor

Owner: Jacob Felding. Started 2026-12-19.

![Three anchors as they sit in the basket](exports/preview.png)

Turns a woven seagrass basket (Ø141 mm at the rim) into a hanging planter with a plastic bag as a waterproof
liner. Three small PETG plates sit horizontally on the inside wall, a little below the rim. Each one takes a
hanging cord and holds the bag on two hooks. From outside you see only the cords, which come in through the
weave.

| | | |
|---|---|---|
| <img src="images/side.jpg" width="200"> | <img src="images/weave-gap-pushed-open.jpg" width="200"> | <img src="images/rim-diameter-calipers.jpg" width="200"> |
| The basket | Strands pushed apart: the gap a cord goes through | Rim, 141 mm outside |

## How it works

<img src="exports/side_cut.png" width="320" align="right">

- **Cord.** One cord per anchor comes in through a gap in the weave, passes through one hole, runs across the
  plate's front and leaves through the other hole and a second gap. Outside, the two legs meet in an inverted
  Y above the basket. When the basket hangs, the cord pulls the plate flat against the wall, and the weave
  above the gaps carries the load. With two holes 22 mm apart, the plate cannot turn.
- **Bag.** Each anchor has two short J-hooks that open upwards. Fold the bag's edge outwards over the hooks
  and tuck it down between hook and plate. The bag hangs over the rounded tops, so its weight keeps it
  engaged. The 2 mm pocket narrows to 1 mm at the entrance, so a tucked edge does not ride out. The hooks are
  2.2 mm thick and do not need to spring: nothing depends on how PETG springs or creeps.
- **Fit.** Nothing on the part depends on the wall's thickness, the weave or the bag. The back is curved to
  the rim's radius, and the flexible basket takes up the difference. The cord holes take cord of 2–3 mm.

## Parts

| Picture | Part | File | How many | Notes |
|---|---|---|---|---|
| <img src="exports/anchor.png" width="200"> | Anchor | `exports/anchor.stl` / `.step` | 3 | 44 × 14 mm, 3 mm plate, about 7 mm deep with the hooks. Two Ø3.5 cord holes 22 mm apart, two J-hooks with a 2 mm pocket and a 1 mm entrance |

## Printing

On the **Bambu Lab P3C**, in PETG, with
[`petg-basic-4wall-20-0.4`](../../equipment/bambulab-p3c/profiles/petg-basic-4wall-20-0.4/) (or the Generic
PETG profile beside it, to match the spool). The STL is oriented as it hangs: it stands on its bottom edge,
a curved strip 44 mm long and 3–7 mm wide, 14 mm tall. Every layer is the same shape, so it needs
**no supports**. The holes have 45° roofs. Print three, or four to keep a spare. Each is 2.2 cm³, under 3 g.
Use a brim if the slicer's preview shows the strip rocking.

## Putting it together

1. Pick three places 120° apart. At each one, hold an anchor against the inside wall, hooks facing into the
   basket and its top edge 5–10 mm below the rim. Push the strands apart level with each hole.
2. Take a cord in from outside through one gap, through the plate from the back, across the front, back out
   through the other hole and the other gap. Even the two legs up; they meet in a Y above the basket.
3. Tie the three cords together above the basket, or to a ring, and level it.
4. Line the basket with the bag. Fold its edge outwards over the hooks and tuck it down behind them.
   Put the plant in. Water sparingly: a bag liner has no drain.

If you want the cord fixed instead of sliding through, use two cord ends per anchor with a stopper knot on the
inside of each hole. A zip tie round a vertical stake, on the inside, adds a hold that does not show if the
cords ever pull through the weave.

## What I would change

Not printed yet.

## Build

```sh
./check.sh     # rebuilds exports/anchor.{stl,step,png}, preview.png and checks.json, then checks the pictures
```

## Licence

CC BY 4.0 (design files) and MIT (the script), like the rest of the workshop repo.
