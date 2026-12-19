"""Measured fits for a print profile (``tolerances/*.yaml``).

Measure once per Bambu profile, then every parametric part reuses the numbers:

    fits = tolerances.load()
    fits.clear("vertical_hole", "press")             # e.g. a magnet pocket
    fits.component("dovetail.channel", 0.15)          # component-specific value
"""
import hashlib
import pathlib
import warnings

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "tolerances" / "h2d-0.4-pla-0.12fine.yaml"
PROFILES = ROOT / "profiles" / "bambu-studio"
ORIENTATIONS = ("vertical_hole", "horizontal_hole", "flat_slide")
CLASSES = ("press", "snug", "slide", "free", "glue")


class Fits:
    def __init__(self, data: dict, path: pathlib.Path):
        self.data, self.path = data, path

    def clear(self, orientation: str, fit: str, default: float | None = None) -> float:
        """Per-side clearance for a fit class; warns and uses `default` if unmeasured."""
        if orientation not in ORIENTATIONS or fit not in CLASSES:
            raise KeyError(f"unknown fit {orientation}/{fit}")
        v = (self.data.get("fits") or {}).get(orientation, {}).get(fit)
        if v is None:
            if default is None:
                raise LookupError(f"{orientation}/{fit} not measured in {self.path.name}; run `p3d fit-matrix`")
            warnings.warn(f"{orientation}/{fit} unmeasured in {self.path.name}; using default {default}")
            return default
        return float(v)

    def component(self, key: str, default: float | None = None) -> float:
        """A component-specific value, falling back to its fit class, then `default`."""
        c = (self.data.get("components") or {}).get(key)
        if c and c.get("clear") is not None:
            return float(c["clear"])
        if c and c.get("class"):
            return self.clear(*c["class"], default=default)
        if default is None:
            raise LookupError(f"{key} not in {self.path.name}")
        return default

    def check_profile(self) -> list[str]:
        """Bambu preset files whose hash differs from the one the fits were measured with."""
        locked = (self.data.get("profile") or {}).get("sha256") or {}
        changed = []
        for name, h in locked.items():
            f = PROFILES / name
            if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != h:
                changed.append(name)
        return changed


def load(path: str | pathlib.Path = DEFAULT) -> Fits:
    path = pathlib.Path(path)
    fits = Fits(yaml.safe_load(path.read_text()), path)
    for name in fits.check_profile():
        warnings.warn(f"Bambu preset {name} changed since {path.name} was measured; remeasure")
    return fits


def lock(path: str | pathlib.Path = DEFAULT) -> dict:
    """Record the sha256 of every preset in profiles/bambu-studio/ into the tolerances file."""
    path = pathlib.Path(path)
    hashes = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(PROFILES.glob("*.json"))}
    text = path.read_text()
    import re
    block = "sha256:" + ("".join(f"\n    {k}: {v}" for k, v in hashes.items()) if hashes else " {}")
    text = re.sub(r"sha256:[^\n]*(\n    [^\n]+)*", block, text, count=1)
    path.write_text(text)
    return hashes
