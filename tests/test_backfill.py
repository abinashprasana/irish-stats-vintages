"""Past CSO releases from Internet Archive copies: reading them, loading them once."""

import json
from datetime import datetime

import duckdb
import httpx

from tests.conftest import SERIES, jsonstat
from vintage.backfill import backfill
from vintage.parse.jsonstat import parse_table
from vintage.sources.http import Client

ADDRESS = (
    "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/T1/JSON-stat/{v}/en"
)


def version_1(updated: str, values: dict[str, float]) -> bytes:
    """The same kind of table in JSON-stat 1.0, as older archived copies are."""
    months = sorted(values)
    return json.dumps(
        {
            "dataset": {
                "dimension": {
                    "id": ["STATISTIC", "TLIST(M1)"],
                    "size": [1, len(months)],
                    "role": {"time": ["TLIST(M1)"], "metric": ["STATISTIC"]},
                    "STATISTIC": {"category": {"index": {"S1": 0}, "unit": {"S1": {"base": "%"}}}},
                    "TLIST(M1)": {"category": {"index": {m: i for i, m in enumerate(months)}}},
                },
                "updated": updated,
                "value": [values[m] for m in months],
            }
        }
    ).encode()


def test_version_1_reads_like_version_2():
    old = parse_table(
        version_1("2021-10-15T11:00:00Z", {"202107": 1.0, "202108": 2.0}), {"STATISTIC": "S1"}, "%"
    )
    new = parse_table(
        jsonstat("2021-10-15T11:00:00Z", {"202107": 1.0, "202108": 2.0}), {"STATISTIC": "S1"}, "%"
    )
    assert old.equals(new)


def test_an_earlier_wording_of_the_unit_is_accepted_only_when_named():
    body = jsonstat("2026-01-02T11:00:00Z", {"202601": 1.0}).replace(
        b'"label": "%"', b'"label": "Base 2021=100"'
    )
    assert (
        len(parse_table(body, {"STATISTIC": "S1"}, "Base Year 2021=100", ("Base 2021=100",))) == 1
    )


class Archive:
    """A Wayback Machine with three copies of T1: two releases, and the second one saved twice."""

    def __init__(self):
        self.bodies = {
            "20250201000000": jsonstat("2025-01-15T11:00:00Z", {"202411": 1.0, "202412": 2.0}),
            "20250301000000": version_1(
                "2025-02-15T11:00:00Z", {"202411": 1.5, "202412": 2.0, "202501": 3.0}
            ),
            "20250302000000": version_1(
                "2025-02-15T11:00:00Z", {"202411": 1.5, "202412": 2.0, "202501": 3.0}
            ),
        }
        self.fetches = 0

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.url.path == "/cdx/search/cdx":
            if "/T1/" not in request.url.params["url"]:
                return httpx.Response(200, text="")
            rows = [["timestamp", "original"]] + [
                [t, ADDRESS.format(v="2.0" if t.startswith("202502") else "1.0")]
                for t in self.bodies
            ]
            return httpx.Response(200, json=rows)
        self.fetches += 1
        timestamp = request.url.path.split("/web/")[1][:14]
        return httpx.Response(200, content=self.bodies[timestamp])


def run(archive, data):
    return backfill(data, SERIES, Client(min_gap=0, transport=httpx.MockTransport(archive)))


def test_copies_load_once_with_the_cso_release_time(tmp_path):
    archive = Archive()
    first = run(archive, tmp_path)
    assert first["errors"] == []
    assert [x["released"] for x in first["loaded"]] == [
        "2025-01-15T11:00:00",
        "2025-02-15T11:00:00",
    ]
    rows = duckdb.execute(
        "select period, value, published_at, vintage_origin from read_parquet(?) order by published_at, period",
        [f"{tmp_path.as_posix()}/observations/alpha/*.parquet"],
    ).fetchall()
    assert {r[3] for r in rows} == {"web_archive"}
    assert (rows[0][0], rows[0][2]) == ("2024-11", datetime(2025, 1, 15, 11))
    assert len(rows) == 5  # two months, then three months; the repeated copy adds nothing

    fetched = archive.fetches
    second = run(archive, tmp_path)
    assert second["loaded"] == []
    assert archive.fetches == fetched  # nothing downloaded again


def test_archived_values_are_served_by_the_api(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from tests.conftest import dbt
    from vintage.api.app import app
    from vintage.ingest import ingest

    run(Archive(), tmp_path)
    ingest(tmp_path, SERIES)
    dbt(tmp_path, "build")
    monkeypatch.setenv("VINTAGE_DATA", str(tmp_path))
    client = TestClient(app)
    answer = client.get("/series/alpha/asof?date=2025-01-31")
    assert answer.status_code == 200
    assert {o["vintage_origin"] for o in answer.json()["observations"]} == {"web_archive"}
    status = next(s for s in client.get("/series").json() if s["series_id"] == "alpha")
    assert status["data_status"] == "archived_since: 2025-01-15"
    # Archive copies are not this archive's own capture, so they must not start its clock.
    assert client.get("/health").json()["first_capture"] is None
    history = client.get("/series/alpha/history").json()["vintages"]
    assert [(v["period"], v["value"]) for v in history if v["period"] == "2024-11"] == [
        ("2024-11", 1.0),
        ("2024-11", 1.5),
    ]
