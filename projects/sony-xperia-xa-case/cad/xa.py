"""Shared geometry: the bumper body and the backplate, in the vendor mesh's frame (see measurements.py).

Only arithmetic on measurements.py and build123d solids here; the part scripts orient and export them.
The bumper is rebuilt from the vendor part's phone side, then gets two dovetail rails and a top stop on its back.
The plate slides in from the bottom (USB) end under the rails until it meets the stop, and a small bump under its
tail drops into a groove in the bottom rim.
"""
import math

from build123d import (Axis, Circle, Face, Location, Plane, Rectangle, RectangleRounded, Vector, Wire, extrude,
                       fillet, loft)

from workshop.cad.geometry import box, cylinder
from workshop.measure import dims

import measurements as m

dim = dims(m)


def rrect(x0, x1, y0, y1, r, z0, z1):
    """Rounded-rectangle prism from its extents."""
    face = Plane.XY.offset(z0) * Location(((x0 + x1) / 2, (y0 + y1) / 2, 0)) * RectangleRounded(x1 - x0, y1 - y0, r)
    return extrude(face, amount=z1 - z0)


def rrect_face(x0, x1, y0, y1, r, z):
    return Plane.XY.offset(z) * Location(((x0 + x1) / 2, (y0 + y1) / 2, 0)) * RectangleRounded(x1 - x0, y1 - y0, r)


class Bumper:
    """Derived sizes of one bumper. `extra` loosens the cavity (spare bumper); `wall` = vendor for the overlay."""

    def __init__(self, extra=0.0, extra_depth=0.0, wall=None, dropin=False, inset=0.0, seat=None, band=0.0,
                 pocket=None):
        self.L = dim('CAVITY_LENGTH') + extra
        self.W = dim('CAVITY_WIDTH') + extra
        self.D = dim('CAVITY_DEPTH') + extra_depth
        self.e = extra / 2                      # cavity grows this much on each side, about the vendor's centre
        self.wall = (dim('WALL') if wall is None else wall) - self.e
        self.R = dim('CAVITY_CORNER_R') + self.e
        # outside, the same for the normal and the spare bumper
        self.x0, self.x1 = -self.e - self.wall, dim('CAVITY_LENGTH') + self.e + self.wall
        self.y0, self.y1 = -self.e - self.wall, dim('CAVITY_WIDTH') + self.e + self.wall
        self.Ro = dim('OUTER_CORNER_R')
        self.zf = -dim('FRONT_LIP')             # screen-side face, on the bed
        self.dropin = dropin                    # no rear lip: the plate lies on the phone in a closed dovetail
        self.inset = inset                      # drop-in: the dovetail pocket this much smaller a side (a tight one)
        self.inset_end = inset                  # ... and at the two ends
        if pocket is not None:                  # drop-in: the pocket's land modelled at this (length, width)
            s = dim('RAIL_STEM')
            self.inset_end = (self.x1 - self.x0 - 2 * s - pocket[0]) / 2
            self.inset = (self.y1 - self.y0 - 2 * s - pocket[1]) / 2
        self.seat = dim('DROPIN_SEAT') if seat is None else seat
        self.band = band                        # drop-in: outward band on the long sides round the pocket, for stiffness
        self.zb = self.D + (0 if dropin else dim('REAR_LIP'))   # where the plate's inner face rests
        self.zt = self.zb + dim('PLATE')        # top of the rails, flush with the plate

    # cavity faces, in the frame
    @property
    def cx0(self): return -self.e
    @property
    def cx1(self): return dim('CAVITY_LENGTH') + self.e
    @property
    def cy0(self): return -self.e
    @property
    def cy1(self): return dim('CAVITY_WIDTH') + self.e


def phone_side(b, cap=True):
    """The bumper body: the vendor part's phone side on `b`'s outside, without rails."""
    lip, reach = dim('FRONT_LIP'), dim('REAR_LIP_REACH')
    body = rrect(b.x0, b.x1, b.y0, b.y1, b.Ro, b.zf, b.zb)
    cavity = rrect(b.cx0, b.cx1, b.cy0, b.cy1, b.R, 0, b.D)
    cavity = fillet(cavity.edges().group_by(Axis.Z)[0], dim('FRONT_EDGE_R'))
    body -= cavity
    # The vendor rounds the screen-side cavity edge only on the half away from the buttons: the whole -y side,
    # the bottom end up to the USB slot and the top end up to the earpiece relief (the vendor's button-side
    # corners keep a sliver of it; left out, 0.5 mm² a corner). A fillet cannot stop
    # mid-chain, so cut its material away on the rest (that leaves a sharp step where it ends, as the vendor's).
    sharp = rrect(b.cx0, b.cx1, b.cy0, b.cy1, b.R, -0.01, dim('FRONT_EDGE_R'))
    body -= sharp & (box(b.cx0 - 1, b.cx1 + 1, dim('USB_SLOT')[0], b.cy1 + 1, -1, 2)
                     + box(b.cx1 - 10, b.cx1 + 1, dim('EARPIECE_RELIEF')[0], b.cy1 + 1, -1, 2))
    body -= rrect(b.cx0 + lip, b.cx1 - lip, b.cy0 + lip, b.cy1 - lip, b.R - lip, b.zf - 1, 0.01)
    body -= rrect(b.cx0 + reach, b.cx1 - reach, b.cy0 + reach, b.cy1 - reach, dim('REAR_OPENING_CORNER_R'),
                  b.D - 0.01, b.zb + 5)
    ey0, ey1 = dim('EARPIECE_RELIEF')
    body -= rrect(b.cx1 - lip - 1, b.cx1 + 0.01, ey0, ey1, 0.9, b.zf - 1, 0.01)
    return body - openings(b)


def flare(c, size, normal, face, f):
    """A 45° outward countersink `f` deep round an opening: c = its centre on the outside face (3D), size =
    (w, h) for a slot or (d,) for a hole, normal = the outward axis 'x' or 'y' with its sign."""
    sign, axis = (-1 if normal[0] == '-' else 1), normal[-1]
    n = (sign, 0, 0) if axis == 'x' else (0, sign, 0)
    xd = (0, 1, 0) if axis == 'x' else (1, 0, 0)
    sec = []
    for k, grow in ((-f, 0.0), (0.02, f + 0.02)):
        o = Vector(*c) + Vector(*n) * k
        pl = Plane(origin=o, x_dir=xd, z_dir=n)
        sec.append(pl * (Circle(size[0] / 2 + grow) if len(size) == 1 else
                         Rectangle(size[0] + 2 * grow, size[1] + 2 * grow)))
    return loft(sec)


def openings(b):
    """Button, port and speaker openings, at the vendor positions (they follow the phone, not the cavity size).
    The button openings get the vendor's outward flare, which lets a thumb reach the buttons through the wall."""
    z0, z1 = dim('SLOT_Z')
    zh, f = dim('HOLE_Z'), dim('OPENING_FLARE')
    out, t = b.wall + b.e + 1, 2 * (b.wall + b.e) + 2     # reach through the wall from inside the cavity
    right, bottom, top = dim('CAVITY_WIDTH'), 0.0, dim('CAVITY_LENGTH')
    zc, h = (z0 + z1) / 2, z1 - z0

    def mid(r): return (r[0] + r[1]) / 2

    def span(r): return r[1] - r[0]
    ck, vo, sp = dim('CAMERA_KEY_SLOT'), dim('VOLUME_SLOT'), dim('SPEAKER_SLOT')
    cuts = [
        box(*ck, right - 1, right + out, z0, z1), flare((mid(ck), b.y1, zc), (span(ck), h), '+y', b.y1, f),
        box(*vo, right - 1, right + out, z0, z1), flare((mid(vo), b.y1, zc), (span(vo), h), '+y', b.y1, f),
        cylinder(dim('POWER_HOLE_D') / 2, t, 'y', (dim('POWER_HOLE_X'), right, zh)),
        flare((dim('POWER_HOLE_X'), b.y1, zh), (dim('POWER_HOLE_D'),), '+y', b.y1, f),
        box(bottom - out, bottom + dim('FRONT_LIP') + 0.01, *dim('USB_SLOT'), b.zf - 1, b.D),
        box(bottom - out, bottom + 1, *sp, z0, z1),
        cylinder(dim('JACK_HOLE_D') / 2, t, 'x', (top, dim('JACK_HOLE_Y'), zh)),
        cylinder(dim('MIC_HOLE_D') / 2, t, 'x', (top, dim('MIC_HOLE_Y'), zh)),
    ]
    s = cuts[0]
    for c in cuts[1:]:
        s += c
    return s


def plate_outline(b, inset, z, tail=None, end=0.0):
    """The plate's outline at height z, `inset` in from its widest (root) outline, the two ends `end` further.
    The tail stays at the bumper's bottom edge (a drop-in plate's is closed like the others); the other sides sit
    RAIL_STEM in from the outside."""
    s = dim('RAIL_STEM')
    if b.dropin:
        tail = b.x0 + s + inset + end
    return rrect_face(b.x0 if tail is None else tail, b.x1 - s - inset - end, b.y0 + s + inset, b.y1 - s - inset,
                      b.Ro - s - inset, z)


def dovetail(b, gap=0.0, z0=None, end=0.0):
    """The plate's dovetail body, `gap` per side smaller than the rails' channel (`end` more at the two ends):
    land, 45° face, top."""
    land, u = dim('RAIL_LAND'), dim('RAIL_UNDERCUT')
    za = b.zb if z0 is None else z0
    zl, zu = b.zb + land, b.zb + land + u
    root = extrude(plate_outline(b, gap, za, end=end), amount=zl - za)
    face = loft([plate_outline(b, gap, zl, end=end), plate_outline(b, gap + u, zu, end=end)])
    top = extrude(plate_outline(b, gap + u, zu, end=end), amount=b.zt - zu)
    return root + face + top


def channel(b):
    """Where the plate may be: the dovetail swept out past the bottom end, plus the undercut-free tail zone.
    Drop-in: the closed dovetail, DROPIN_SEAT lower, open to the back."""
    if b.dropin:
        sz, i, e = b.seat, b.inset, b.inset_end - b.inset
        c = dovetail(b, i, b.zb - 0.01, e).translate((0, 0, -sz))
        return c + extrude(plate_outline(b, dim('RAIL_UNDERCUT') + i, b.zt - sz - 0.01, end=e), amount=sz + 1)
    c = dovetail(b, 0.0, b.zb - 0.01)
    c += c.translate((-40, 0, 0))
    s = dim('RAIL_STEM')
    c += box(b.x0 - 1, b.x0 + dim('TAIL_FREE'), b.y0 + s, b.y1 - s, b.zb - 0.01, b.zt + 1)
    return c


def bump_profile(x, z, h, flat=0.2, back=60, front=30):
    """(x, z) points of a bump `h` high standing down from z, steep face toward -x, ramp toward +x."""
    a = flat / 2 + h / math.tan(math.radians(back))
    c = flat / 2 + h / math.tan(math.radians(front))
    return [(x - a, z), (x - flat / 2, z - h), (x + flat / 2, z - h), (x + c, z)]


def prism_xz(points, y0, y1):
    """Extrude an (x, z) outline along Y between y0 and y1."""
    wire = Wire.make_polygon([(x, y0, z) for x, z in points], close=True)
    return extrude(Face(wire), amount=y1 - y0, dir=(0, 1, 0))


def rails(b):
    """The rails and top stop on the bumper's back, the detent grooves and the lead-in on the bottom rim."""
    cap = rrect(b.x0, b.x1, b.y0, b.y1, b.Ro, b.zb, b.zt) - channel(b)
    return cap


def rim_cuts(b):
    """Grooves for the detent bumps, and the lead-in chamfer on the bottom outer edge they ride over."""
    h, g = dim('DETENT_BUMP'), dim('DETENT_GROOVE')
    xg = dim('DETENT_X')
    li = dim('LEAD_IN')
    cuts = None
    for y0, y1 in dim('DETENT_SPANS'):
        # the bump's own profile, sunk so it leaves a groove g deep, widened 0.1 for print slop
        pts = bump_profile(xg, b.zb + 0.01, g + 0.01, flat=0.4)
        pts = [(pts[0][0] - 0.1, b.zb + 0.2)] + pts + [(pts[-1][0] + 0.1, b.zb + 0.2)]
        groove = prism_xz(pts[::-1], y0, y1)
        lead = prism_xz([(b.x0 - 0.01, b.zb - li - 0.01), (b.x0 + li + 0.01, b.zb + 0.01),
                         (b.x0 - 0.01, b.zb + 0.01)], y0 - 1, y1 + 1)
        for c in (groove, lead):
            cuts = c if cuts is None else cuts + c
    return cuts


def bumper(b, with_rails=True):
    body = phone_side(b)
    if b.dropin:
        body += rrect(b.x0, b.x1, b.y0, b.y1, b.Ro, b.zb, b.zt)
        if b.band:
            body += stiffening_band(b)
        return body - channel(b)
    if with_rails:
        body += rails(b)
        body -= rim_cuts(b)
    return body


def stiffening_band(b):
    """`b.band` more wall outside the long sides, over the rail and the wall just under it: the part that bends
    when the plate is pushed out. It starts above the button openings and their flares, with a 45° underside so
    it prints without support."""
    t = b.band
    z0 = dim('SLOT_Z')[1] + dim('OPENING_FLARE') + 0.2
    outer = lambda d, z: rrect_face(b.x0, b.x1, b.y0 - d, b.y1 + d, b.Ro, z)
    grown = loft([outer(0, z0), outer(t, z0 + t)]) + extrude(outer(t, z0 + t), amount=b.zt - z0 - t)
    return grown - rrect(b.x0, b.x1, b.y0, b.y1, b.Ro, z0 - 1, b.zt + 1)


def window(b, z0, z1):
    """The camera window through the plate: lens ring and flash plus WINDOW_MARGIN, up to the rear opening."""
    mg = dim('WINDOW_MARGIN')
    x0 = dim('FLASH_X') - dim('FLASH_D') / 2 - mg
    x1 = min(dim('CAMERA_LENS_X') + dim('CAMERA_LENS_D') / 2 + mg, b.cx1 - dim('REAR_LIP_REACH') - 0.5)
    y0 = dim('CAMERA_LENS_Y') - dim('CAMERA_LENS_D') / 2 - mg
    y1 = min(dim('CAMERA_LENS_Y') + dim('CAMERA_LENS_D') / 2 + mg, b.cy1 - dim('REAR_LIP_REACH') - 0.5)
    return (x0, x1, y0, y1)


def plate(b, gap, bump=True):
    """One backplate with `gap` rail clearance per side, in the bumper's frame (seated, before any preload)."""
    p = dovetail(b, gap)
    # elephant's-foot relief round the outer face, which is the first layer when printed face-down
    f = dim('FIRST_LAYER_RELIEF')
    x0, x1, y0, y1 = window(b, 0, 0)
    w, ch = dim('WINDOW_R'), dim('WINDOW_CHAMFER')
    p -= rrect(x0, x1, y0, y1, w, b.zb - 1, b.zt + 1)
    p -= loft([rrect_face(x0, x1, y0, y1, w, b.zt - ch), rrect_face(x0 - ch - 0.01, x1 + ch + 0.01, y0 - ch - 0.01,
                                                                   y1 + ch + 0.01, w + ch, b.zt + 0.01)])
    # the outer face's edge: chamfer f, cut as a loft from the top outline to one f smaller
    u = dim('RAIL_UNDERCUT')
    top = b.zt
    ring = (box(b.x0 - 1, b.x1 + 1, b.y0 - 1, b.y1 + 1, top - f, top + 1)
            - loft([plate_outline(b, gap + u, top - f, b.x0 - 1), plate_outline(b, gap + u + f, top + 0.01, b.x0 - 1)]))
    p -= ring
    # fingernail chamfer under the tail, middle of the bottom end
    n = dim('NAIL')
    if b.dropin:
        return p
    p -= prism_xz([(b.x0 - 0.01, b.zb - 0.01), (b.x0 + n, b.zb - 0.01), (b.x0 - 0.01, b.zb + n)], *dim('NAIL_SPAN'))
    if bump:
        for y0, y1 in dim('DETENT_SPANS'):
            p += prism_xz(bump_profile(dim('DETENT_X'), b.zb + 0.01, dim('DETENT_BUMP') + 0.01), y0 + 1, y1 - 1)
    return p


def shim(b, t):
    """A plate-shaped shim `t` thick with the camera window, between the plate and the phone's back."""
    g = dim('SHIM_GAP')
    x0, x1, y0, y1 = window(b, 0, 0)
    return (rrect(b.cx0 + g, b.cx1 - g, b.cy0 + g, b.cy1 - g, b.R - g, b.zb - t, b.zb)
            - rrect(x0, x1, y0, y1, dim('WINDOW_R'), b.zb - t - 1, b.zb + 1))
