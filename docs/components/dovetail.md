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

- **Wall beside the channel's stop:** at least 1.6 mm, which sets the minimum round-plate size. See `min_plate_diameter()`; about 17.6 mm at 0.03 (stamps use 18 mm minimum).
- **Channel exit at the plate's edge:** the lips thin out where the channel leaves the plate, so `lead_in()` cuts away anything under 1.2 mm.
- **Print orientation:**
  - Handles print top-down with the rail up, so the sloped sides need no supports.
  - Plates print face-up, with the channel on the bed. Keep elephant-foot compensation on (0.15); the 0.4 mm entry chamfer on the channel edges also helps.

## Prior art (checked 2026-12-19)

| Source | What | Verdict |
|---|---|---|
| build123d 0.15 | no dovetail object | — |
| [bd_warehouse @ 27da3e2](https://github.com/gumyr/bd_warehouse/tree/27da3e2a1c9377f7731a4931f0e45a2f0751b9ed/src/bd_warehouse) | bearings, fasteners, threads, gears, flanges, pipes, sprockets, … ; no joiners | — |
| [BOSL2 `dovetail()` @ e3d3317](https://github.com/BelfrySCAD/BOSL2/blob/e3d33174a6c971cccd78fd3d7913c18387b89a43/joiners.scad#L565-L760) (OpenSCAD, BSD-2) | tapered male/female dovetail; slope/angle, `taper`/`back_width`, `chamfer`/`radius`, `entry_slot_length`; `$slop` applied to the female only, widening it *and* deepening it | **Same design as ours.** Not usable directly (OpenSCAD), so we keep our own. |
| Vendor guides ([Formlabs](https://formlabs.com/blog/how-to-3d-print-interlocking-joints/), [QIDI](https://qidi3d.com/blogs/news/how-to-3d-print-interlocking-parts-and-assemblies)) | 0.20–0.30 mm per side for an untapered sliding dovetail at 0.2 mm layers; slide parallel to the layer lines; clearance only on sliding faces | Our taper wedges the joint, so it needs less clearance (0.10–0.20 measured loose). Both of our parts already slide parallel to the layers. |

Tweaks taken from this:
- **Corner chamfer / entry chamfer option** (as BOSL2 has): softens the channel mouth and the rail edges. Already planned as the 0.4 mm entry chamfer.
- **Angle:** ours is ≈30° from vertical, much steeper than woodworking's 1:6 (≈9.5°, BOSL2's default). That's intentional: it gives more hold on a 2.2 mm-high joint, and the rail prints rail-up with no support. Keep it.
- Nothing worth vendoring.

## Fit status

At the measured 0.03 clearance, **small plates seat right but larger plates (about 30 mm and up) come off the printer tight.** A little sanding of the channel's sloped sides near the closed end fixes them: 220–320 grit on a thin stick, stroking along the channel, testing often. A size-dependent clearance is planned once the 40 mm test slugs are printed.
