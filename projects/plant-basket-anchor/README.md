# Hanging plant basket anchor

Owner: Jacob Felding. Started 2026-12-19.

![Three anchors as they sit in the basket](exports/preview.png)

Turns a woven seagrass basket (Ø141 mm at the rim) into a hanging planter with a plastic bag as a waterproof
liner. Three small PETG plates sit on the inside wall, just below the rim. Each one takes a hanging cord and
pinches the bag's edge. From outside you see only the cords, which come out through the weave.

| | | |
|---|---|---|
| <img src="images/side.jpg" width="200"> | <img src="images/weave-gap-pushed-open.jpg" width="200"> | <img src="images/rim-diameter-calipers.jpg" width="200"> |
| The basket | Strands pushed apart: the gap the cord goes through | Rim, 141 mm outside |

## How it works

- **Cord.** Hitch the cord round the bar between the two slots, then take the tails out through a gap in the
  weave. When the basket hangs, the cord pulls the plate flat against the inside wall like a button, and
  the rows of weave above the gap carry the load up to the rim. The plate is 28 mm wide, so it cannot pull
  through a gap.
- **Bag.** A tongue on the plate's inner face makes a V-shaped slot that opens 2 mm at the top and closes to
  nothing 12 mm down. Fold the bag's edge over the tongue and push it into the V. It wedges wherever the V
  matches its thickness, so any bag fits without measuring the film.
- Nothing on the part depends on the wall's thickness, the weave or the cord. The plate's back is curved to
  the rim's radius, and the flexible basket takes up the difference.

## Parts

| Picture | Part | File | How many | Notes |
|---|---|---|---|---|
| <img src="exports/anchor.png" width="200"> | Anchor | `exports/anchor.stl` / `.step` | 3 | 28 × 36 × 6.8 mm in use. 3 mm plate, two 12 × 5 mm cord slots with a 4 mm bar between them (cord up to about 3 mm), bag clip at the top |

## Printing

On the **Bambu Lab P3C**, in PETG, with
[`petg-basic-4wall-20-0.4`](../../equipment/bambulab-p3c/profiles/petg-basic-4wall-20-0.4/) (or the Generic
PETG profile beside it, to match the spool). The STL is already oriented: it stands on one end, 12 × 36 mm
on the plate and 27 mm tall. It has no overhang steeper than 45°, so it needs **no supports**. Print three,
or four to keep a spare. Each is 3.4 cm³, about 4 g.

## Putting it together

1. Fold a cord in half. Push the fold through the **upper** slot from the back (the convex side), down
   over the front of the bar, and back through the **lower** slot. Pass both tails through the fold and
   pull tight (a girth hitch). The tails now leave from the back.
2. Pick three places 120° apart. At each one, push the strands apart about 30 mm below the rim, level with
   the bar when the plate's top sits a few mm below the rim. Feed both tails out through the gap and pull
   the plate against the wall, with the clip at the top facing into the basket.
3. Line the basket with the bag. Fold its edge over each tongue and press it down into the V. Trim the
   excess bag above the rim, or tuck it in.
4. Tie the cords together above the basket, or to a ring, and level the basket before you put the plant in.
   Water sparingly: a bag liner has no drain.

If the cords pull through the weave too easily, a zip tie round a vertical stake beside each anchor, on the
inside, adds a second hold that does not show.

## What I would change

Not printed yet.

## Build

```sh
./check.sh     # rebuilds exports/anchor.{stl,step,png}, preview.png and checks.json, then checks the pictures
```

## Licence

CC BY 4.0 (design files) and MIT (the script), like the rest of the workshop repo.
