"""Round stamp plate with a dovetail channel in the back, optionally with a raised design.

Print face-up: back (with the channel) on the bed, design on top. The design is given as
it should READ in the clay; it is mirrored here so the impression comes out right.
A small tick on the plate edge marks +Y (the top of the design), matching the groove on
the handle.
"""
import math

from build123d import (BasePartObject, Box, Compound, Cylinder, Face, Mode, Plane, Pos,
                       RotationLike, Solid, extrude, import_svg, mirror)

from p3d import dovetail as dt

PLATE_T = 5.0      # plate thickness
RELIEF = 1.5       # design height above the plate
DRAFT = 8.0        # degrees of draft on the design's sides (releases from clay)
MARGIN = 1.6       # plate rim beyond the design
MIN_WALL = 1.2     # thinnest wall left beside the channel (3 lines at 0.4 mm)
# Standard blank sizes (plate diameter, mm). 18 is the smallest that keeps the channel walls
# printable; the case's slots take up to 50.
SIZES = {"xs": 18.0, "s": 20.0, "m": 25.0, "l": 30.0, "xl": 40.0}


def design_from_svg(path: str, height: float | None = None, width: float | None = None):
    """Faces from an SVG (filled shapes), centred on the origin, optionally scaled to a height
    or width in mm. Line art must be converted to filled outlines (stroke to path) first."""
    shapes = import_svg(path)
    faces = [f for s in shapes for f in (s.faces() if hasattr(s, "faces") else [s]) if isinstance(f, Face)]
    comp = Compound(faces)
    bb = comp.bounding_box()
    s = height / bb.size.Y if height else (width / bb.size.X if width else 1.0)
    if s != 1.0:
        comp = comp.scale(s)
    c = comp.bounding_box().center()
    comp = comp.translate((-c.X, -c.Y, -c.Z))       # geometry transform: centre on the origin
    return comp


def plate(design=None, clear: float = 0.03, diameter: float | None = None,
          relief: float = RELIEF, draft: float = DRAFT, mirror_design: bool = True) -> Solid:
    """Stamp plate. `design`: Face/Compound of faces in the XY plane, reading correctly.
    `diameter`: plate size; default fits the design plus MARGIN (and never below the
    minimum that keeps the channel walls printable)."""
    d_min = math.ceil(dt.min_plate_diameter(clear) * 10) / 10
    if diameter is None:
        if design is None:
            diameter = 25.0
        else:
            far = max(math.hypot(v.X, v.Y) for v in design.vertices())
            diameter = 2 * (far + MARGIN)
    r = max(diameter, d_min) / 2

    body = Pos(0, 0, PLATE_T / 2) * Cylinder(r, PLATE_T)
    body = body - dt.channel_cutter(clear, -r - 2)
    li = dt.lead_in(r, clear, MIN_WALL)
    if li is not None:
        body = body - li
    body = body - Pos(0, r - 0.2, PLATE_T - 0.6) * Box(1.0, 1.2, 1.2)      # +Y orientation tick

    if design is not None:
        art = mirror(design, Plane.YZ) if mirror_design else design
        raised = extrude(art.moved(Pos(0, 0, PLATE_T)), relief, taper=draft)
        body = body + raised
    return body


class StampSlug(BasePartObject):
    """Stamp plate as a build123d object. Origin at the centre of the back (channel) face,
    design toward +Z; carries the ``"dovetail"`` joint for a :class:`p3d.stamp_handle.StampHandle`."""

    def __init__(self, design=None, clearance: float = 0.03, diameter: float | None = None,
                 relief: float = RELIEF, draft: float = DRAFT, mirror_design: bool = True,
                 rotation: RotationLike = (0, 0, 0), align=None, mode: Mode = Mode.ADD):
        super().__init__(plate(design, clearance, diameter, relief, draft, mirror_design),
                         rotation, align, mode)
        dt.channel_joint(self)
