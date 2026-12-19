"""Load measured tolerances (``tolerances/<printer>-<nozzle>-<material>.yaml``)."""
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "tolerances" / "h2d-0.4-pla.yaml"


def load(path: str | pathlib.Path = DEFAULT) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)
