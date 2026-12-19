# AGENTS.md

Guidelines for humans and agents working in this repo.

## Scope

- **Components only**: reusable, parametric parts (joints, slugs, handles, magnet pockets, chassis, …), the tolerances that make them fit, and the tooling to produce printable files.
- **No personal content.** No kids' drawings, family art, monograms, photos, names, or finished one-off models. Those live in private project folders that *import* from here. If a component needs art to demo, use a generic shape.
- A part becomes a component when it **recurs** across at least two projects or is clearly going to. Don't force one-offs in. See `docs/component-audit.md`.

## Before adding a component: check prior art

Don't rebuild what already exists in good enough parametric form. Before writing geometry:

1. **build123d itself:** `Hole`, `CounterBoreHole`, `CounterSinkHole`, `Text`, joints, `offset`/`fillet`/`chamfer`, sketches.
2. **`bd_warehouse`** (build123d's parts library): fasteners, threads, gears, bearings, pipes, flanges, OpenBuilds parts.
3. **Other build123d / CadQuery libraries:** search GitHub and PyPI for `build123d <thing>` and `cadquery <thing>` (e.g. `cq_warehouse`). CadQuery code ports easily.
4. **Reference designs:** BOSL2 (OpenSCAD) for parametric ideas, and MakerWorld or Printables for print-proven designs. Check the license before porting anything.

Then decide, in this order:
- **Use it:** depend on it, and only add our tolerances (a thin wrapper or just YAML values).
- **Wrap it:** subclass or compose it when it needs print-specific changes (clearances, teardrops, lead-ins).
- **Write our own:** only when nothing fits or it can't be tuned for printing.

### References and vendoring

- **GitHub/GitLab:** always link with a **permalink at a commit SHA** (`.../blob/<sha>/path#L10-L40`), never a branch. Dependencies are pinned: a version from PyPI, or a git dependency pinned to `rev = "<sha>"`. `uv.lock` is committed.
- **Pull important things into the repo** under `vendor/<source>/<name>/`, even when they're on GitHub. "Important" means we build on it, port from it, or its loss would hurt. That covers MakerWorld, Printables, Thingiverse, blogs and forum posts, which have no history and can vanish or change silently: always pull the files (STEP/3MF/STL/SCAD/code), the license text, and the page's description or notes.
- Every vendored folder has a `SOURCE.md` with: URL (permalink), author, license, date retrieved, version, commit or model ID, the sha256 of each file, and what we changed.
- **This repo is public.** Commit vendored files only if the license allows redistribution (MIT/BSD/Apache, CC-BY, CC-BY-SA, CC0, …). For NC/ND, the "Standard Digital File License", or no license: commit only `SOURCE.md` (link, hashes, notes) and keep the files in the gitignored `vendor/_private/`.
- Large binaries (> ~10 MB): ask before committing; prefer STEP over meshes, and use Git LFS if needed.

Record the search and the decision in a **Prior art** section of `docs/components/<name>.md`: what was checked, what was used, and why not the rest. The `new-component` skill walks through this.

## Layout

| Path | What |
|---|---|
| `src/p3d/<name>.py` | one component module (build123d) |
| `docs/components/<name>.md` | spec: dimensions, mating rules, print orientation, test status |
| `src/p3d/export.py` | print orientation, plate layout, STEP + 3MF writing |
| `src/p3d/tolerances.py` | loads the tolerances YAML |
| `tests/` | pytest: validity, single solid, volume regressions, joints |
| `tolerances/<printer>-<nozzle>-<material>.yaml` | measured clearances + slicer settings they were measured with |
| `profiles/bambu-studio/` | exported Bambu Studio presets (JSON) |
| `src/p3d/cli.py` | `p3d` CLI: builds parts and fit tests to `build/` |
| `docs/` | audits, notes |
| `vendor/<source>/<name>/` | pulled-in upstream files + `SOURCE.md` (provenance, license, hashes) |
| `build/` | generated output, gitignored |

## build123d conventions (stay close to upstream)

This is a normal build123d library, in the style of `bd_warehouse`, so components mix with anyone's build123d code:

- A public part is a **`BasePartObject` subclass** (`DovetailRail`, `StampSlug`, …). It takes `rotation`, `align` and `mode` and works in both algebra mode (`part - DovetailChannel(0.15)`) and builder mode (`with BuildPart(): …`). Cutters default to `mode=Mode.SUBTRACT`.
- Lower-level functions returning `Solid` (`rail()`, `channel_cutter()`) sit alongside for direct use.
- Mating parts carry **named `RigidJoint`s** (e.g. `"dovetail"`), so assemblies use `a.joints["dovetail"].attach(b.joints["dovetail"])`.
- Use current build123d APIs (e.g. `Solid.loft`, `Joint.attach`), not deprecated ones. Treat deprecation warnings as bugs.
- Library code does no I/O. Clearances are arguments; only the CLI reads tolerances YAML.
- View with `ocp_vscode` (`uv sync --extra view`). STEP is the hand-off to other CAD.

## Geometry conventions

- Units mm. +Z is print-up. +Y is "up" for art and orientation marks.
- Parts are modelled in their **use frame**, with the origin at the mating face. Print orientation is an export concern (`p3d.export.flipped` / `on_bed`). Each component's doc says which way it prints.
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

- Python ≥ 3.12, `uv`. Run `uv run --group dev pytest` and `uv run p3d …` to regenerate; check watertightness and dimensions numerically (section widths, volumes) before handing over files.
- Compare against previously printed parts when changing a component; state any difference in mm.
- Branch per change; no PRs unless asked.
