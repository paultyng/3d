"""Carry case for stamp slugs and a handle: stamps stand on edge in uniform slots (so any
future stamp fits), the handle stands in its own bay, and a lift-off lid is held by four
8x2 mm magnets glued flush into the thickened end walls.

Frame: box floor on z = 0, length along X (slots are planes across X), width along Y.
Both parts come out in print orientation: box open side up; lid top down, lip up.
"""
from build123d import (Axis, BasePartObject, Box, Cylinder, Location, Mode, Pos, RigidJoint,
                       RotationLike, Solid, fillet)

from p3d.stamp_slug import PLATE_T, RELIEF

STAMP_T = PLATE_T + RELIEF   # 6.5 mm thick stamps
SLOT_PLAY = 0.5              # per side; stamps drop in loosely
RIB = 1.6                    # 4 lines
RIB_H = 16.0                 # rib height above the floor
GRIP_R = 10.0                # finger notch through the ribs (radius, centred on the rib tops)
WALL, FLOOR = 2.0, 2.0
END_WALL = 11.0              # thick ends carry the magnets
MAG_D, MAG_H = 8.0, 2.0
LID_T, LIP_H = 3.2, 3.0      # lid leaves 1.0 mm over the magnets
CORNER_R = 3.0


def _dims(slots, max_d, bay):
    slot_w = STAMP_T + 2 * SLOT_PLAY
    rack = slots * slot_w + (slots - 1) * RIB
    inner_l = rack + RIB + bay
    inner_w = max_d + 2.0
    inner_h = max_d + 1.0
    return slot_w, rack, inner_l, inner_w, inner_h


def case_box(slots: int = 16, max_d: float = 50.0, handle_d: float = 26.0,
             magnet_clear: float = 0.15) -> Solid:
    """`max_d`: largest stamp diameter; `handle_d`: handle diameter (it stands in the bay)."""
    bay = handle_d + 4.0
    slot_w, rack, L, W, H = _dims(slots, max_d, bay)
    ol, ow, oh = L + 2 * END_WALL, W + 2 * WALL, H + FLOOR
    body = Pos(0, 0, oh / 2) * Box(ol, ow, oh)
    body = fillet(body.edges().filter_by(Axis.Z), CORNER_R)
    x0 = -L / 2                                           # inner start (slot end)
    body -= Pos(0, 0, FLOOR + H / 2 + 0.01) * Box(L, W, H + 0.02)
    # ribs between slots, with a finger notch through them
    ribs = None
    for i in range(1, slots):
        x = x0 + i * slot_w + (i - 1) * RIB + RIB / 2
        r = Pos(x, 0, FLOOR + RIB_H / 2) * Box(RIB, W, RIB_H)
        ribs = r if ribs is None else ribs + r
    divider_x = x0 + rack + RIB / 2                       # full-height wall to the handle bay
    div_h = H - LIP_H - 0.5                               # stops short of the lid's lip
    ribs += Pos(divider_x, 0, FLOOR + div_h / 2) * Box(RIB, W, div_h)
    notch = Pos((x0 + x0 + rack) / 2, 0, FLOOR + RIB_H) * Cylinder(GRIP_R, rack, rotation=(0, 90, 0))
    body += ribs - notch
    # locating ring for the handle, which stands top-down in the bay
    bay_x = divider_x + RIB / 2 + bay / 2
    ring_r = handle_d / 2 + 0.75
    body += Pos(bay_x, 0, FLOOR + 1.5) * (Cylinder(ring_r + 1.2, 3.0) - Cylinder(ring_r, 3.1))
    # magnet pockets in the tops of the end walls
    for x in (-(L / 2 + END_WALL / 2), L / 2 + END_WALL / 2):
        for y in (-W / 4, W / 4):
            body -= Pos(x, y, oh - (MAG_H + 0.2) / 2 + 0.01) * Cylinder(MAG_D / 2 + magnet_clear, MAG_H + 0.2 + 0.02)
    return body


def case_lid(slots: int = 16, max_d: float = 50.0, handle_d: float = 26.0,
             magnet_clear: float = 0.15, lip_clear: float = 0.3) -> Solid:
    """Printed top down: flat top on the bed, lip and magnet pockets facing up."""
    bay = handle_d + 4.0
    _, _, L, W, _ = _dims(slots, max_d, bay)
    ol, ow = L + 2 * END_WALL, W + 2 * WALL
    lid = Pos(0, 0, LID_T / 2) * Box(ol, ow, LID_T)
    lid = fillet(lid.edges().filter_by(Axis.Z), CORNER_R)
    lw, ll = W - 2 * lip_clear, L - 2 * lip_clear
    lip = Pos(0, 0, LID_T + LIP_H / 2) * Box(ll, lw, LIP_H) - Pos(0, 0, LID_T + LIP_H / 2) * Box(ll - 3.2, lw - 3.2, LIP_H + 0.1)
    lid += lip
    for x in (-(L / 2 + END_WALL / 2), L / 2 + END_WALL / 2):
        for y in (-W / 4, W / 4):
            lid -= Pos(x, y, LID_T - (MAG_H + 0.2) / 2 + 0.01) * Cylinder(MAG_D / 2 + magnet_clear, MAG_H + 0.2 + 0.02)
    return lid


class StampCaseBox(BasePartObject):
    def __init__(self, slots: int = 16, max_d: float = 50.0, handle_d: float = 26.0,
                 magnet_clear: float = 0.15,
                 rotation: RotationLike = (0, 0, 0), align=None, mode: Mode = Mode.ADD):
        super().__init__(case_box(slots, max_d, handle_d, magnet_clear), rotation, align, mode)
        top = max_d + 1.0 + FLOOR
        RigidJoint("lid", self, Location((0, 0, top), (180, 0, 0)))


class StampCaseLid(BasePartObject):
    def __init__(self, slots: int = 16, max_d: float = 50.0, handle_d: float = 26.0,
                 magnet_clear: float = 0.15, lip_clear: float = 0.3,
                 rotation: RotationLike = (0, 0, 0), align=None, mode: Mode = Mode.ADD):
        super().__init__(case_lid(slots, max_d, handle_d, magnet_clear, lip_clear), rotation, align, mode)
        RigidJoint("lid", self, Location((0, 0, LID_T)))
