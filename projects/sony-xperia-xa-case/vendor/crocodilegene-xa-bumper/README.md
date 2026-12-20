# Sony Xperia XA case, by CrocodileGene

- **Author:** CrocodileGene
- **Title:** Sony Xperia XA case
- **Link:** https://www.thingiverse.com/thing:2440228
- **Licence:** Creative Commons Attribution-NonCommercial-ShareAlike (CC BY-NC-SA)
- **Files here:**
  - `Sony_Xperia_XA_case.stl`, unchanged. SHA-256 `307d1a36bdcf9abea0bba980eb3f0300d9c85bb15051c66e7b591e9bfd79af1f`.
  - `phone-in-bumper.jpg`, the author's photo from the Thingiverse page, with its metadata removed.
- **Author's notes:** PLA, 0.2 mm layers, no supports.

## How this project uses it

The bumper in this project was rebuilt in code (`cad/xa.py`) from sections of this mesh:
- cavity, corner and edge radii;
- both lips;
- the earpiece relief;
- every button and port opening.

`cad/check.py` compares the rebuild against this file at 15 section planes on every run. The rebuild is then
changed: a 1.2 mm wall instead of 1.0, dovetail rails, a top stop and detent grooves on the back.

So `bumper` and `bumper_loose` are derived works and stay **CC BY-NC-SA**. The plates, coupons and dummy phone
are our own (CC BY 4.0). They only fit against the bumper.

The download ZIP in `~/Downloads` (`proto/XA`) carried a `Bumper.stl` byte-identical to this file.
