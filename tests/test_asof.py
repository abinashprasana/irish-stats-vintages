"""The core claim: what the archive says was known on a date is what was known on that date.

The properties run the real `new_rows` and the real `known_at` macro created by dbt.
"""

import shutil
from datetime import datetime, timedelta

import duckdb
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.conftest import SERIES
from vintage.ingest import ingest
from vintage.store import observations

START = datetime(2026, 1, 1, 12, 30)
DAY = timedelta(days=1)
FOREVER = datetime(9999, 12, 31)
PERIODS = ["2026-01", "2026-02", "2026-03"]

# One capture: the table as the source serves it, and whether its `updated` time moved.
# A period can be listed with a value, listed empty, or missing altogether.
tables = st.dictionaries(st.sampled_from(PERIODS), st.sampled_from([1.0, 2.0, None]), min_size=1)
histories = st.lists(st.tuples(tables, st.booleans()), min_size=1, max_size=6)


def simulate(histories_by_series: dict) -> tuple[list[tuple], dict]:
    """Run daily captures. Return the rows appended and what each series showed each day."""
    rows, shown = [], {}
    for series_id, history in histories_by_series.items():
        latest, stamp, previous_fetch = {}, None, None
        for day, (table, stamp_moved) in enumerate(history):
            fetched_at = START + day * DAY
            if stamp is None or stamp_moved:
                stamp = fetched_at - timedelta(hours=1)
            parsed = [(period, value, stamp) for period, value in table.items()]
            added = observations.new_rows(latest, parsed, fetched_at, previous_fetch)
            for period, value, published_at in added:
                latest[period] = (value, published_at)
                rows.append(
                    (series_id, "cso", period, value, published_at, fetched_at, "h", "observed")
                )
            previous_fetch = fetched_at
            # A period that never had a value is not part of the record.
            shown[series_id, fetched_at] = {p: table.get(p) for p in latest}
    return rows, shown


@pytest.fixture(scope="session")
def archive(built, tmp_path_factory):
    """A writable copy of the built database, so examples can load their own vintages."""
    copy = tmp_path_factory.mktemp("properties") / "vintage.duckdb"
    shutil.copy(built / "vintage.duckdb", copy)
    with duckdb.connect(str(copy)) as connection:
        yield connection


def load(archive, rows):
    archive.execute("delete from vintages")
    if rows:
        archive.executemany("insert into vintages values (?, ?, ?, ?, ?, ?, ?, ?)", rows)


def known_at(archive, cutoff, series_id="a") -> dict:
    found = archive.execute(
        "select period, value, published_at from known_at(?) where series_id = ?",
        [cutoff, series_id],
    ).fetchall()
    assert all(published_at <= cutoff for _, _, published_at in found)
    return {period: value for period, value, _ in found}


@settings(max_examples=60, deadline=None)
@given(history=histories, offset=st.integers(-48, 200))
def test_never_returns_anything_published_later(archive, history, offset):
    load(archive, simulate({"a": history})[0])
    known_at(archive, START + timedelta(hours=offset))  # asserts inside


@settings(max_examples=60, deadline=None)
@given(history=histories)
def test_each_day_can_be_read_back_as_it_was_seen(archive, history):
    rows, shown = simulate({"a": history})
    load(archive, rows)
    for (series_id, day), table in shown.items():
        assert known_at(archive, day, series_id) == table


@settings(max_examples=60, deadline=None)
@given(history=histories)
def test_asking_now_gives_the_latest_vintage(archive, history):
    rows, shown = simulate({"a": history})
    load(archive, rows)
    newest = {r[2]: r[3] for r in sorted(rows, key=lambda r: r[4])}
    assert known_at(archive, FOREVER) == newest
    assert newest == shown["a", START + (len(history) - 1) * DAY]


@settings(max_examples=40, deadline=None)
@given(history=histories)
def test_answers_change_only_at_a_publication_time(archive, history):
    rows, _ = simulate({"a": history})
    load(archive, rows)
    times = sorted({r[4] for r in rows})
    if not times:
        return
    assert known_at(archive, times[0] - timedelta(microseconds=1)) == {}
    for start, following in zip(times, [*times[1:], FOREVER], strict=True):
        assert known_at(archive, start) == known_at(archive, following - timedelta(microseconds=1))


@settings(max_examples=40, deadline=None)
@given(first=histories, second=histories, day=st.integers(0, 6))
def test_series_never_leak_into_each_other(archive, first, second, day):
    cutoff = START + day * DAY
    load(archive, simulate({"a": first, "b": second})[0])
    together = known_at(archive, cutoff, "a"), known_at(archive, cutoff, "b")
    load(archive, simulate({"a": first})[0])
    assert together[0] == known_at(archive, cutoff, "a")
    load(archive, simulate({"b": second})[0])
    assert together[1] == known_at(archive, cutoff, "b")


@settings(max_examples=100, deadline=None)
@given(history=histories)
def test_the_same_payload_again_adds_nothing(history):
    rows, _ = simulate({"a": [*history, history[-1]]})
    assert all(r[5] < START + len(history) * DAY for r in rows)


def test_ingesting_twice_adds_nothing(built):
    before = sorted(built.glob("observations/*/*.parquet"))
    assert ingest(built, SERIES)["appended"] == {"alpha": 0, "beta": 0}
    assert sorted(built.glob("observations/*/*.parquet")) == before


@pytest.fixture
def marts(built):
    with duckdb.connect(str(built / "vintage.duckdb"), read_only=True) as connection:
        yield connection


def test_a_value_that_goes_back_keeps_all_three_vintages(marts):
    values = marts.execute(
        "select value from vintages where series_id = 'alpha' and period = '2026-01' "
        "order by published_at"
    ).fetchall()
    assert values == [(1.0,), (2.0,), (1.0,)]


def test_a_correction_cannot_be_dated_before_we_saw_the_old_value():
    day = [datetime(2026, 1, d, 12, 30) for d in range(1, 4)]
    # The table's time moved on day 2 without changing this period. On day 3 the value
    # changed but the time did not, so that time is older than our day 2 look.
    stamp = day[1] - timedelta(hours=1)
    latest = {"2026-01": (1.0, day[0])}
    [row] = observations.new_rows(latest, [("2026-01", 2.0, stamp)], day[2], day[1])
    assert row == ("2026-01", 2.0, day[2])


def test_silent_correction_is_dated_when_we_saw_it(marts):
    stamps = marts.execute(
        "select published_at from vintages where series_id = 'beta' order by published_at"
    ).fetchall()
    assert stamps == [(datetime(2026, 1, 2, 11),), (datetime(2026, 1, 5, 12, 30),)]


def test_revisions_only_count_first_releases_we_saw(marts):
    rows = marts.execute(
        "select period, first_value, latest_value, first_release_seen from mart_revisions "
        "where series_id = 'alpha' order by period"
    ).fetchall()
    assert rows == [
        # January shared its first release with a newer month, so it may already have been
        # revised. February was the newest month then, so that was its first release.
        ("2026-01", 1.0, 1.0, False),
        ("2026-02", 5.0, None, True),  # withdrawn, and the null is not skipped over
        ("2026-03", 7.0, 7.0, True),
    ]


def test_release_diff_names_each_change(marts):
    changes = marts.execute(
        "select period, change_type from mart_release_diff where series_id = 'alpha' "
        "and fetched_at > timestamp '2026-01-02 12:30' order by fetched_at, period"
    ).fetchall()
    assert changes == [
        ("2026-01", "revised"),
        ("2026-02", "withdrawn"),
        ("2026-01", "revised"),
        ("2026-03", "new"),
    ]


def test_a_timestamp_after_we_saw_the_value_is_capped():
    # A source clock ahead of ours would otherwise hide a value on the day we saw it.
    seen = datetime(2026, 1, 2, 12, 30)
    [row] = observations.new_rows({}, [("2026-01", 1.0, seen + timedelta(hours=3))], seen, None)
    assert row == ("2026-01", 1.0, seen)
