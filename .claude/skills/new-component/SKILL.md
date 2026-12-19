---
name: new-component
description: Add or extract a reusable 3D-printing component in this repo. Use when creating a new part module, porting geometry from a project into p3d, or deciding whether something should be a component.
---

# New component

Follow AGENTS.md. Steps:

1. **Is it a component?** It must recur across at least two projects, or clearly will, and contain nothing personal. If not, stop and keep it in the project.
2. **Prior art search** (the AGENTS.md list): build123d built-ins, `bd_warehouse`, other build123d/CadQuery libraries on GitHub and PyPI, then BOSL2, MakerWorld and Printables for reference. Write down each candidate and its license.
3. **Pin and pull:** link GitHub sources by commit-SHA permalink. Vendor anything important into `vendor/<source>/<name>/` with a `SOURCE.md` (URL, author, license, date, version/ID, sha256s, changes). Always pull from MakerWorld, Printables and other non-versioned sites. Check that the license allows redistribution; if it doesn't, commit only `SOURCE.md` and put the files in `vendor/_private/`.
4. **Decide** use, wrap or write. Tell the user the decision with the candidates before writing geometry, unless the answer is obvious.
5. **Implement** in `src/p3d/<name>.py`:
   - A `BasePartObject` subclass with `rotation`, `align` and `mode` (cutters default to `Mode.SUBTRACT`).
   - Plain `Solid` functions underneath.
   - Named `RigidJoint`s on mating faces.
   - Modelled in the use frame with the origin at the mating face.
   - Clearances as arguments, on the receiving side.
   - Export it from `src/p3d/__init__.py`.
6. **Fits:** express every fit as a class (`fits.clear(orientation, fit)`) so the part prints right using the existing measurements. Add a component-specific fit test and a `components:` entry only when no class describes the fit (tapers, snaps, flexures), and record which class it is closest to.
7. **Tolerances:** don't invent numbers. Anything unmeasured stays `null`, with a documented default.
8. **Doc:** `docs/components/<name>.md`, covering spec, mating rules, print orientation, test status and **Prior art**.
9. **Tests:** in `tests/`, check validity, a single solid, a volume regression, and that joints mate without overlap.
10. **Verify:** run `uv run --group dev pytest` and `uv run p3d …`, then compare against any already-printed part (in mm).
11. **Audit:** update `docs/component-audit.md`.
