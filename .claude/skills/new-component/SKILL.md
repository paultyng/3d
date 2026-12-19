---
name: new-component
description: Add or extract a reusable 3D-printing component in this repo. Use when creating a new part module, porting geometry from a project into p3d, or deciding whether something should be a component.
---

# New component

Follow AGENTS.md. Steps:

1. **Is it a component?** It must recur across at least two projects, or clearly will, and contain nothing personal. If not, stop and keep it in the project.
2. **Prior art search** (the AGENTS.md list): build123d built-ins, `bd_warehouse`, other build123d/CadQuery libraries on GitHub and PyPI, then BOSL2, MakerWorld and Printables for reference. Write down each candidate and its license.
3. **Decide** use, wrap or write. Tell the user the decision with the candidates before writing geometry, unless the answer is obvious.
4. **Implement** in `src/p3d/<name>.py`:
   - A `BasePartObject` subclass with `rotation`, `align` and `mode` (cutters default to `Mode.SUBTRACT`).
   - Plain `Solid` functions underneath.
   - Named `RigidJoint`s on mating faces.
   - Modelled in the use frame with the origin at the mating face.
   - Clearances as arguments, on the receiving side.
   - Export it from `src/p3d/__init__.py`.
5. **Fit test:** if the fit matters, add a `fit_*` generator (stepped clearances marked with dots) and a `p3d fit-*` command.
6. **Tolerances:** add keys to `tolerances/*.yaml`, marked `# untested` until printed and measured.
7. **Doc:** `docs/components/<name>.md`, covering spec, mating rules, print orientation, test status and **Prior art**.
8. **Tests:** in `tests/`, check validity, a single solid, a volume regression, and that joints mate without overlap.
9. **Verify:** run `uv run --group dev pytest` and `uv run p3d …`, then compare against any already-printed part (in mm).
10. **Audit:** update `docs/component-audit.md`.
