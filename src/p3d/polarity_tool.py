"""Magnet polarity tool: a double-ended wand that picks up disc magnets a known way round.

One magnet sits behind a thin skin at each tip, both with north toward +X, so the N tip shows
a north pole and the S tip a south pole. Hung from its centre hole the wand is a compass
needle, which identifies the poles before anything is glued (see docs/components/polarity_tool.md).

Frame: underside on z = 0, arrow along +X, origin mid-length. This is also the print orientation.
"""
from build123d import (Align, Axis, BasePartObject, Box, Cylinder, FontStyle, Location, Mode,
                       Polygon, Polyline, Pos, RigidJoint, RotationLike, Solid, Text,
                       ThreePointArc, chamfer, extrude, fillet, make_face)

REACH = 50.0            # middle to tip
THICK = 8.5             # handle thickness
NIB_H = 0.5             # seats a magnet slightly below its pocket rim
SLOT_EXTRA_T = 0.2      # slot length beyond the magnet thickness
MARK_DEPTH = 0.6
THREAD_D = 1.8


def _grip() -> Solid:
    # Pointed at N, square at S: the ends can be told apart by touch.
    outline = (ThreePointArc((-34, -6), (-6, -7.5), (22, -6))
               + Polyline((22, -6), (40, -2.5), (40, 2.5), (22, 6))
               + ThreePointArc((22, 6), (-6, 7.5), (-34, 6))
               + Polyline((-34, 6), (-34, -6)))
    face = make_face(outline)
    grip = extrude(fillet(face.vertices(), 2.0), THICK)
    grip = fillet(grip.faces().sort_by(Axis.Z)[-1].edges(), 1.5)
    return chamfer(grip.faces().sort_by(Axis.Z)[0].edges(), 0.5)


def polarity_tool(magnet_d: float = 6.0, magnet_t: float = 2.0, skin: float = 1.0,
                  magnet_clear: float = 0.15) -> Solid:
    """`skin`: plastic in front of each magnet (the nib adds NIB_H); thicker holds less."""
    neck_r = magnet_d / 2 + 1.0
    axis_z = neck_r - 0.3                                 # leaves a flat to print on
    face_x = REACH - NIB_H
    seat_x = face_x - skin
    slot_t = magnet_t + SLOT_EXTRA_T
    slot_w = magnet_d + 2 * magnet_clear
    x_cyl = dict(rotation=(0, 90, 0))

    body = _grip()
    for s in (1, -1):
        neck = Pos(s * (28 + face_x) / 2, 0, axis_z) * Cylinder(neck_r, face_x - 28, **x_cyl)
        neck &= Box(3 * REACH, 4 * neck_r, 4 * neck_r, align=(Align.CENTER, Align.CENTER, Align.MIN))
        nib = Pos(s * (REACH - NIB_H / 2 - 0.1), 0, axis_z) * Cylinder(0.45 * magnet_d, NIB_H + 0.2, **x_cyl)
        body += neck + nib
    for s in (1, -1):
        slot = Pos(s * (seat_x - slot_t / 2), 0, axis_z)
        up = (Align.CENTER, Align.CENTER, Align.MIN)
        body -= slot * Cylinder(slot_w / 2, slot_t, **x_cyl)
        body -= slot * Box(slot_t, slot_w, 2 * neck_r, align=up)
        body -= slot * Pos(0, 0, 0.2 * magnet_d) * Box(slot_t, 4 * neck_r, 2 * neck_r, align=up)

    marks = (Pos(-26, 0) * Text("S", 9, font_style=FontStyle.BOLD)
             + Pos(22, 0) * Text("N", 8, font_style=FontStyle.BOLD)
             + Polygon((-18, -1.3), (6, -1.3), (6, -3.8), (15, 0), (6, 3.8), (6, 1.3), (-18, 1.3), align=None))
    body -= Pos(0, 0, THICK - MARK_DEPTH) * extrude(marks, MARK_DEPTH + 1)
    # Through the centre of mass, so the wand hangs level.
    body -= Pos(body.center().X, 0, THICK / 2) * Cylinder(THREAD_D / 2, THICK + 1)
    return body.solid()


class PolarityTool(BasePartObject):
    """Joints "north" and "south" sit on the tips, with Z pointing out of the tool."""

    def __init__(self, magnet_d: float = 6.0, magnet_t: float = 2.0, skin: float = 1.0,
                 magnet_clear: float = 0.15,
                 rotation: RotationLike = (0, 0, 0), align=None, mode: Mode = Mode.ADD):
        super().__init__(polarity_tool(magnet_d, magnet_t, skin, magnet_clear), rotation, align, mode)
        axis_z = magnet_d / 2 + 0.7
        RigidJoint("north", self, Location((REACH, 0, axis_z), (0, 90, 0)))
        RigidJoint("south", self, Location((-REACH, 0, axis_z), (0, -90, 0)))
