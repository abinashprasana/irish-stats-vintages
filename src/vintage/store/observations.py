"""Append only observations: one Parquet file for each series and payload, never rewritten.

A file is written even when a payload changed nothing. Its presence is what marks the
payload as ingested, so an old payload is never compared against newer values.
"""

import math
from datetime import datetime
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

SCHEMA = pa.schema(
    [
        ("series_id", pa.string()),
        ("source", pa.string()),
        ("period", pa.string()),
        ("value", pa.float64()),
        ("published_at", pa.timestamp("us")),
        ("fetched_at", pa.timestamp("us")),
        ("payload_hash", pa.string()),
        ("vintage_origin", pa.string()),
    ]
)

Latest = dict[str, tuple[float | None, datetime]]
Row = tuple[str, float | None, datetime]


def new_rows(
    latest: Latest, parsed: list[Row], fetched_at: datetime, previous_fetch: datetime | None
) -> list[Row]:
    """The rows to append: one for each period whose value differs from the last one stored.

    The source's timestamp is used only if it is later than our previous look. Otherwise the
    source changed something without moving its timestamp, and using it would claim the new
    value was known on a day when we saw the old one. Then all that can be said is that it
    was different when we looked.
    """

    def dated(published_at: datetime) -> datetime:
        # Nothing became known after we saw it, so a source clock ahead of ours is capped.
        published_at = min(published_at, fetched_at)
        if previous_fetch is None or published_at > previous_fetch:
            return published_at
        return fetched_at

    rows = []
    seen = set()
    for period, value, published_at in parsed:
        seen.add(period)
        value = None if value is None or math.isnan(value) else value
        # A period that has never had a value is not part of the record.
        if value != (latest[period][0] if period in latest else None):
            rows.append((period, value, dated(published_at)))
    # A period that has disappeared from the response has been withdrawn.
    rows += [
        (period, None, fetched_at)
        for period, (value, _) in latest.items()
        if period not in seen and value is not None
    ]
    return rows


def history_rows(
    latest: Latest, parsed: list[Row], fetched_at: datetime, previous_fetch: datetime | None
) -> list[Row]:
    """The rows to append from a source's own history, which repeats every older edition.

    A version is new if its value differs from the last one stored for its period at an
    earlier time. An edition dated after our fetch is capped at the fetch time, and one dated
    before our previous look was not there then, so it is dated now. Editions already stored
    are skipped by date, so an answer that is missing the newest edition changes nothing.
    """
    rows = {}
    for period, value, published_at in parsed:
        published_at = min(published_at, fetched_at)
        previous = latest.get(period)
        if previous and published_at <= previous[1]:
            continue  # already stored, from an earlier capture of the same history
        if previous is None or value != previous[0]:
            seen_before = previous_fetch is not None and published_at <= previous_fetch
            stamp = fetched_at if seen_before else published_at
            # Keyed by time: if two late editions get the same one, the newer edition wins.
            rows[period, stamp] = value
            latest[period] = (value, published_at)
    return [(period, value, stamp) for (period, stamp), value in rows.items()]


def path_for(data: Path, series_id: str, fetched_at: datetime) -> Path:
    return data / "observations" / series_id / f"{fetched_at:%Y%m%dT%H%M%S%f}.parquet"


def previous_fetch(data: Path, series_id: str) -> datetime | None:
    """When the newest ingested payload of a series was fetched."""
    names = (p.stem for p in (data / "observations" / series_id).glob("*.parquet"))
    newest = max(names, default=None)
    return datetime.strptime(newest, "%Y%m%dT%H%M%S%f") if newest else None


def latest(data: Path, series_id: str) -> Latest:
    folder = data / "observations" / series_id
    if not any(folder.glob("*.parquet")):
        return {}
    # A window, not arg_max: arg_max skips null values, which would hide a withdrawal.
    rows = duckdb.execute(
        "select period, value, published_at from read_parquet(?) "
        "qualify row_number() over (partition by period order by published_at desc, fetched_at desc) = 1",
        [f"{folder.as_posix()}/*.parquet"],
    ).fetchall()
    return {period: (value, published_at) for period, value, published_at in rows}


def append(
    data: Path,
    series_id: str,
    source: str,
    fetched_at: datetime,
    payload_hash: str,
    rows: list[Row],
    origin: str = "observed",
) -> None:
    target = path_for(data, series_id, fetched_at)
    if target.exists():
        raise FileExistsError(f"{target} is already written and is never rewritten")
    target.parent.mkdir(parents=True, exist_ok=True)
    records = [
        {
            "series_id": series_id,
            "source": source,
            "period": period,
            "value": value,
            "published_at": published_at,
            "fetched_at": fetched_at,
            "payload_hash": payload_hash,
            # "observed": we saw it ourselves. "source_history": the source's own past editions.
            "vintage_origin": origin,
        }
        for period, value, published_at in rows
    ]
    partial = target.with_suffix(".partial")
    pq.write_table(pa.Table.from_pylist(records, schema=SCHEMA), partial)
    partial.replace(target)
