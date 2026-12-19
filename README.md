# print-components

Reusable, parametric 3D-printing components, a design system for printed parts.
Finished models live elsewhere; this repo holds the bits you build them from
(joints, slugs, handles, magnet cups, chassis...), the **measured tolerances** that
make them fit on a given printer, and the tooling to turn them into Bambu Studio files.

- **Components** are [build123d](https://github.com/gumyr/build123d) code (exact solids).
- **Outputs**: STEP (open in SolidCraft or any CAD) and 3MF (Bambu Studio / MakerWorld).
- **Tolerances** live in `tolerances/<printer>.yaml`, kept separate from geometry. A new
  printer or filament means rerunning the fit tests and changing a number, not the code.

## Layout

| Path | What |
|---|---|
| `components/<name>/` | one component: code + `README.md` spec |
| `tolerances/` | measured fits per printer + nozzle + material + process |
| `profiles/bambu-studio/` | exported Bambu Studio presets (JSON) |
| `tools/cli.py` | `p3d` build command |
| `build/` | generated STEP/3MF (gitignored; rebuild any time) |

## Use

```sh
uv run p3d slug --diameter 25                 # blank stamp slug
uv run p3d slug --svg art.svg --height 20     # stamp with a raised design (mirrored for you)
uv run p3d handle --style knob                # handle, printed top-down with the rail up
uv run p3d fit-channels                       # calibration pieces for the dovetail
```

Every command reads clearances from `--tolerances` (default `tolerances/h2d-0.4-pla.yaml`).

## Conventions

- Units are mm. +Z is print-up. +Y is "up" for artwork and orientation marks.
- Parts come out in print orientation, sitting on z = 0.
- Clearance goes on the receiving side (channel, hole, socket), so already-printed mating parts keep fitting.
- Every fit-critical component has a fit-test generator. Record the winning value, the date and the test used in the tolerances file.

## Calibrating a printer

1. `uv run p3d fit-channels` (and the other fit tests), then print them with the profile in `profiles/`.
2. Pick the piece that fits best and update `tolerances/<printer>.yaml`.
3. Rebuild.
