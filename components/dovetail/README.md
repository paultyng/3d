# Dovetail slide joint

A tapered dovetail rail under a handle slides into a channel in the back of a part, entering from the part's -Y edge and stopping at +Y. Used for interchangeable stamps: one handle, many plates.

## Geometry (`Dovetail` defaults)

| | mm |
|---|---|
| Neck (width at joint face) | 6.0 |
| Wide (width at rail tip) | 8.5 |
| Depth | 2.2 (sides ~30° from vertical) |
| Rail length | 13.0, centred |
| Taper | 0.3 narrower toward +Y over the rail length, so it wedges snug at the stop |
| Root | the rail overlaps 0.6 into the handle |

## Frame

- The joint face is z = 0. The rail hangs below it; the channel is cut upward into the part.
- The channel stops at y = +rail_len/2 + clear from the part's centre.
- Orientation marks go at +Y: a tick on the part's edge, a groove up the handle's side.

## Clearance

- `tolerances/*.yaml` → `dovetail.channel_clear`, per side, cut into the **channel only**.
- The rail is always nominal, so a handle printed once fits every channel.
- Calibrate with `p3d fit-channels`: blocks at several clearances to try on a real handle.

## Printability (0.4 mm nozzle)

- **Wall beside the channel's stop:** at least 1.6 mm, which sets the minimum round-plate size. See `min_plate_diameter()`; about 18 mm at 0.15.
- **Channel exit at the plate's edge:** the lips thin out where the channel leaves the plate, so `lead_in()` cuts away anything under 1.2 mm.
- **Print orientation:**
  - Handles print top-down with the rail up, so the sloped sides need no supports.
  - Plates print face-up, with the channel on the bed. Keep elephant-foot compensation on (0.15) or the channel mouth narrows.
