"""Export helpers: print orientation, plate layout, STEP + 3MF."""
import pathlib

from build123d import Axis, Compound, Mesher, Pos, export_step


def on_bed(part):
    """Drop a part so it sits on z = 0."""
    return part.moved(Pos(0, 0, -part.bounding_box().min.Z))


def flipped(part):
    """Turn a part upside down (about X, keeping +Y) and sit it on z = 0."""
    return on_bed(part.rotate(Axis.X, 180))


def plate(parts, gap: float = 6.0):
    """Lay (label, part) pairs out in a row on z = 0; returns labelled parts."""
    placed, x = [], 0.0
    for label, p in parts:
        p = on_bed(p)
        bb = p.bounding_box()
        p = p.moved(Pos(x - bb.min.X, -bb.center().Y, 0))
        p.label = label
        placed.append(p)
        x += bb.size.X + gap
    return placed


def write(name: str, parts, out: pathlib.Path, gap: float = 6.0):
    """One STEP (for CAD / SolidCraft) and one 3MF (Bambu Studio), one object per part."""
    out.mkdir(parents=True, exist_ok=True)
    placed = plate(parts, gap)
    export_step(Compound(placed), str(out / f"{name}.step"))
    m = Mesher()
    for p in placed:
        m.add_shape(p, linear_deflection=0.01, angular_deflection=0.1)
    m.write(str(out / f"{name}.3mf"))
    for p in placed:
        print(f"  {p.label}: valid={p.is_valid} volume={p.volume:.1f} mm3 "
              f"size={tuple(round(v, 2) for v in p.bounding_box().size)}")
    print(f"wrote {out / name}.step / .3mf")
    return placed
