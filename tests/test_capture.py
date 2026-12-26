import gzip
import json
from datetime import UTC, datetime, timedelta

import httpx
import pytest

from vintage import config
from vintage.capture import capture, read_state, stale_series
from vintage.sources.http import Client

NOW = datetime(2026, 11, 29, 12, 30, tzinfo=UTC)
SERIES = [
    {
        "id": "a",
        "source": "cso",
        "code": "T1",
        "dimensions": {"STATISTIC": "S1"},
        "frequency": "monthly",
        "status": "active",
    }
]


def table(updated: str, value: float = 1.0, statistic: str = "S1") -> dict:
    return {
        "class": "dataset",
        "id": ["STATISTIC", "TLIST(M1)"],
        "role": {"time": ["TLIST(M1)"]},
        "dimension": {"STATISTIC": {"category": {"index": [statistic]}}},
        "updated": updated,
        "value": [value],
    }


class FakeCso:
    """Serves one table and a collection that reports its current `updated`."""

    def __init__(self):
        self.table = table("2026-11-01T11:00:00.000Z")
        self.dataset_status = 200
        self.requests: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request.url.path)
        if "ReadCollection" in request.url.path:
            item = {"extension": {"matrix": "T1"}, "updated": self.table["updated"]}
            return httpx.Response(200, json={"link": {"item": [item]}})
        return httpx.Response(self.dataset_status, json=self.table)


def run(server, data, now=NOW):
    client = Client(min_gap=0, attempts=1, transport=httpx.MockTransport(server))
    return capture("cso", client, data, SERIES, now)


def raw_files(data):
    return sorted(data.glob("raw/cso/T1/*/*.gz"))


def test_first_run_stores_and_second_run_adds_nothing(tmp_path):
    server = FakeCso()
    assert run(server, tmp_path)["stored"] == ["T1"]
    second = run(server, tmp_path, NOW + timedelta(days=1))
    assert second["stored"] == []
    assert second["unchanged"] == ["T1"]
    # The second run only asked what changed. The collection time format differs from the
    # dataset one in real responses, so the two must be compared as times.
    assert sum("ReadDataset" in path for path in server.requests) == 1
    [stored] = raw_files(tmp_path)
    assert json.loads(gzip.decompress(stored.read_bytes())) == server.table
    assert len((tmp_path / "raw/cso/manifest.jsonl").read_text().splitlines()) == 1
    assert len((tmp_path / "runs.jsonl").read_text().splitlines()) == 2


def test_a_new_updated_time_is_fetched(tmp_path):
    server = FakeCso()
    run(server, tmp_path)
    server.table = table("2026-11-29T11:00:00.000Z", value=2.0)
    assert run(server, tmp_path)["stored"] == ["T1"]
    assert len(raw_files(tmp_path)) == 2


def test_failed_fetch_does_not_move_the_window(tmp_path):
    server = FakeCso()
    run(server, tmp_path)
    server.table = table("2026-11-29T11:00:00.000Z", value=2.0)
    server.dataset_status = 500
    failed = run(server, tmp_path, NOW + timedelta(days=5))
    assert failed["errors"][0]["code"] == "T1"
    assert read_state(tmp_path, "cso")["checked_at"] == NOW.isoformat()
    server.dataset_status = 200
    assert run(server, tmp_path, NOW + timedelta(days=6))["stored"] == ["T1"]


def test_schema_change_keeps_the_response_and_fails_every_run(tmp_path):
    server = FakeCso()
    server.table = table("2026-11-01T11:00:00.000Z", statistic="RENAMED")
    for _ in range(2):
        assert "S1" in run(server, tmp_path)["errors"][0]["error"]
    assert len(raw_files(tmp_path)) == 1


def test_stale_series_are_named(tmp_path):
    run(FakeCso(), tmp_path)
    limits = {"monthly": 60}
    assert stale_series(tmp_path, SERIES, limits, NOW) == []
    assert stale_series(tmp_path, SERIES, limits, NOW + timedelta(days=60)) == ["a"]


def test_ecb_stores_once(tmp_path):
    code = "HICP.M.IE"
    body = (
        "KEY,TIME_PERIOD,OBS_VALUE,ACTION,VALID_FROM,VALID_TO\n"
        f"{code},2026-10,4.2,Replace,2026-11-18T10:00:00Z,\n"
    )
    series = [
        {"id": "e", "source": "ecb", "code": code, "frequency": "monthly", "status": "active"}
    ]
    results = []
    for _ in range(2):
        transport = httpx.MockTransport(lambda r: httpx.Response(200, text=body))
        client = Client(min_gap=0, transport=transport)
        results.append(capture("ecb", client, tmp_path, series, NOW))
    assert [r["stored"] for r in results] == [[code], []]
    assert results[0]["errors"] == []


def test_series_config_follows_the_selection_rules():
    series = config.series()
    active = [s for s in series if s["status"] == "active"]
    # The brief's 5 to 8 covers the series captured forward. The OECD series are added on top
    # because they bring revision history from the source itself.
    forward = [s for s in active if s["source"] != "oecd"]
    assert 5 <= len(forward) <= 8
    assert 1 <= len(active) - len(forward) <= 3
    assert len({s["id"] for s in series}) == len(series)
    assert all(s["frequency"] in ("monthly", "quarterly") for s in active)
    assert "CPM01" not in {s["code"] for s in active}


def test_a_failure_on_the_first_run_does_not_break_the_next(tmp_path):
    server = FakeCso()
    series = [SERIES[0], SERIES[0] | {"id": "b", "code": "T2"}]

    def one_table_down(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("ReadDataset/T2/JSON-stat/2.0/en"):
            return httpx.Response(500)
        return server(request)

    for handler in (one_table_down, server):
        client = Client(min_gap=0, attempts=1, transport=httpx.MockTransport(handler))
        result = capture("cso", client, tmp_path, series, NOW)
    assert result["stored"] == ["T2"]
    assert result["unchanged"] == ["T1"]
    assert result["errors"] == []


def test_an_undated_source_that_stops_changing_goes_stale(tmp_path):
    """The ECB sends no dates of its own, so being answered is not the same as being updated."""
    code = "HICP.M.IE"
    series = [
        {"id": "e", "source": "ecb", "code": code, "frequency": "monthly", "status": "active"}
    ]

    def run_on(day, value):
        body = f"KEY,TIME_PERIOD,OBS_VALUE,UNIT\n{code},2026-10,{value},PCCH\n"
        transport = httpx.MockTransport(lambda r: httpx.Response(200, text=body))
        client = Client(min_gap=0, transport=transport)
        return capture("ecb", client, tmp_path, series, NOW + timedelta(days=day))["stale"]

    assert run_on(0, 4.2) == []
    assert run_on(59, 4.2) == []
    assert run_on(61, 4.2) == ["e"]
    assert run_on(62, 4.3) == []


@pytest.mark.parametrize("source", ["cso", "ecb", "oecd"])
def test_an_answer_that_is_not_text_is_an_error_not_a_crash(tmp_path, source):
    series = [SERIES[0] | {"source": source, "start": "2024-01"}]
    transport = httpx.MockTransport(lambda r: httpx.Response(200, content=b"\xff\xfe\x9d"))
    client = Client(min_gap=0, transport=transport)
    assert len(capture(source, client, tmp_path, series, NOW)["errors"]) == 1


def test_a_table_is_fetched_again_after_a_week_even_if_not_listed(tmp_path):
    """The value changes but `updated` does not, so the collection cannot show it."""
    server = FakeCso()
    run(server, tmp_path)
    server.table["value"] = [2.0]
    assert run(server, tmp_path, NOW + timedelta(days=6))["unchanged"] == ["T1"]
    assert run(server, tmp_path, NOW + timedelta(days=7))["stored"] == ["T1"]
