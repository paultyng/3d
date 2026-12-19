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

from p3d import dovetail as dt
from p3d import stamp_handle as sh
from p3d import stamp_slug as ss
from p3d import tolerances
from p3d.export import flipped, write as _write

def main(argv=None):
    ap = argparse.ArgumentParser(prog="p3d")
    ap.add_argument("--tolerances", default=str(tolerances.DEFAULT))
    ap.add_argument("--out", default=str(tolerances.ROOT / "build"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("slug"); s.add_argument("--diameter", type=float); s.add_argument("--svg"); s.add_argument("--height", type=float)
    h = sub.add_parser("handle"); h.add_argument("--style", default="knob", choices=sorted(sh.PROFILES))
    h.add_argument("--top-svg"); h.add_argument("--top-height", type=float, default=10)
    sub.add_parser("rail"); sub.add_parser("cutter")
    fc = sub.add_parser("fit-channels"); fc.add_argument("--clears", default="0,0.03,0.06,0.09,0.12")
    fr = sub.add_parser("fit-rails"); fr.add_argument("--clears", default="0.10,0.15,0.20")
    a = ap.parse_args(argv)

    tol = tolerances.load(a.tolerances)
    clear = float(tol["dovetail"]["channel_clear"])
    out = pathlib.Path(a.out)
    clears = lambda s: [float(v) for v in s.split(",")]

    if a.cmd == "slug":
        art = ss.design_from_svg(a.svg, height=a.height) if a.svg else None
        p = ss.StampSlug(art, clearance=clear, diameter=a.diameter)
        d = round(p.bounding_box().size.X)
        _write(f"stamp_slug_{d}mm" + ("" if a.svg else "_blank"), [("stamp", p)], out)
    elif a.cmd == "handle":
        art = ss.design_from_svg(a.top_svg, height=a.top_height) if a.top_svg else None
        _write(f"handle_{a.style}", [(a.style, flipped(sh.StampHandle(a.style, art)))], out)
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
