"""p3d: build components to STEP (for CAD / SolidCraft) and 3MF (for Bambu Studio).

  p3d slug     [--diameter 25] [--svg art.svg --height 20]
  p3d handle   [--style knob] [--top-svg art.svg --top-height 10]
  p3d rail | cutter
  p3d polarity-tool [--magnet-d 6] [--magnet-t 2] [--skin 1]
  p3d fit-channels [--clears 0,0.03,0.06,0.09,0.12]
  p3d fit-rails    [--clears 0.10,0.15,0.20]
  p3d fit-matrix   generic fit coupons, once per print profile
  p3d profile-lock record Bambu preset hashes for the tolerances file

Clearances come from --tolerances (default tolerances/h2d-0.4-pla-0.12fine.yaml). Outputs go to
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
    s.add_argument("--size", choices=sorted(ss.SIZES, key=ss.SIZES.get), help="standard blank size")
    sl = sub.add_parser("slugs", help="one plate of standard blank slugs")
    sl.add_argument("--sizes", default="xs,s,m,l,xl")
    h = sub.add_parser("handle"); h.add_argument("--style", default="knob", choices=sorted(sh.PROFILES))
    h.add_argument("--top-svg"); h.add_argument("--top-height", type=float, default=10)
    sub.add_parser("rail"); sub.add_parser("cutter")
    fc = sub.add_parser("fit-channels"); fc.add_argument("--clears", default="0,0.03,0.06,0.09,0.12")
    fr = sub.add_parser("fit-rails"); fr.add_argument("--clears", default="0.10,0.15,0.20")
    cs = sub.add_parser("case", help="carry case for stamps + handle (magnet lid)")
    cs.add_argument("--slots", type=int, default=16); cs.add_argument("--max-d", type=float, default=50.0)
    pt = sub.add_parser("polarity-tool", help="double-ended N/S magnet wand")
    pt.add_argument("--magnet-d", type=float, default=6.0); pt.add_argument("--magnet-t", type=float, default=2.0)
    pt.add_argument("--skin", type=float, default=1.0, help="plastic over the magnets; thicker holds less")
    fm = sub.add_parser("fit-matrix", help="generic fit coupons: measure once per profile")
    fm.add_argument("--clears", default="0,0.05,0.10,0.15,0.20,0.25,0.30")
    sub.add_parser("profile-lock", help="record hashes of profiles/bambu-studio/*.json in the tolerances file")
    a = ap.parse_args(argv)

    if a.cmd == "profile-lock":
        for k, v in tolerances.lock(a.tolerances).items():
            print(f"  {k}: {v[:12]}")
        return
    fits = tolerances.load(a.tolerances)
    clear = fits.component("dovetail.channel", default=0.03)
    out = pathlib.Path(a.out)
    clears = lambda s: [float(v) for v in s.split(",")]

    if a.cmd == "slug":
        art = ss.design_from_svg(a.svg, height=a.height) if a.svg else None
        p = ss.StampSlug(art, clearance=clear, diameter=a.diameter or (ss.SIZES[a.size] if a.size else None))
        d = round(p.bounding_box().size.X)
        _write(f"stamp_slug_{d}mm" + ("" if a.svg else "_blank"), [("stamp", p)], out)
    elif a.cmd == "slugs":
        names = a.sizes.split(",")
        _write("stamp_slugs", [(f"slug_{n}_{ss.SIZES[n]:g}mm", ss.StampSlug(clearance=clear, diameter=ss.SIZES[n]))
                               for n in names], out)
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
    elif a.cmd == "case":
        from p3d import stamp_case as sc
        mag = fits.clear("vertical_hole", "glue", default=0.15)
        lip = fits.clear("flat_slide", "free", default=0.3)
        _write(f"stamp_case_{a.slots}", [("box", sc.StampCaseBox(a.slots, a.max_d, magnet_clear=mag)),
                                          ("lid", sc.StampCaseLid(a.slots, a.max_d, magnet_clear=mag, lip_clear=lip))], out)
    elif a.cmd == "polarity-tool":
        from p3d.polarity_tool import PolarityTool
        mag = fits.clear("vertical_hole", "glue", default=0.15)
        _write("polarity_tool", [("polarity_tool", PolarityTool(a.magnet_d, a.magnet_t, a.skin, mag))], out)
    elif a.cmd == "fit-matrix":
        from p3d.fit import fit_matrix
        _write("fit_matrix", fit_matrix(clears(a.clears)), out)


if __name__ == "__main__":
    main()
