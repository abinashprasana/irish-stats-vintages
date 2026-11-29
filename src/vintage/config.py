"""Read the series list and settings from config/."""

import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("VINTAGE_DATA") or ROOT / "data")

STATUSES = {"active", "retired", "replaced"}


def series() -> list[dict]:
    entries = yaml.safe_load((ROOT / "config" / "series.yaml").read_text(encoding="utf-8"))
    for entry in entries["series"]:
        if entry["status"] not in STATUSES:
            raise ValueError(f"{entry['id']}: unknown status {entry['status']!r}")
    return entries["series"]


def settings() -> dict:
    return yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8"))
