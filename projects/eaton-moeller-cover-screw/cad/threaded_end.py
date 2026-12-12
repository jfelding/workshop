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


def tooth(r_minor, depth, pitch, z0, z1, width=0.9, steps=24):
    """One helical tooth, cosine profile (flanks never steeper than 45° for depth/pitch ≤ 0.55)."""
    w = width * pitch
    rz = [(r_minor - 0.15, -w / 2)]
    for i in range(steps + 1):
        dz = -w / 2 + w * i / steps
        rz.append((r_minor + depth * (1 + math.cos(2 * math.pi * dz / w)) / 2, dz))
    rz.append((r_minor - 0.15, w / 2))
    profile = Face(Wire.make_polygon([(r, 0, z0 + z) for r, z in rz], close=True))
    path = Helix(pitch, z1 - z0, r_minor, center=(0, 0, z0))
    return sweep(profile, path=path, frame=SweepFrame.FRENET)


def threaded_end(z_shoulder, z_tip, r_shank, major, minor, pitch, tip_d, tip_half_angle, shoulder_angle=45.0):
    """Solid from the shoulder (z_shoulder, radius r_shank) to the flat tip face at z_tip."""
    r_maj, r_min = major / 2, minor / 2
    t = math.tan(math.radians(tip_half_angle))
    s = 1 / math.tan(math.radians(shoulder_angle))          # dz per dr under the shoulder

    def envelope_r(z):
        return min(r_maj, r_shank + (z - z_shoulder) / s, tip_d / 2 + (z_tip - z) * t)

    zs = sorted({z_shoulder, z_shoulder + (r_maj - r_shank) * s, z_tip - (r_maj - tip_d / 2) / t, z_tip})
    envelope = revolved([(envelope_r(z), z) for z in zs])
    zc = sorted({z_shoulder, z_shoulder + (r_min - r_shank) * s, z_tip - (r_min - tip_d / 2) / t, z_tip})
    core = revolved([(min(r_min, envelope_r(z)), z) for z in zc])
    # Start the helix off a whole pitch: at exactly one pitch below the shoulder a profile vertex met the
    # envelope's edge and OCCT returned an empty intersection without an error (Ø9.4 gauge, 2026-12-12).
    for lead in (1.37, 1.13, 1.61):
        teeth = tooth(r_min, r_maj - r_min, pitch, z_shoulder - lead * pitch, z_tip + pitch) & envelope
        if teeth.solids() and teeth.is_valid and teeth.volume > 0:
            body = core + teeth
            if len(body.solids()) == 1 and body.is_valid:
                return body
    raise RuntimeError(f'thread boolean failed for major {major}')
