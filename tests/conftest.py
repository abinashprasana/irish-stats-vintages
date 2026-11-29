import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

from vintage.ingest import ingest
from vintage.store import raw

ROOT = Path(__file__).resolve().parents[1]

SERIES = [
    {
        "id": series_id,
        "source": "cso",
        "code": code,
        "dimensions": {"STATISTIC": "S1"},
        "unit": "%",
        "title": series_id,
        "frequency": "monthly",
        "status": "active",
    }
    for series_id, code in (("alpha", "T1"), ("beta", "T2"))
]


def jsonstat(updated: str, values: dict[str, float | None]) -> bytes:
    """A two dimension CSO table: one statistic, some months."""
    months = sorted(values)
    return json.dumps(
        {
            "class": "dataset",
            "id": ["STATISTIC", "TLIST(M1)"],
            "size": [1, len(months)],
            "role": {"time": ["TLIST(M1)"]},
            "dimension": {
                "STATISTIC": {"category": {"index": ["S1"], "unit": {"S1": {"label": "%"}}}},
                "TLIST(M1)": {"category": {"index": months}},
            },
            "updated": updated,
            "value": [values[m] for m in months],
        }
    ).encode()


def capture_table(data: Path, code: str, day: int, updated_day: int, values: dict) -> None:
    """Put a response in the raw store as if it had been fetched on 2026-01-{day}."""
    body = jsonstat(f"2026-01-{updated_day:02d}T11:00:00Z", values)
    fetched_at = datetime(2026, 1, day, 12, 30, tzinfo=UTC)
    raw.save(data, "cso", code, body, "json", fetched_at, None)


def dbt(data: Path, *command: str) -> None:
    done = subprocess.run(  # the assert below checks the result
        [sys.executable, "-m", "dbt.cli.main", *command]
        + ["--project-dir", str(ROOT / "dbt"), "--profiles-dir", str(ROOT / "dbt")]
        + ["--target-path", str(data / "target"), "--log-path", str(data / "logs")],
        env=os.environ | {"VINTAGE_DATA": data.as_posix()},
        capture_output=True,
        check=False,
        text=True,
    )
    assert done.returncode == 0, done.stdout[-4000:] + done.stderr[-2000:]


def make_archive(data: Path) -> None:
    """A small fixture archive: raw responses put through the real ingest.

    alpha: January goes 1.0, 2.0, back to 1.0. February is withdrawn. March arrives late.
    beta: one capture, one silent correction with an unchanged `updated` time.
    """
    capture_table(data, "T1", 2, 2, {"202601": 1.0, "202602": 5.0})
    capture_table(data, "T1", 3, 3, {"202601": 2.0, "202602": None})
    capture_table(data, "T1", 4, 4, {"202601": 1.0, "202602": None, "202603": 7.0})
    capture_table(data, "T2", 2, 2, {"202601": 100.0})
    capture_table(data, "T2", 5, 2, {"202601": 101.0})
    assert ingest(data, SERIES)["errors"] == []


@pytest.fixture(scope="session")
def built(tmp_path_factory) -> Path:
    """The fixture archive after `dbt build`."""
    data = tmp_path_factory.mktemp("archive")
    make_archive(data)
    dbt(data, "build")
    return data
