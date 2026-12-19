# AGENTS.md

Guidelines for humans and agents working in this repo.

## Scope

- **Components only**: reusable, parametric parts (joints, slugs, handles, magnet pockets, chassis, …), the tolerances that make them fit, and the tooling to produce printable files.
- **No personal content.** No kids' drawings, family art, monograms, photos, names, or finished one-off models. Those live in private project folders that *import* from here. If a component needs art to demo, use a generic shape.
- A part becomes a component when it **recurs** across at least two projects or is clearly going to. Don't force one-offs in. See `docs/component-audit.md`.

## Layout

| Path | What |
|---|---|
| `components/<name>/__init__.py` | build123d code, pure functions returning solids |
| `components/<name>/README.md` | spec: dimensions, mating rules, print orientation, test status |
| `tolerances/<printer>-<nozzle>-<material>.yaml` | measured clearances + slicer settings they were measured with |
| `profiles/bambu-studio/` | exported Bambu Studio presets (JSON) |
| `tools/cli.py` | `p3d` CLI: builds parts and fit tests to `build/` |
| `docs/` | audits, notes |
| `build/` | generated output, gitignored |

## Geometry conventions

- Units mm. +Z is print-up. +Y is "up" for art and orientation marks.
- Functions return parts **in print orientation, sitting on z = 0** (or provide `for_print()`).
- **Clearance lives on the receiving side** (channel, hole, socket). The male part is always nominal, so already-printed parts keep fitting after retuning.
- Clearances are never hard-coded in geometry: pass them in, read defaults from the tolerances YAML.
- Respect the nozzle: walls ≥ 3 line widths where load-bearing (`MIN_WALL`), features ≥ 1 line width, no slivers at edges (add lead-ins/notches instead).
- Holes printed horizontally use a teardrop. Add a small entry chamfer on sliding fits.
- Every part must be a **single watertight solid**; check before shipping.

## Fit loop (calibrate → print → measure → update)

1. Every fit-critical component has a fit-test generator (`p3d fit-*`): small coupons stepping the clearance, marked with dots (1 dot = first value).
2. Print with the exact profile recorded in the tolerances file.
3. Pick the winner. Record value, date, and which test in the YAML with a comment, including what was too tight or loose.
4. Rebuild. Only tune the receiving side; don't make the user reprint the mating part.
5. Unmeasured values are marked `# untested` and say what to measure (calipers preferred).

## Outputs

- **STEP** for CAD (SolidCraft opens it for live iteration and rendering).
- **3MF** for Bambu Studio / MakerWorld. Goal: project 3MFs with printer/process/filament presets baked in via the Bambu Studio CLI (`p3d project`, planned), so files never need hand re-saving.
- Default print setup: H2D, 0.4 mm nozzle, PLA, 0.12 mm Fine, elephant foot comp 0.15, X-Y hole/contour comp 0, ironing off.

## Plates and colours

- Split plates by function: one chassis/mechanical plate per assembly; bodies on a body plate.
- A part joins a plate only if its colours match; otherwise give it its own plate to avoid filament swaps.
- Up to 5 filaments per print (4 AMS + external spool).
- Keep within the H2D bed (300 × 320 mm per nozzle area); leave ~6 mm between parts.
- Name objects in the 3MF meaningfully; coupons carry dot marks.

## Workflow for changes

- Python ≥ 3.12, `uv`. Run `uv run p3d …` to regenerate; check watertightness and dimensions numerically (section widths, volumes) before handing over files.
- Compare against previously printed parts when changing a component; state any difference in mm.
- Branch per change; no PRs unless asked.
