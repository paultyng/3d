"""Tapered dovetail slide joint: a rail under a handle slides into a channel in the back
of a part (e.g. a stamp plate) from its -Y edge and stops at +Y.

Frame: the joint face is z = 0. The rail hangs below z = 0 (its root overlaps 0.6 mm up
into the handle). The channel is cut upward from z = 0 into the part. Both get narrower
toward +Y (TAPER over RAIL_LEN), so the rail wedges snug when pushed home against the stop.

Clearance is printer-specific and lives in tolerances/*.yaml (dovetail.channel_clear):
it is cut into the channel only, so one rail fits every channel ever printed.
"""
import math
from dataclasses import dataclass

from build123d import (Align, Axis, BasePartObject, Box, Cylinder, Location, Mode, Pos,
                       RigidJoint, RotationLike, Solid, Vector, Wire)
from shapely.geometry import Polygon, box


@dataclass(frozen=True)
class Dovetail:
    neck: float = 6.0        # width at the joint face
    wide: float = 8.5        # width at the rail tip / channel roof
    depth: float = 2.2       # rail height / channel depth
    rail_len: float = 13.0   # rail length; the channel stops at +rail_len/2 + clear
    taper: float = 0.3       # total narrowing over rail_len
    root: float = 0.6        # rail root overlap into the handle

    @property
    def side_angle(self) -> float:
        """Side angle from vertical (radians)."""
        return math.atan((self.wide - self.neck) / 2 / self.depth)

    @property
    def k(self) -> float:
        return self.taper / self.rail_len


STANDARD = Dovetail()


def _loft(poly: Polygon, y0: float, y1: float, k: float, zsign: int) -> Solid:
    """Ruled loft of a (x, depth) section from y0 to y1; x scaled so the width shrinks by
    k mm per mm toward y1 (scale 1 at y1). z = zsign * depth."""
    pts = list(poly.exterior.coords)[:-1]
    width = poly.bounds[2] - poly.bounds[0]
    f0 = (width + k * (y1 - y0)) / width
    w0 = Wire.make_polygon([Vector(x * f0, y0, zsign * d) for x, d in pts], close=True)
    w1 = Wire.make_polygon([Vector(x, y1, zsign * d) for x, d in pts], close=True)
    return Solid.loft([w0, w1], ruled=True)


def _trapezoid(d: Dovetail, offset: float = 0.0) -> Polygon:
    """Rail section in (x, depth); `offset` > 0 grows it (perpendicular to every side)."""
    t = Polygon([(-d.neck / 2, 0), (d.neck / 2, 0), (d.wide / 2, d.depth), (-d.wide / 2, d.depth)])
    return t.buffer(offset, join_style=2) if offset else t


def rail(d: Dovetail = STANDARD, size_offset: float = 0.0) -> Solid:
    """The rail, hanging below z = 0. `size_offset` (per side, mm) is only for fit tests:
    negative makes it narrower, i.e. looser in a nominal channel."""
    dx = size_offset / math.cos(d.side_angle)
    sec = Polygon([(-d.neck / 2 - dx, -d.root), (d.neck / 2 + dx, -d.root), (d.neck / 2 + dx, 0),
                   (d.wide / 2 + dx, d.depth), (-d.wide / 2 - dx, d.depth), (-d.neck / 2 - dx, 0)])
    return _loft(sec, -d.rail_len / 2, d.rail_len / 2, d.k, -1)


def channel_cutter(clear: float, y_start: float = -40.0, d: Dovetail = STANDARD,
                   entry_chamfer: float = 0.4) -> Solid:
    """Subtract from a part whose joint face is z = 0 and whose centre is (0, 0).
    Runs from y_start (past the part's -Y edge) to the stop at +rail_len/2 + clear.
    `entry_chamfer`: 45° break on the channel edges at the joint face, which prints on the bed
    and otherwise narrows from elephant foot."""
    sec = _trapezoid(d, clear).union(box(-d.neck / 2 - clear, -0.5, d.neck / 2 + clear, 0.01))
    if entry_chamfer:
        a, e = d.neck / 2 + clear, entry_chamfer
        sec = sec.union(Polygon([(-a - e, -0.5), (a + e, -0.5), (a + e, 0), (a, e), (-a, e), (-a - e, 0)]))
    sec = sec.simplify(0.001)
    y1 = d.rail_len / 2 + clear
    return _loft(sec, y_start, y1, d.k, 1).moved(Pos(0, 0, -0.01))


def lead_in(radius: float, clear: float, min_wall: float = 1.2, d: Dovetail = STANDARD):
    """For a round part of `radius`: a block removing channel lips thinner than `min_wall`
    where they run out at the -Y edge. Returns None if not needed."""
    half = d.wide / 2 + clear + min_wall
    if radius <= half:
        return None
    y0 = math.sqrt(radius * radius - half * half)
    ln = radius - y0 + 1
    return Pos(0, -radius - 1 + ln / 2, (d.depth + 0.02) / 2 - 0.01) * Box(2 * half + 1, ln, d.depth + 0.02)


def min_plate_diameter(clear: float, min_wall: float = 1.6, d: Dovetail = STANDARD) -> float:
    """Smallest round plate that keeps `min_wall` beside the channel's stop end."""
    stop = d.rail_len / 2 + clear
    half = d.wide / 2 + clear + min_wall
    return 2 * math.hypot(stop, half)


# ---------------------------------------------------------------- build123d objects
JOINT = "dovetail"


class DovetailRail(BasePartObject):
    """The rail as a build123d object (algebra or builder mode). Origin and the
    ``"dovetail"`` RigidJoint sit at the joint face; the rail hangs below z = 0."""

    def __init__(self, d: Dovetail = STANDARD, size_offset: float = 0.0,
                 rotation: RotationLike = (0, 0, 0), align=None, mode: Mode = Mode.ADD):
        self.dovetail = d
        super().__init__(rail(d, size_offset), rotation, align, mode)
        RigidJoint(JOINT, self, Location())


class DovetailChannel(BasePartObject):
    """Channel cutter (default ``mode=Mode.SUBTRACT``). Place it at a part's joint face;
    the channel is cut upward (+Z) from there and opens toward -Y. The ``"dovetail"``
    joint faces -Z, so ``part.joints["dovetail"].attach(rail_part.joints["dovetail"])``
    seats a rail in it."""

    def __init__(self, clearance: float, y_start: float = -40.0, d: Dovetail = STANDARD,
                 entry_chamfer: float = 0.4,
                 rotation: RotationLike = (0, 0, 0), align=None, mode: Mode = Mode.SUBTRACT):
        self.dovetail = d
        super().__init__(channel_cutter(clearance, y_start, d, entry_chamfer), rotation, align, mode)


def channel_joint(part) -> RigidJoint:
    """Add the ``"dovetail"`` joint to a part whose channel was cut at its origin."""
    return RigidJoint(JOINT, part, Location((0, 0, 0), (0, 180, 0)))


# ---------------------------------------------------------------- fit tests
def _dots(n: int, z_face: float, y: float, down: bool) -> Solid:
    """n small recessed dots on a face at z_face (into the part: down=True cuts below)."""
    out = None
    for i in range(n):
        x = -1.5 * (n - 1) + 3 * i
        c = Pos(x, y, z_face - 0.4 if down else z_face + 0.4) * Cylinder(0.9, 0.81)
        out = c if out is None else out + c
    return out


def fit_channels(clears=(0.00, 0.03, 0.06, 0.09, 0.12), d: Dovetail = STANDARD):
    """Channel test blocks (print face-up) to try on an existing rail. 1..n dots."""
    parts = []
    for i, c in enumerate(clears):
        blk = Pos(0, 0, 2.5) * Box(18, 18, 5) - channel_cutter(c, -11, d)
        blk = blk - Pos(0, 6.5, 0) * _dots(i + 1, 5.0, 0, True)
        parts.append((f"channel_{i + 1}dot_{c:.2f}", blk))
    return parts


def fit_rails(channel_clear: float, clears=(0.10, 0.15, 0.20), d: Dovetail = STANDARD):
    """A channel block at `channel_clear` + rails sized for each effective clearance
    (print pad-down, rail up). 1..n dots on the pad's bottom."""
    parts = [("channel_block", Pos(0, 0, 2.5) * Box(16, 16, 5) - channel_cutter(channel_clear, -10, d))]
    for i, c in enumerate(clears):
        pad = Pos(0, 0, 1.5) * Box(14, 15, 3)
        piece = pad + rail(d, size_offset=channel_clear - c)
        piece = piece - Pos(0, -5.5, 0) * _dots(i + 1, 3.0, 0, True)
        piece = piece.rotate(Axis.X, 180)                 # pad down, rail up
        parts.append((f"rail_{i + 1}dot_{c:.2f}", piece))
    return parts

