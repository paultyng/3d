"""Handles carrying the dovetail rail. Revolved profiles; the pad face is z = 0 with the
rail below it. An orientation groove runs up the side at +Y (matches the stamp's tick).
Optional top art (faces in XY, reading from above) is recessed into the top.

`handle()` returns the part in use orientation (rail down). `for_print()` flips it so the
top sits on the bed and the rail points up: the dovetail's sloped sides then print
without supports.
"""
from build123d import Axis, Box, Polyline, Pos, Solid, extrude, make_face, revolve

from components import dovetail as dt

# (radius, z) from the pad (z = 0) up
PROFILES = {
    # straight grip that flares to Ø26 so top art stays readable
    "knob": [(0, 0), (9.5, 0), (9.5, 2.5), (8.0, 5), (8.0, 20), (8.6, 26), (10.6, 32), (12.6, 37),
             (13.0, 38.6), (12.4, 40), (0, 40)],
    "classic": [(0, 0), (9.5, 0), (9.5, 2.5), (6.5, 9), (5.2, 17), (6.0, 24), (10.0, 34), (11.0, 40),
                (10.2, 45), (8.5, 47.5), (0, 47.5)],
    "thumb": [(0, 0), (9.0, 0), (9.0, 2.0), (6.0, 6.5), (6.0, 9.5), (11.5, 15.5), (11.5, 18), (0, 18)],
}
GROOVE = 0.8       # depth of the +Y orientation groove
ART_DEPTH = 0.6    # recess depth of top art


def _revolved(profile) -> Solid:
    face = make_face(Polyline(*[(r, 0, z) for r, z in profile], close=True))
    return revolve(face, Axis.Z, 360)


def handle(style: str = "knob", top_art=None) -> Solid:
    prof = PROFILES[style]
    top = prof[-1][1]
    body = _revolved(prof) + dt.rail()
    inner = _revolved([(max(r - GROOVE, 0), z) for r, z in prof])
    slab = Pos(0, 15, 0.5 + top * 0.55 / 2) * Box(1.2, 30, top * 0.55)
    body = body - (slab - inner)
    if top_art is not None:
        body = body - extrude(top_art.moved(Pos(0, 0, top - ART_DEPTH)), 2.0)
    return body


def for_print(part: Solid) -> Solid:
    """Flip a handle top-down (rail up) and sit it on z = 0."""
    p = part.rotate(Axis.X, 180)
    return p.moved(Pos(0, 0, -p.bounding_box().min.Z))
