"""Answers that should not have been believed, and what they leave behind."""

from datetime import UTC, datetime

import duckdb

from tests.conftest import SERIES, capture_table, dbt
from vintage.ingest import ingest
from vintage.store import observations, raw

ALPHA = SERIES[:1]
YEAR = {f"2025{month:02d}": float(month) for month in range(1, 13)}


def bad_answer(data, day):
    fetched_at = datetime(2026, 1, day, 12, 30, tzinfo=UTC)
    raw.save(data, "cso", "T1", b"<html>Down for maintenance</html>", "json", fetched_at, None)


def held(data) -> dict:
    return {p: value for p, (value, _) in observations.latest(data, "alpha").items()}


def test_one_bad_answer_does_not_hold_up_the_series(tmp_path):
    capture_table(tmp_path, "T1", 2, 2, {"202601": 1.0})
    bad_answer(tmp_path, 3)
    assert len(ingest(tmp_path, ALPHA)["errors"]) == 1
    capture_table(tmp_path, "T1", 4, 4, {"202601": 2.0})
    assert ingest(tmp_path, ALPHA)["errors"] == []
    assert held(tmp_path) == {"2026-01": 2.0}


def test_an_answer_older_than_the_newest_ingested_is_never_applied(tmp_path):
    capture_table(tmp_path, "T1", 5, 5, {"202601": 2.0})
    ingest(tmp_path, ALPHA)
    capture_table(tmp_path, "T1", 3, 3, {"202601": 1.0})
    assert ingest(tmp_path, ALPHA)["appended"] == {"alpha": 0}
    assert held(tmp_path) == {"2026-01": 2.0}


def test_a_cut_off_answer_is_not_a_mass_withdrawal(tmp_path):
    capture_table(tmp_path, "T1", 2, 2, YEAR)
    capture_table(tmp_path, "T1", 3, 3, {"202512": 12.0})
    [error] = ingest(tmp_path, ALPHA)["errors"]
    assert "11 of 12 periods" in error["error"]
    capture_table(tmp_path, "T1", 4, 4, YEAR | {"202512": None})  # one is withdrawn: believed
    assert ingest(tmp_path, ALPHA)["errors"] == []
    assert held(tmp_path) == {f"2025-{m:02d}": float(m) for m in range(1, 12)} | {"2025-12": None}


def test_the_same_release_from_two_places_always_gives_the_first_one_fetched(tmp_path):
    capture_table(tmp_path, "T1", 5, 4, YEAR)
    ingest(tmp_path, ALPHA)
    stamp = datetime(2026, 1, 4, 11)
    rows = [(f"2025-{m:02d}", float(m), stamp) for m in range(1, 13)]
    earlier = datetime(2026, 1, 4, 15)
    observations.append(tmp_path, "alpha", "cso", earlier, "copy", rows, "web_archive")
    dbt(tmp_path, "build")
    with duckdb.connect(str(tmp_path / "vintage.duckdb"), read_only=True) as db:
        found = db.execute("select vintage_origin, count(*) from vintages group by 1").fetchall()
    assert found == [("web_archive", 12)]
