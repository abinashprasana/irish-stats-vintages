"""Revisions at a fixed age."""

import json
from datetime import UTC, datetime

import numpy as np
import pytest
from fastapi.testclient import TestClient

from tests.conftest import dbt
from tests.test_oecd import SERIES, csv_body
from vintage import config
from vintage.api.app import app
from vintage.ingest import ingest
from vintage.revisions import measures, t_statistic
from vintage.store import raw


def test_measures_by_hand():
    found = measures([1.0, -1.0, 2.0, 4.0], [2.0, 1.0, 2.0, 3.0], growth=True)
    assert found["periods"] == 4
    assert found["mean_revision"] == 0.5  # +1, +2, 0, -1
    assert found["mean_absolute_revision"] == 1.0
    assert found["relative_mean_absolute_revision"] == 0.5  # 4 out of 8
    assert found["same_sign"] == 0.75
    # n=4 gives one lag. Deviations 0.5, 1.5, -0.5, -1.5: variance 5/4, first
    # autocovariance (0.75 - 0.75 + 0.75) / 4, weighted by a half and counted twice.
    assert found["t_statistic"] == pytest.approx(0.5 / np.sqrt((1.25 + 0.1875) / 4))


def test_identical_revisions_have_no_t_statistic():
    assert t_statistic(np.zeros(9)) is None
    assert measures([1.0], [2.0], growth=False)["same_sign"] is None


def test_each_period_is_compared_at_the_same_age(tmp_path, monkeypatch):
    """January is revised after 11 months, after 13, and after 25."""
    rows = [
        ("202403", "2024-01", "4.0"),
        ("202404", "2024-01", "4.0"),
        ("202404", "2024-02", "5.0"),
        ("202502", "2024-01", "4.5"),
        ("202504", "2024-01", "6.0"),
        ("202504", "2024-02", "5.2"),
        ("202604", "2024-01", "7.0"),
    ]
    raw.save(
        tmp_path,
        "oecd",
        SERIES["code"],
        csv_body(rows),
        "csv",
        datetime(2026, 11, 2, tzinfo=UTC),
        None,
    )
    assert ingest(tmp_path, [SERIES])["errors"] == []
    dbt(tmp_path, "build")
    monkeypatch.setenv("VINTAGE_DATA", str(tmp_path))
    rule = {"revisions": {"min_periods": 1, "quantiles": [0.5]}}
    monkeypatch.setattr(config, "settings", lambda: rule)
    horizons = TestClient(app).get("/series/gamma/revisions").json()["horizons"]
    # After a year January is 4.5, not 6.0, and February 5.2. After two, 6.0 and 5.2.
    # Nothing is three years old yet.
    assert [(h["months"], h["periods"]) for h in horizons] == [(12, 2), (24, 2)]
    assert [h["mean_revision"] for h in horizons] == pytest.approx([0.35, 1.1])
    assert json.dumps(horizons)  # no NaN reaches the answer
