"""p3d: build components to STEP (for CAD / SolidCraft) and 3MF (for Bambu Studio).

  p3d slug     [--diameter 25] [--svg art.svg --height 20]
  p3d handle   [--style knob] [--top-svg art.svg --top-height 10]
  p3d rail | cutter
  p3d fit-channels [--clears 0,0.03,0.06,0.09,0.12]
  p3d fit-rails    [--clears 0.10,0.15,0.20]

Clearances come from --tolerances (default tolerances/h2d-0.4-pla.yaml). Outputs go to
build/<name>.step and build/<name>.3mf, every part dropped onto z = 0.
"""
import argparse
import pathlib

import yaml
from build123d import Mesher, Pos, export_step, Compound

from components import dovetail as dt
from components import stamp_handle as sh
from components import stamp_slug as ss

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _on_bed(part):
    return part.moved(Pos(0, 0, -part.bounding_box().min.Z))


def _write(name: str, parts, out: pathlib.Path):
    """parts: list of (label, solid). Laid out in a row; one STEP + one 3MF (one object each)."""
    out.mkdir(parents=True, exist_ok=True)
    placed, x = [], 0.0
    for label, p in parts:
        p = _on_bed(p)
        bb = p.bounding_box()
        p = p.moved(Pos(x - bb.min.X, -bb.center().Y, 0))
        p.label = label
        placed.append(p)
        x += bb.size.X + 6
    export_step(Compound(placed), str(out / f"{name}.step"))
    m = Mesher()
    for p in placed:
        m.add_shape(p, linear_deflection=0.01, angular_deflection=0.1)
    m.write(str(out / f"{name}.3mf"))
    for p in placed:
        print(f"  {p.label}: valid={p.is_valid} volume={p.volume:.1f} mm3 size={tuple(round(v, 2) for v in p.bounding_box().size)}")
    print(f"wrote {out / name}.step / .3mf")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="p3d")
    ap.add_argument("--tolerances", default=str(ROOT / "tolerances" / "h2d-0.4-pla.yaml"))
    ap.add_argument("--out", default=str(ROOT / "build"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("slug"); s.add_argument("--diameter", type=float); s.add_argument("--svg"); s.add_argument("--height", type=float)
    h = sub.add_parser("handle"); h.add_argument("--style", default="knob", choices=sorted(sh.PROFILES))
    h.add_argument("--top-svg"); h.add_argument("--top-height", type=float, default=10)
    sub.add_parser("rail"); sub.add_parser("cutter")
    fc = sub.add_parser("fit-channels"); fc.add_argument("--clears", default="0,0.03,0.06,0.09,0.12")
    fr = sub.add_parser("fit-rails"); fr.add_argument("--clears", default="0.10,0.15,0.20")
    a = ap.parse_args(argv)

    tol = yaml.safe_load(open(a.tolerances))
    clear = float(tol["dovetail"]["channel_clear"])
    out = pathlib.Path(a.out)
    clears = lambda s: [float(v) for v in s.split(",")]

    if a.cmd == "slug":
        art = ss.design_from_svg(a.svg, height=a.height) if a.svg else None
        p = ss.plate(art, clear=clear, diameter=a.diameter)
        d = round(p.bounding_box().size.X)
        _write(f"stamp_slug_{d}mm" + ("" if a.svg else "_blank"), [("stamp", p)], out)
    elif a.cmd == "handle":
        art = ss.design_from_svg(a.top_svg, height=a.top_height) if a.top_svg else None
        _write(f"handle_{a.style}", [(a.style, sh.for_print(sh.handle(a.style, art)))], out)
    elif a.cmd == "rail":
        _write("dovetail_rail", [("rail", dt.rail())], out)
    elif a.cmd == "cutter":
        _write("dovetail_channel_cutter", [("cutter", dt.channel_cutter(clear))], out)
    elif a.cmd == "fit-channels":
        _write("fit_channels", dt.fit_channels(clears(a.clears)), out)
    elif a.cmd == "fit-rails":
        _write("fit_rails", dt.fit_rails(clear, clears(a.clears)), out)


if __name__ == "__main__":
    main()
