"""Read only access to the DuckDB file that dbt builds. The API and the feed use this."""

import os
from datetime import UTC, datetime
from pathlib import Path

import duckdb

from vintage import config


def path() -> Path:
    return Path(os.environ.get("VINTAGE_DATA") or config.DATA) / "vintage.duckdb"


def query(sql: str, parameters: list | None = None) -> list[dict]:
    """Rows as dicts. Stored times are UTC without a zone, so the zone is put back here."""
    with duckdb.connect(str(path()), read_only=True) as connection:
        cursor = connection.execute(sql, parameters or [])
        columns = [column[0] for column in cursor.description]
        return [
            {
                name: value.replace(tzinfo=UTC) if isinstance(value, datetime) else value
                for name, value in zip(columns, row, strict=True)
            }
            for row in cursor.fetchall()
        ]


def changes(since: datetime, until: datetime | None = None) -> list[dict]:
    """Changes the sources published between two UTC times.

    Windowed on publication, not on when this archive noticed: changes found by comparing an old
    archived copy with a new capture happened some time in between, not in the week we saw them.
    Each series' first capture is left out, as it is where the record starts.
    """
    return query(
        "select d.series_id, c.title, c.unit, d.period, d.change_type, d.previous_value, "
        "d.previous_published_at, "
        "d.value, d.published_at, d.fetched_at "
        "from mart_release_diff as d join mart_series_catalogue as c using (series_id) "
        "where not d.is_first_capture and d.published_at >= ? and d.published_at < ? "
        "order by d.published_at, d.series_id, d.period",
        [since, until or datetime.max],
    )


def first_captured(since: datetime, until: datetime | None = None) -> list[str]:
    rows = query(
        "select series_id from mart_series_catalogue "
        "where first_seen >= ? and first_seen < ? order by series_id",
        [since, until or datetime.max],
    )
    return [row["series_id"] for row in rows]


def churn() -> list[dict]:
    """Series that are no longer captured, with the recorded reason."""
    return query(
        "select series_id, title, status, replaced_by, why from mart_series_catalogue "
        "where status <> 'active' order by series_id"
    )
