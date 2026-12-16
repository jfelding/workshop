"""Two-material version of the amber holder for the Bambu Lab P3C (a tool changer: each material has its own head).

The holder prints on its side, so the dovetail channel's upper flank hangs down towards the channel mouth and its
first strands are laid in the air, held at one end only (Bambu Studio: "floating cantilever"; ragged on the first PLA
print). Here a sacrificial PLA plug fills the channel under it. PETG does not bond well to PLA, so the plug is
pushed out of the open top end afterwards and the flank is left as printed on a solid face.

The holder itself is not changed: `exports/amber_holder.stl` is the PETG body. This writes the bodies that go with it,
all in the holder's print coordinates, so they line up when loaded together as one object with several parts:

- amber_holder__plug: the PLA plug for the holder's channel.
- amber_coupon__body, amber_coupon__plug: the spine's top end only, a quick test of the plug, the channel and the
  ring key's fit on this printer before the two-hour holder.

- amber_holder_tied: one material, no plug. The holder plus a thin tie bar on the spine's top face across the
  channel mouth, so the flank's first strand is a bridge held at both ends. Snip the tie's middle out before fitting
  the ring; the ends stay on the top face, where nothing touches them.

Nothing here has been printed. P3C facts (bed 256 x 256 x 260, PETG and PLA in separate tools) are from the
pufin-workshop repo's equipment/bambulab-p3c notes, 2026-12-16. No fit is characterised for the P3C or for PETG
key-in-channel: the coupon and ring v5 are the measurement.

    uv run python cad/amber_p3c.py     # writes exports/amber_holder__plug.*, amber_coupon__body.*, amber_coupon__plug.*
"""
import json

from build123d import Axis, Face, Wire, extrude

from workshop.cad.checks import fits_bed, overlap, volume
from workshop.cad.export import export
from workshop.cad.geometry import box, prism_yz

import amber_holder as ah

dim = ah.dim
BED_P3C = (256, 256, 260)
MATERIALS = {   # role -> filament. Tools change with the spools; map them in Bambu Studio's send dialog
    "body": "Bambu PETG Basic @BBL P3C",
    "plug": "Bambu PLA Basic @BBL P3C",
}
LAYER = 0.2

W, y_spine, y_wall, z_top, key_z0 = ah.W, ah.y_spine, ah.y_wall, ah.z_top, ah.key_z0
gap, depth = dim("PLUG_SIDE_GAP"), ah.depth

# whole = the holder with its channel filled; the plug is what the channel removed, then trimmed
whole = prism_yz(ah.profile, -W / 2, W / 2)
filled = whole - ah.holder                                   # exactly the channel inside the spine
plug = filled - box(-W, W, y_spine + depth - gap, y_wall, key_z0 - 1, z_top + 1)      # off the back wall
plug -= box(-W, W, y_spine - 1, y_wall, key_z0 - 1, key_z0 + gap)                     # off the floor end
zc, sw, sh = (key_z0 + z_top) / 2, dim("PLUG_SLOT_WIDTH"), dim("PLUG_SLOT_HALF_HEIGHT")
plug -= box(-sh, sh, y_spine - 1, y_spine + dim("PLUG_SLOT_DEPTH"), zc - sw / 2, zc + sw / 2)   # screwdriver slot

# single-material alternative: a tie bar on the spine's top face across the mouth; its middle is snipped out after printing
th, ts = dim("TIE_THICKNESS"), dim("TIE_HALF_SPAN")
_tie_xz = [(-ts - th, z_top), (-ts, z_top + th), (ts, z_top + th), (ts, z_top)]     # 45° ramp at the end printed first, so it grows out of the face
tie = extrude(Face(Wire.make_polygon([(x, y_spine, z) for x, z in _tie_xz], close=True)), amount=dim("TIE_DEPTH"), dir=(0, 1, 0))
holder_tied = ah.holder + tie
bridge_span = z_top - key_z0
collar_clear = y_spine - dim("PUMP_C_COLLAR_BASE_OD") / 2      # the tie stands above the collar's underside level: it must be clear of the collar

z_c0 = key_z0 - dim("COUPON_BELOW_FLOOR")
coupon = ah.holder & box(-W, W, y_spine - 1, y_wall + 1, z_c0, z_top + 1)


def to_print(part, ref):
    """Same pose as the holder (on its -x side), dropped onto the bed by `ref`'s lowest point."""
    r = ref.rotate(Axis.Y, -90)
    dz = -r.bounding_box().min.Z
    return part.rotate(Axis.Y, -90).translate((0, 0, dz))


holder_plug_print = to_print(plug, ah.holder)
holder_tied_print = to_print(holder_tied, ah.holder)
coupon_print, coupon_plug_print = to_print(coupon, coupon), to_print(plug, coupon)

if __name__ == "__main__":
    res = {}
    for name, body, pl in (("amber_holder", ah.holder_print, holder_plug_print),
                           ("amber_coupon", coupon_print, coupon_plug_print)):
        clash = overlap(body, pl)
        assert clash < 0.01, (name, clash)
        assert fits_bed(body, BED_P3C) and fits_bed(pl, BED_P3C), name
        b = pl.bounding_box()
        res[name] = dict(body_plug_overlap_mm3=round(clash, 3), plug_volume_cm3=round(volume(pl) / 1000, 2),
                         plug_z_from=round(b.min.Z, 2), plug_z_to=round(b.max.Z, 2),
                         layers_with_both_materials=round(b.size.Z / LAYER),
                         body_size_mm=[round(v, 1) for v in (body.bounding_box().size.X, body.bounding_box().size.Y,
                                                             body.bounding_box().size.Z)],
                         body_volume_cm3=round(volume(body) / 1000, 2))
    # the plug must fill the channel under the roof flank: what is left empty is only the two gaps and the slot
    res["channel_volume_cm3"] = round(volume(filled) / 1000, 3)
    res["channel_left_empty_cm3"] = round((volume(filled) - volume(plug)) / 1000, 3)
    res["materials"] = MATERIALS
    tb = to_print(tie, ah.holder).bounding_box()
    assert len(holder_tied.solids()) == 1 and fits_bed(holder_tied_print, BED_P3C)
    res["amber_holder_tied"] = dict(tie_volume_mm3=round(volume(tie), 1), tie_size_mm=[round(v, 2) for v in (tb.size.X, tb.size.Y, tb.size.Z)],
                                    flank_first_strand_span_mm=round(bridge_span, 1), solids=len(holder_tied.solids()),
                                    tie_to_pump_collar_mm=round(collar_clear, 2), tie_ring_overlap_mm3=round(overlap(tie, ah.ring), 3),
                                    added_volume_mm3=round(volume(holder_tied) - volume(ah.holder), 1))
    export("amber_holder_tied", holder_tied_print, ah.OUT)
    export("amber_holder__plug", holder_plug_print, ah.OUT)
    export("amber_coupon__body", coupon_print, ah.OUT)
    export("amber_coupon__plug", coupon_plug_print, ah.OUT)
    (ah.OUT / "checks-amber-p3c.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
