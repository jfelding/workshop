"""The threaded end shared by the screw and the thread gauges: shoulder, thread, cone tip.

Axis is z, tip towards +z. Everything is a revolved core plus one swept tooth, cut to an envelope
(a 45° cone under the shoulder and the tip cone), so no face points steeply down when printed head-down.
"""
import math

from build123d import Axis, Face, Helix, SweepFrame, Wire, revolve, sweep


def revolved(rz):
    """Solid of revolution about Z from an outline of (r, z) points, closed through the axis."""
    pts = [(0, rz[0][1])] + list(rz) + [(0, rz[-1][1])]
    return revolve(Face(Wire.make_polygon([(r, 0, z) for r, z in pts], close=True)), Axis.Z)


def tooth(r_minor, depth, pitch, z0, z1, crest_flat, root_flat):
    """One helical tooth: a flat crest, straight flanks and a flat groove bottom between turns."""
    w, c = pitch - root_flat, crest_flat
    rz = [(r_minor - 0.15, -w / 2), (r_minor, -w / 2), (r_minor + depth, -c / 2),
          (r_minor + depth, c / 2), (r_minor, w / 2), (r_minor - 0.15, w / 2)]
    profile = Face(Wire.make_polygon([(r, 0, z0 + z) for r, z in rz], close=True))
    path = Helix(pitch, z1 - z0, r_minor, center=(0, 0, z0))
    return sweep(profile, path=path, frame=SweepFrame.FRENET)


def flank_angle(major, minor, pitch, crest_flat, root_flat):
    """Degrees from the axis; the flank facing the bed overhangs by this much when printed head-down."""
    return math.degrees(math.atan((major - minor) / (pitch - root_flat - crest_flat)))


def threaded_end(z_shoulder, z_tip, r_shank, major, minor, pitch, crest_flat, root_flat,
                 tip_d, tip_half_angle, tip_cone_l, run_in, tip_edge, shoulder_angle=45.0):
    """Solid from the shoulder (z_shoulder, radius r_shank) to the flat tip face at z_tip.

    The plain cone is tip_cone_l long and ends below the crests; over the next run_in the envelope rises to
    the major diameter, so the ridge fades in there instead of the cone eating the first turns.
    """
    r_maj, r_min = major / 2, minor / 2
    t = math.tan(math.radians(tip_half_angle))
    s = 1 / math.tan(math.radians(shoulder_angle))          # dz per dr under the shoulder
    z_base, r_base = z_tip - tip_cone_l, tip_d / 2 + tip_cone_l * t
    k = max(r_maj - r_base, 0.0) / run_in                    # dr per dz over the run-in

    def limit(z):                                            # the envelope without the major-diameter cap
        nose = tip_d / 2 + (z_tip - z) * t if z >= z_base else r_base + (z_base - z) * k
        return min(r_shank + (z - z_shoulder) / s, nose, tip_d / 2 - tip_edge + (z_tip - z))

    def outline(r_cap):
        zs = {z_shoulder, z_shoulder + (r_cap - r_shank) * s, z_base, z_tip - tip_edge / (1 - t), z_tip,
              z_base - (r_cap - r_base) / k if r_cap > r_base else z_tip - (r_cap - tip_d / 2) / t}
        return revolved([(min(r_cap, limit(z)), z) for z in sorted(zs)])

    envelope, core = outline(r_maj), outline(r_min)
    # Start the helix off a whole pitch: at exactly one pitch below the shoulder a profile vertex met the
    # envelope's edge and OCCT returned an empty intersection without an error (Ø9.4 gauge, 2026-12-12).
    for lead in (1.37, 1.13, 1.61):
        teeth = tooth(r_min, r_maj - r_min, pitch, z_shoulder - lead * pitch, z_tip + pitch,
                      crest_flat, root_flat) & envelope
        if teeth.solids() and teeth.is_valid and teeth.volume > 0:
            body = core + teeth
            if len(body.solids()) == 1 and body.is_valid:
                return body
    raise RuntimeError(f'thread boolean failed for major {major}')
