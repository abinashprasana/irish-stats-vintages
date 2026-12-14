import json
import math
from datetime import UTC, datetime

import pandera.errors
import pytest

from tests.conftest import SERIES, capture_table, jsonstat
from vintage import SchemaError
from vintage.ingest import ingest
from vintage.parse.jsonstat import parse_table
from vintage.parse.sdmx_csv import parse_series
from vintage.sources import ecb
from vintage.store import raw
from vintage.store.schema import PARSED


def cube(values) -> bytes:
    """Two statistics by two quarters by two regions, so strides matter."""
    return json.dumps(
        {
            "id": ["STATISTIC", "TLIST(Q1)", "REGION"],
            "size": [2, 2, 2],
            "role": {"time": ["TLIST(Q1)"]},
            "dimension": {
                "STATISTIC": {
                    "category": {"index": ["A", "B"], "unit": {"B": {"label": "Euro Million"}}}
                },
                "TLIST(Q1)": {"category": {"index": ["20261", "20262"]}},
                "REGION": {"category": {"index": {"north": 0, "south": 1}}},
            },
            "updated": "2026-09-04T11:00:00.000Z",
            "value": values,
        }
    ).encode()


@pytest.mark.parametrize(
    "values", [list(range(8)), {str(i): i for i in range(8)}], ids=["dense", "sparse"]
)
def test_picks_the_right_cells_out_of_a_cube(values):
    parsed = parse_table(cube(values), {"STATISTIC": "B", "REGION": "south"}, "Euro Million")
    assert list(parsed["period"]) == ["2026-Q1", "2026-Q2"]
    assert list(parsed["value"]) == [5.0, 7.0]
    assert parsed["published_at"][0] == datetime(2026, 9, 4, 11)
    PARSED.validate(parsed)


def test_a_missing_sparse_cell_is_empty_not_zero():
    parsed = parse_table(cube({"5": 1}), {"STATISTIC": "B", "REGION": "south"}, "Euro Million")
    assert math.isnan(parsed["value"][1])


def test_a_changed_unit_is_refused():
    with pytest.raises(SchemaError, match="unit"):
        parse_table(cube([0] * 8), {"STATISTIC": "B", "REGION": "south"}, "Euro Thousand")


def test_ecb_current_rows_and_delete_only_periods():
    body = (
        b"TIME_PERIOD,OBS_VALUE,ACTION,UNIT,VALID_FROM,VALID_TO\n"
        b"2026-01,1.5,Replace,PCCH,2026-02-01T10:00:00Z,\n"
        b"2026-01,,Delete,,,2026-01-15T10:00:00Z\n"
        b"1996-12,,Delete,,,2026-08-31T08:00:00Z\n"
    )
    parsed = parse_series(body, "PCCH")
    assert list(parsed["period"]) == ["1996-12", "2026-01"]
    assert math.isnan(parsed["value"][0])
    assert parsed["value"][1] == 1.5
    assert parsed["published_at"][1] == datetime(2026, 2, 1, 10)


def test_ecb_without_validity_dates_is_dated_when_fetched():
    # Since about 10 December 2026 the ECB leaves out ACTION, VALID_FROM and VALID_TO.
    body = (
        b"KEY,TIME_PERIOD,OBS_VALUE,UNIT\n"
        b"HICP.M.IE.N.000000.4D0.ANR,2026-10,4.2,PCCH\n"
        b"HICP.M.IE.N.000000.4D0.ANR,2026-11,4,PCCH\n"
    )
    seen = datetime(2026, 12, 14, 4, 0)
    parsed = parse_series(body, "PCCH", seen)
    assert list(parsed["period"]) == ["2026-10", "2026-11"]
    assert list(parsed["value"]) == [4.2, 4.0]
    assert list(parsed["published_at"]) == [seen, seen]
    with pytest.raises(SchemaError, match="no fetch time"):
        parse_series(body, "PCCH")
    assert ecb.check(body, "HICP.M.IE.N.000000.4D0.ANR") is None
    old = (
        b"KEY,TIME_PERIOD,OBS_VALUE,ACTION,UNIT,VALID_FROM,VALID_TO\n"
        b"HICP.M.IE.N.000000.4D0.ANR,2026-10,4.2,Replace,PCCH,2026-11-03T10:00:00Z,\n"
    )
    assert ecb.check(old, "HICP.M.IE.N.000000.4D0.ANR").year == 2026


def test_an_empty_response_is_not_a_mass_withdrawal():
    empty = parse_series(b"TIME_PERIOD,OBS_VALUE,ACTION,UNIT,VALID_FROM,VALID_TO\n", "PCCH")
    with pytest.raises(pandera.errors.SchemaError, match="no rows"):
        PARSED.validate(empty)


def test_a_bad_payload_stops_its_series_and_leaves_the_others(tmp_path):
    capture_table(tmp_path, "T1", 2, 2, {"202601": 1.0})
    raw.save(tmp_path, "cso", "T1", b"<html>", "json", datetime(2026, 1, 3, tzinfo=UTC), None)
    capture_table(tmp_path, "T1", 4, 4, {"202601": 2.0})
    raw.save(
        tmp_path, "cso", "T2", jsonstat("2026-01-02T11:00:00Z", {"202601": 3.0}), "json",
        datetime(2026, 1, 2, tzinfo=UTC), None,
    )  # fmt: skip
    run = ingest(tmp_path, SERIES)
    assert [e["code"] for e in run["errors"]] == ["alpha"]
    assert run["appended"] == {"beta": 1}
    # The payload after the bad one waits, so nothing is applied out of order.
    assert len(list(tmp_path.glob("observations/alpha/*.parquet"))) == 1


def test_a_missing_raw_file_stops_only_its_series(tmp_path):
    capture_table(tmp_path, "T1", 2, 2, {"202601": 1.0})
    capture_table(tmp_path, "T2", 2, 2, {"202601": 3.0})
    next(tmp_path.glob("raw/cso/T1/*/*.gz")).unlink()
    run = ingest(tmp_path, SERIES)
    assert [e["code"] for e in run["errors"]] == ["alpha"]
    assert run["appended"] == {"beta": 1}
