"""The files published with the website say what the API says."""

import json
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from tests.conftest import SERIES, capture_table, dbt
from vintage import site
from vintage.api.app import app
from vintage.ingest import ingest


@pytest.fixture(scope="module")
def published(tmp_path_factory):
    """Two series, with a revision, a return, a withdrawal and a silent correction."""
    data = tmp_path_factory.mktemp("site")
    capture_table(data, "T1", 2, 2, {"202601": 1.0, "202602": 5.0})
    capture_table(data, "T1", 3, 3, {"202601": 2.0, "202602": None})
    capture_table(data, "T1", 4, 4, {"202601": 1.0, "202602": None, "202603": 7.0})
    capture_table(data, "T2", 2, 2, {"202601": 100.0})
    capture_table(data, "T2", 5, 2, {"202601": 101.0})
    assert ingest(data, SERIES)["errors"] == []
    dbt(data, "build")
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("VINTAGE_DATA", str(data))
        folder = data / "public"
        assert site.export(folder) == ["alpha", "beta"]
        yield folder, TestClient(app)


def read(folder, name):
    return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))


def known_at(rows, day: str) -> dict:
    """The rule in web/src/lib/known.js: the last value published by the end of a day."""
    known = {}
    for period, value, published_at, _ in sorted(rows, key=lambda r: r[2]):
        if published_at[:10] <= day:
            known[period] = value
    return known


def test_any_day_read_from_the_files_matches_the_api(published):
    folder, client = published
    for series_id in ("alpha", "beta"):
        rows = read(folder, series_id)
        for offset in range(8):
            day = (date(2025, 12, 31) + timedelta(days=offset)).isoformat()
            answer = client.get(f"/series/{series_id}/asof?date={day}").json()
            assert known_at(rows, day) == {
                o["period"]: o["value"] for o in answer["observations"]
            }, (series_id, day)


def test_the_rest_is_the_apis_own_answer(published):
    folder, client = published
    archive = read(folder, "archive")
    assert archive["series"] == client.get("/series").json()
    assert archive["summary"] == client.get("/summary").json()
    for series_id, revisions in archive["revisions"].items():
        assert revisions == client.get(f"/series/{series_id}/revisions").json()
