# Stamp case

A carry box for stamp slugs and a handle, with a lift-off lid held by magnets. Classes: `StampCaseBox` and `StampCaseLid`, joined by a `"lid"` joint. Build it with `p3d case [--slots 16] [--max-d 50]`.

- **Slots:** uniform and standard (stamp thickness 6.5 + 0.5 play per side), so any stamp up to `max_d` fits, including future ones. Ribs are 16 mm tall with a finger notch through the middle, so even small stamps can be pinched out.
- **Handle bay:** at one end, behind a divider. The handle stands top-down in a locating ring.
- **Lid:** registered by a 3 mm lip. Four 8×2 mm magnets are glued flush into the thickened end walls, with four matching ones in the lid. Glue them so each lid magnet **attracts** the box magnet below it: mark the facing pole of each box magnet before gluing its partner.
- **Fits** (from the tolerances file): magnet pockets use `vertical_hole/glue`, and the lid lip uses `flat_slide/free`. Both are unmeasured so far, so the defaults are 0.15 and 0.3.
- **Print orientation:** the box prints open side up and the lid prints top down; both come out of `p3d case` that way. No supports.
- **Size** with 16 slots: 198 × 56 × 53 mm, plus the 3.2 mm lid.

## Prior art (checked 2026-12-19)

Magnetic-lid boxes and parametric coin/disc racks are common on MakerWorld and Printables, but none are sized for 6.5 mm stamp slugs with a handle bay. The geometry is simple boxes, so we wrote our own. Nothing vendored.
