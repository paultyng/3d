# Component audit (2026-12)

What recurs across past projects and is worth a component. Values come from
the earlier project sessions; files for most of them live on the Windows
machine, not in this repo yet.

## Already here

| Component | Classes | Source project | Status |
|---|---|---|---|
| Dovetail joint (+ fit tests) | `DovetailRail`, `DovetailChannel` | pottery stamps | channel clearance under test (0.00–0.12) |
| Stamp slug | `StampSlug` | pottery stamps | done; matches the printed plates |
| Stamp handle | `StampHandle("knob" \| "classic" \| "thumb")` | pottery stamps | done; knob matches the printed one, top art optional (none by default) |
| Magnet polarity tool | `PolarityTool` | any project with magnets (trains, stamp case) | printed, floated with dry-fitted magnets; includes a string or water test for true north |

## Wooden-railway trains (Brio-compatible) — strongest candidate

Three vehicle types (light rail, locomotive/coach, metro car) were built on
two chassis that differ only in length: 92 mm and 82 mm (light rail half).
The 92 mm plates were byte-identical across three vehicles, so it is already a
component in practice.

Proposed `p3d.train` (`TrainChassis`, `Wheel`, `MagnetPocket`) parameters (last generated values,
**not yet test-printed**):

| Param | Value | Note |
|---|---|---|
| width `W` | 18.0 | |
| length | 92 / 82 | parameter |
| axle spacing `AXLE_X` | ±30.0 | shorter on 82 mm |
| axle height `AXLE_Z` | 5.0 | |
| axle hole | 3.6 teardrop | 3.3 was too tight (had to drill) |
| wheel | Ø16 × 4, bore 3.1 | bore tested via X-Y hole comp 0.1 |
| wheel inset `WHEEL_YC` | 13.0 | |
| keel `KEEL_Y` | 10.2 | hub gap 0.3 |
| magnet pocket | Ø8.3 × 2.3 at z 11 | for 8×2 mm magnets |
| coupler | barrel-only magnet nose, 45° fin | square nose bottomed out on ramps |
| body pegs | Ø4 × 4 at x ±15 | |
| dowels | r 1.0 | 1.75 mm filament offcuts |

Split into sub-components:

- `insert_pocket` (see below): magnet pockets, shared with the cup and the phone case.
- `axle_hole(d, teardrop=True)` and `wheel(d, t, bore)` — print-in-place-free
  axles on filament or wire.
- `filament_dowel_hole(r)` — alignment pins from 1.75 mm offcuts.
- `train_chassis(length, ...)` composing the above, plus the barrel coupler.

Tolerances to add to `tolerances/h2d-0.4-pla.yaml` once measured with
calipers: axle hole free-spin, wheel bore press-fit, magnet pocket press-fit,
dowel hole.

## From other projects (descriptions only, no files)

| Candidate | Uses | Decision |
|---|---|---|
| **Insert pocket** (magnets, rings, nuts) | train couplers (8×2 magnet, press-fit); a cup base (three 8×2 magnets glued flush, open pockets); a phone case (stick-on Qi2 ring sealed in at a print pause) | **Add** as `p3d.insert_pocket`. Variants: `press` (tight, open), `glue` (loose, flush, open), `embedded` (closed over at a pause). Includes a helper that returns the pause layer: the first layer above the pocket, snapped to the layer grid from the first-layer height. Prior art: build123d `Hole` covers the plain blind hole, so we wrap it to add clearances, an entry chamfer and the embedded cap. Tolerances `# untested` until a fit coupon is printed. |
| **Gridfinity bin** | two drawer projects (a 17×9-unit baseplate with 9 bins; an 8×7 grid under a lift-out tray) | **Meets the two-project rule.** Gridfinity is an open, widely implemented spec, so run the prior-art search first and expect to **use or wrap** an existing build123d/CadQuery implementation rather than write one. Only bin-specific options (labels, dividers, magnet-free bases to suit gridflock) belong here. |
| Drill template hooking over an edge | cup project | One-off for now. Revisit as a generic drill jig if another one comes up. |
| Lift-out tray rails | drawer project | One-off. |

## Plate rule (tooling, not geometry)

From the trains: one plate per vehicle for chassis + wheels; body halves on a
body plate; a part joins the body plate only if its colours match, otherwise it
gets its own plate to avoid filament swaps. Up to 5 filaments per print on the
H2D (4 AMS + external). Worth encoding in `p3d` plate layout and the planned
Bambu project export (filament slot per object).

## Not worth a component (one-offs)

- Overhead strap mount — waiting on measurements; revisit if a strap clip
  pattern repeats.
- Dollhouse roof beams, sword two-colour split, drawer organizers — no shared
  geometry. Drawer organizers might justify a parametric bin later if more
  drawers get done.
