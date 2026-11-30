"""The OECD revisions database: parsing editions into versions, and loading them as history."""

from datetime import UTC, datetime

import duckdb
import pytest

from tests.conftest import dbt
from vintage.ingest import ingest
from vintage.parse.oecd import parse_editions, previous
from vintage.sources.oecd import check, edition_end
from vintage.store import raw
from vintage.store.schema import HISTORY

HEAD = "REF_AREA,FREQ,MEASURE,UNIT_MEASURE,ACTIVITY,EDITION,TIME_PERIOD,OBS_VALUE,DECIMALS\n"


def csv_body(rows: list[tuple[str, str, str]], key="IRL,M,UNEMP,PT_LF,_T", decimals="1") -> bytes:
    lines = [f"{key},{edition},{period},{value},{decimals}" for edition, period, value in rows]
    return (HEAD + "\n".join(lines) + "\n").encode()


@pytest.mark.parametrize(
    ("period", "before"),
    [
        ("2024-01", "2023-12"),
        ("2024-10", "2024-09"),
        ("2024-Q1", "2023-Q4"),
        ("2024-Q3", "2024-Q2"),
    ],
)
def test_previous_period_crosses_the_year(period, before):
    assert previous(period) == before


def test_edition_is_dated_at_the_end_of_its_month():
    assert edition_end("202611") == datetime(2026, 11, 30, 23, 59, 59, tzinfo=UTC)
    assert edition_end("202412") == datetime(2024, 12, 31, 23, 59, 59, tzinfo=UTC)


def test_levels_keep_each_change_and_drop_float_noise():
    body = csv_body(
        [
            ("202403", "2024-01", "4.5"),
            ("202404", "2024-01", "4.49999999999999"),  # the same value, written badly
            ("202405", "2024-01", "4.6"),
            ("202406", "2024-01", "4.5"),  # back to the first value: a change too
        ]
    )
    found = parse_editions(body, "level")
    HISTORY.validate(found)
    assert [(v, s.strftime("%Y%m")) for _, v, s in found.itertuples(index=False)] == [
        (4.5, "202403"),
        (4.6, "202405"),
        (4.5, "202406"),
    ]


def test_growth_is_computed_inside_each_edition_so_a_rebase_is_not_a_revision():
    body = csv_body(
        [
            ("202405", "2023-Q4", "100"),
            ("202405", "2024-Q1", "102"),
            # A rebase: every value scaled by the same factor. Growth does not move.
            ("202408", "2023-Q4", "200"),
            ("202408", "2024-Q1", "204"),
            # A real revision to the first quarter.
            ("202411", "2023-Q4", "200"),
            ("202411", "2024-Q1", "203"),
        ],
        key="IRL,Q,B1GQ_Q,XDC,_T",
        decimals="0",
    )
    found = parse_editions(body, "growth", 2)
    assert [(p, v, s.strftime("%Y%m")) for p, v, s in found.itertuples(index=False)] == [
        ("2024-Q1", 2.0, "202405"),
        ("2024-Q1", 1.5, "202411"),
    ]


def test_check_refuses_a_different_series():
    body = csv_body([("202403", "2024-01", "4.5")])
    assert check(body, "IRL.M.UNEMP.PT_LF._T") == edition_end("202403")
    with pytest.raises(ValueError, match="expected series"):
        check(body, "IRL.M.EX.XDC._T")


SERIES = {
    "id": "gamma",
    "source": "oecd",
    "code": "IRL.M.UNEMP.PT_LF._T",
    "start": "2024-01",
    "transform": "level",
    "unit": "%",
    "title": "gamma",
    "frequency": "monthly",
    "status": "active",
}


def capture(data, day, rows):
    raw.save(
        data,
        "oecd",
        SERIES["code"],
        csv_body(rows),
        "csv",
        datetime(2026, 11, day, 12, tzinfo=UTC),
        None,
    )


@pytest.fixture(scope="module")
def archive(tmp_path_factory):
    """Two captures. The second adds a new edition and repeats every older one."""
    data = tmp_path_factory.mktemp("oecd")
    editions = [
        ("202403", "2024-01", "4.5"),
        ("202404", "2024-01", "4.6"),
        ("202404", "2024-02", "4.2"),
        ("202405", "2024-01", "4.4"),
        ("202405", "2024-02", "4.2"),
        ("202405", "2024-03", "4.3"),
    ]
    capture(data, 2, editions)
    first = ingest(data, [SERIES])
    capture(data, 3, [*editions, ("202406", "2024-02", "4.1"), ("202406", "2024-03", "4.3")])
    second = ingest(data, [SERIES])
    third = ingest(data, [SERIES])
    dbt(data, "build")
    return data, first, second, third


def test_history_loads_once_and_only_new_editions_are_added(archive):
    _, first, second, third = archive
    assert first["errors"] == []
    assert first["appended"] == {"gamma": 5}
    assert second["appended"] == {"gamma": 1}  # only the 2024-02 revision in June
    assert third["appended"] == {"gamma": 0}


def test_history_counts_as_first_releases_seen(archive):
    data = archive[0]
    with duckdb.connect(str(data / "vintage.duckdb"), read_only=True) as db:
        rows = db.execute(
            "select period, vintage_count, first_value, latest_value, first_release_seen, "
            "had_later_release from mart_revisions order by period"
        ).fetchall()
        origins = db.execute("select distinct vintage_origin from vintages").fetchall()
        status = db.execute("select data_status from mart_series_catalogue").fetchall()
    # January was the only period in the oldest edition, so it is where the record starts.
    assert rows == [
        ("2024-01", 3, 4.5, 4.4, False, True),
        ("2024-02", 2, 4.2, 4.1, True, True),
        ("2024-03", 1, 4.3, 4.3, True, True),
    ]
    assert origins == [("source_history",)]
    assert status == [("source_history",)]
