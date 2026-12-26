"""The API and the weekly feed against a small archive built end to end."""

import json

import pytest
from fastapi.testclient import TestClient

from tests.conftest import SERIES, capture_table, dbt
from vintage import config
from vintage.api.app import app
from vintage.feed import weekly
from vintage.ingest import ingest

RETIRED = {
    "id": "old",
    "source": "cso",
    "code": "T9",
    "title": "Old table",
    "frequency": "monthly",
    "status": "retired",
    "why": "No longer published.",
}


@pytest.fixture(scope="module")
def archive(tmp_path_factory):
    """Three captures of one series. Only January and March qualify for revision statistics.

    January was the newest month in the first capture, so that was its first release; it is
    revised from 1.0 to 1.5. February and March arrived in the same release, and only the newest,
    March, is trusted as a first release; it stays at 20. April appears only in the newest release.
    """
    data = tmp_path_factory.mktemp("api")
    capture_table(data, "T1", 5, 4, {"202601": 1.0})
    capture_table(data, "T1", 12, 12, {"202601": 1.0, "202602": 10.0, "202603": 20.0})
    capture_table(
        data, "T1", 19, 19, {"202601": 1.5, "202602": 12.0, "202603": 20.0, "202604": 30.0}
    )
    assert ingest(data, [SERIES[0], RETIRED])["errors"] == []
    dbt(data, "build")
    return data


@pytest.fixture
def client(archive, monkeypatch):
    monkeypatch.setenv("VINTAGE_DATA", str(archive))
    return TestClient(app)


def require_periods(monkeypatch, count):
    rule = {"revisions": {"min_periods": count, "quantiles": [0.1, 0.5, 0.9]}}
    monkeypatch.setattr(config, "settings", lambda: rule)


def test_health_counts(client):
    health = client.get("/health").json()
    assert health["observations"] == 6  # January twice, February twice, March, April
    assert health["changes_since_first_capture"] == 2
    assert health["revised_periods"] == 2  # January and February
    assert health["first_capture"] == "2026-01-05T12:30:00Z"


def test_history_lists_every_vintage_in_order(client):
    rows = client.get("/series/alpha/history").json()["vintages"]
    assert [(r["period"], r["value"]) for r in rows] == [
        ("2026-01", 1.0),
        ("2026-01", 1.5),
        ("2026-02", 10.0),
        ("2026-02", 12.0),
        ("2026-03", 20.0),
        ("2026-04", 30.0),
    ]
    assert client.get("/series/nope/history").status_code == 404


def test_large_answers_are_compressed(client):
    response = client.get("/openapi.json", headers={"Accept-Encoding": "gzip"})
    assert response.headers["content-encoding"] == "gzip"
    small = client.get("/health", headers={"Accept-Encoding": "gzip"})
    assert "content-encoding" not in small.headers


def test_only_the_listed_site_may_read_answers(client):
    allowed = client.get("/series", headers={"Origin": "http://localhost:5173"})
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"
    other = client.get("/series", headers={"Origin": "https://example.org"})
    assert "access-control-allow-origin" not in other.headers


def test_hostile_series_ids_are_refused_before_the_database(client):
    for bad in ["x" * 65, "a'; drop table vintages;--", "Alpha", "a%2e%2e"]:
        response = client.get(f"/series/{bad}/history")
        assert response.status_code == 422
        assert response.headers["x-content-type-options"] == "nosniff"


def test_health_and_catalogue(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/health").headers["cache-control"] == "no-store"
    assert client.get("/summary").json() == client.get("/health").json()
    assert client.get("/summary").headers["cache-control"] == "no-store"
    response = client.get("/series")
    assert response.headers["cache-control"] == "public, max-age=3600"
    entries = {s["series_id"]: s for s in response.json()}
    assert entries["alpha"]["data_status"] == "observed_since: 2026-01-05"
    assert entries["old"]["status"] == "retired"
    assert entries["old"]["data_status"] is None


def values(response) -> dict:
    return {o["period"]: o["value"] for o in response.json()["observations"]}


def test_asof_includes_the_whole_day_and_nothing_later(client):
    assert values(client.get("/series/alpha/asof?date=2026-01-12")) == {
        "2026-01": 1.0,
        "2026-02": 10.0,
        "2026-03": 20.0,
    }
    assert values(client.get("/series/alpha/asof?date=2026-01-11")) == {"2026-01": 1.0}
    before = client.get("/series/alpha/asof?date=2025-12-31").json()
    assert before["observations"] == []
    assert "nothing" in before["note"]


def test_asof_warns_when_the_archive_was_not_watching_yet(client):
    # The source stamped January on the 4th. The archive first captured it on the 5th.
    early = client.get("/series/alpha/asof?date=2026-01-04").json()
    assert early["observations"]
    assert "before the earliest copy held, from 2026-01-05" in early["note"]
    assert client.get("/series/alpha/asof?date=2026-01-05").json()["note"] is None


def test_vintages_of_a_period(client):
    found = client.get("/series/alpha/vintages?period=2026-02").json()["vintages"]
    assert [v["value"] for v in found] == [10.0, 12.0]
    assert found[0]["published_at"] == "2026-01-12T11:00:00Z"


@pytest.mark.parametrize(
    ("url", "status"),
    [
        ("/series/nope/asof?date=2026-01-01", 404),
        ("/series/nope/revisions", 404),
        ("/series/alpha/asof", 422),
        ("/series/alpha/asof?date=yesterday", 422),
        ("/series/alpha/vintages?period=2026-13", 422),
        ("/series/alpha/vintages?period=1999-01", 404),
        ("/feed/changes", 422),
    ],
)
def test_bad_requests_say_what_is_wrong(client, url, status):
    response = client.get(url)
    assert response.status_code == status
    assert response.json()["detail"]
    assert response.headers["cache-control"] == "no-store"


def test_no_band_without_enough_history(client, monkeypatch):
    require_periods(monkeypatch, 3)
    result = client.get("/series/alpha/revisions").json()
    assert result["periods_counted"] == 2
    assert result["band_status"] == "insufficient_history"
    assert result["band"] is None


def test_band_once_there_is_enough(client, monkeypatch):
    require_periods(monkeypatch, 2)
    result = client.get("/series/alpha/revisions").json()
    assert result["band_status"] == "ok"
    assert result["band"] == pytest.approx({"p10": 0.05, "p50": 0.25, "p90": 0.45})
    assert result["summary"] == pytest.approx(
        {
            "revised_periods": 1,
            "within_rounding": 0,
            "mean_revision": 0.25,
            "mean_absolute_revision": 0.25,
        }
    )


def test_changes_leave_out_the_first_capture(client):
    result = client.get("/feed/changes?since=2026-01-01").json()
    assert result["first_captured"] == ["alpha"]
    assert [(c["period"], c["change_type"]) for c in result["changes"]] == [
        ("2026-02", "first_held"),  # arrived with March, so it may have been published before
        ("2026-03", "new"),
        ("2026-01", "revised"),
        ("2026-02", "revised"),
        ("2026-04", "new"),
    ]
    assert [s["series_id"] for s in result["retired_or_replaced"]] == ["old"]


def test_weekly_feed_is_deterministic_and_plain(archive, monkeypatch, tmp_path):
    monkeypatch.setenv("VINTAGE_DATA", str(archive))
    # 19 January 2026 is the Monday of week 4.
    target = weekly.write("2026-W04", tmp_path)
    first = target.read_bytes(), target.with_suffix(".md").read_bytes()
    weekly.write("2026-W04", tmp_path)
    assert (target.read_bytes(), target.with_suffix(".md").read_bytes()) == first
    text = first[1].decode()
    assert "2026-02: revised from 10 (held since 12 Jan 2026) to 12" in text
    assert "old: retired. No longer published." in text
    assert "2026-02: first value" not in text  # that was week 3


def test_default_week_is_the_one_just_ended():
    assert weekly.default_week(weekly.date(2026, 11, 30)) == "2026-W48"
    # Monday's run started at 01:15 UTC on Tuesday 15 December 2026.
    assert weekly.default_week(weekly.date(2026, 12, 15)) == "2026-W50"
    assert weekly.default_week(weekly.date(2026, 12, 20)) == "2026-W50"
    assert weekly.default_week(weekly.date(2027, 1, 4)) == "2026-W53"


def test_missing_database_is_a_clear_503(monkeypatch, tmp_path):
    monkeypatch.setenv("VINTAGE_DATA", str(tmp_path))
    response = TestClient(app).get("/series")
    assert response.status_code == 503
    assert "not been built" in response.json()["detail"]


def test_levels_that_are_re_referenced_get_a_reason_not_a_band(client, monkeypatch):
    series = [{"id": "alpha", "levels_comparable": False}]
    monkeypatch.setattr(config, "series", lambda: series)
    result = client.get("/series/alpha/revisions").json()
    assert result["band_status"] == "not_comparable"
    assert "re-referenced" in result["reason"]
    assert result["band"] is None


def weeks_with(archive, monkeypatch, tmp_path) -> dict:
    """Every feed written on Tuesday 27 January 2026, by week."""
    monkeypatch.setenv("VINTAGE_DATA", str(archive))
    written = weekly.write_missing(tmp_path, weekly.date(2026, 1, 27))
    return {path.stem: json.loads(path.read_text()) for path in written}


def test_missing_weeks_are_written_and_existing_ones_left_alone(archive, monkeypatch, tmp_path):
    (tmp_path / "2026-W03.json").write_text("already here")
    feeds = weeks_with(archive, monkeypatch, tmp_path)
    # First capture on Monday 5 January, in week 2. Week 5 has not ended.
    assert sorted(feeds) == ["2026-W02", "2026-W04"]
    assert (tmp_path / "2026-W03.json").read_text() == "already here"
    assert weeks_with(archive, monkeypatch, tmp_path) == {}


@pytest.fixture(scope="module")
def late_archive(tmp_path_factory):
    """February is published on Friday 9 January, but captured only on Monday the 12th."""
    data = tmp_path_factory.mktemp("late")
    capture_table(data, "T1", 5, 4, {"202601": 1.0})
    capture_table(data, "T1", 6, 6, {"202601": 1.1})
    capture_table(data, "T1", 12, 9, {"202601": 1.1, "202602": 2.0})
    assert ingest(data, [SERIES[0] | {"rounding": 0.1}])["errors"] == []
    dbt(data, "build")
    return data


def test_a_change_captured_late_is_in_exactly_one_feed(late_archive, monkeypatch, tmp_path):
    feeds = weeks_with(late_archive, monkeypatch, tmp_path)
    found = [
        (week, c["period"], c["late"]) for week, feed in feeds.items() for c in feed["changes"]
    ]
    assert found == [("2026-W02", "2026-01", False), ("2026-W03", "2026-02", True)]
    assert "Published 09 Jan 2026, captured late" in (tmp_path / "2026-W03.md").read_text()


def test_a_step_no_bigger_than_the_rounding_is_marked(late_archive, monkeypatch, tmp_path):
    [change] = weeks_with(late_archive, monkeypatch, tmp_path)["2026-W02"]["changes"]
    assert (change["previous_value"], change["value"]) == (1.0, 1.1)
    assert change["within_rounding"]
    summary = TestClient(app).get("/series/alpha/revisions").json()["summary"]
    assert summary["within_rounding"] == summary["revised_periods"] == 1
