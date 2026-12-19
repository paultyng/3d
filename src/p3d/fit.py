"""Generic fit-matrix coupons: print once per profile to fill `fits:` in the tolerances
file, so new parametric parts don't need their own test prints.

Each bar holds holes or slots stepping through per-side clearances (1..n dots = 1st..nth
value) plus nominal printed keys. Try each key, or real stock such as a magnet, in each
opening and record the clearance where it feels press / snug / slide / free / glue.
"""
import math

from build123d import Axis, Box, Cylinder, Pos, Rot, Solid, extrude, Polygon as BdPolygon, Plane


CLEARS = (0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30)
D = 8.0          # nominal key diameter (also suits 8 mm magnets)
PITCH = 13.0


def teardrop(d: float, length: float) -> Solid:
    """Horizontal hole along Y with a 45° teardrop point toward +Z (no support needed)."""
    r = d / 2
    k = r * math.sqrt(2)
    pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-225, 46, 5)]
    pts.append((0, k))
    prof = BdPolygon(*pts, align=None)
    return extrude(Plane.XZ * prof, length / 2, both=True)


def _bar(n: int, h: float) -> Solid:
    return Pos((n - 1) * PITCH / 2, 0, h / 2) * Box(n * PITCH, PITCH, h)


def vertical_holes(clears=CLEARS) -> Solid:
    n, h = len(clears), 5.0
    bar = _bar(n, h)
    for i, c in enumerate(clears):
        bar -= Pos(i * PITCH, 0, h / 2) * Cylinder(D / 2 + c, h + 1)
        bar -= Pos(i * PITCH, 0, 0) * _dots_top(i + 1, h)
    return bar


def horizontal_holes(clears=CLEARS) -> Solid:
    n, h = len(clears), D + 6.0
    bar = _bar(n, h)
    for i, c in enumerate(clears):
        bar -= Pos(i * PITCH, 0, h / 2) * teardrop(D + 2 * c, PITCH + 2)
    for i in range(n):
        bar -= Pos(i * PITCH, 0, 0) * _dots_top(i + 1, h)
    return bar


def _dots_top(n: int, h: float) -> Solid:
    out = None
    for j in range(n):
        x = -0.75 * (n - 1) + 1.5 * j
        dot = Pos(x, -PITCH / 2 + 1.0, h) * Cylinder(0.45, 0.8)
        out = dot if out is None else out + dot
    return out


def flat_slides(clears=CLEARS) -> Solid:
    """Open-ended square slots (along Y) for a printed square key."""
    n, h = len(clears), 5.0
    bar = _bar(n, h)
    for i, c in enumerate(clears):
        w = 6.0 + 2 * c
        bar -= Pos(i * PITCH, 0, h - (3.0 + c) / 2 + 0.01) * Box(w, PITCH + 2, 3.0 + c + 0.02)
        bar -= Pos(i * PITCH, 0, 0) * _dots_bottom(i + 1)
    return bar


def _dots_bottom(n: int) -> Solid:
    out = None
    for j in range(n):
        x = -0.75 * (n - 1) + 1.5 * j
        dot = Pos(x, -PITCH / 2 + 1.0, 0.3) * Cylinder(0.45, 0.62)
        out = dot if out is None else out + dot
    return out


def keys():
    """Nominal keys: a round pin (vertical holes), a round pin lying in a horizontal hole is
    best tested with the same pin, and a square bar for the slots. Print pins standing."""
    return [("key_pin_d8", Pos(0, 0, 10) * Cylinder(D / 2, 20)),
            ("key_bar_6x3", Pos(0, 0, 1.5) * Box(6.0, 30.0, 3.0))]


def fit_matrix(clears=CLEARS):
    return [("vertical_holes", vertical_holes(clears)),
            ("horizontal_holes", horizontal_holes(clears)),
            ("flat_slides", flat_slides(clears))] + keys()
