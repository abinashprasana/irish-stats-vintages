"""Turn stored raw responses into observations, oldest first."""

import gzip
import json
from datetime import UTC, datetime
from pathlib import Path

import pandera.errors
import pyarrow as pa
import pyarrow.parquet as pq

from vintage import SchemaError, config, utc_naive
from vintage.capture import read_state
from vintage.parse.jsonstat import parse_table
from vintage.parse.oecd import parse_editions
from vintage.parse.sdmx_csv import parse_series
from vintage.store import observations
from vintage.store.schema import HISTORY, PARSED


def manifest(data: Path, source: str, code: str) -> list[dict]:
    path = data / "raw" / source / "manifest.jsonl"
    if not path.exists():
        return []
    entries = map(json.loads, path.read_text(encoding="utf-8").splitlines())
    return [e for e in entries if e["code"] == code]


def ingest_series(data: Path, entry: dict) -> int:
    """Append every stored payload not yet ingested. Return the number of rows added.

    A payload that cannot be read is passed over if a later one can, so one bad answer does not
    hold up the series. If none can, the last problem is raised. Payloads older than the newest
    one ingested are never applied, as their values would look newer than they are.
    """
    added, problem = 0, None
    for payload in manifest(data, entry["source"], entry["code"]):
        fetched_at = utc_naive(datetime.fromisoformat(payload["fetched_at"]))
        previous_fetch = observations.previous_fetch(data, entry["id"])
        if previous_fetch and fetched_at <= previous_fetch:
            continue
        try:
            rows = read_payload(data, entry, payload, fetched_at, previous_fetch)
        # OSError covers a raw file that is missing or not valid gzip.
        except (ValueError, pandera.errors.SchemaError, OSError) as error:
            problem = error
            continue
        problem = None
        origin = "source_history" if entry["source"] == "oecd" else "observed"
        observations.append(
            data, entry["id"], entry["source"], fetched_at, payload["sha256"], rows, origin
        )
        added += len(rows)
    if problem:
        raise SchemaError(str(problem)) from problem
    return added


def read_payload(
    data: Path, entry: dict, payload: dict, fetched_at: datetime, previous_fetch: datetime | None
) -> list[observations.Row]:
    """The rows one stored payload adds."""
    body = gzip.decompress((data / payload["path"]).read_bytes())
    latest = observations.latest(data, entry["id"])
    if entry["source"] == "oecd":
        parsed = HISTORY.validate(parse_editions(body, entry["transform"], entry.get("decimals")))
        found = [(p, v, s.to_pydatetime()) for p, v, s in parsed.itertuples(index=False)]
        return observations.history_rows(latest, found, fetched_at, previous_fetch)
    if entry["source"] == "cso":
        parsed = parse_table(
            body, entry["dimensions"], entry["unit"], tuple(entry.get("unit_aliases", ()))
        )
    else:
        parsed = parse_series(body, entry["unit"], fetched_at)
    PARSED.validate(parsed)
    found = [(p, v, s.to_pydatetime()) for p, v, s in parsed.itertuples(index=False)]
    held = sum(value is not None for value, _ in latest.values())
    rows = observations.new_rows(latest, found, fetched_at, previous_fetch)
    withdrawn = sum(value is None for _, value, _ in rows)
    if withdrawn > held / 2:
        # Rows are never deleted, so a cut off answer must not be stored as withdrawals.
        raise SchemaError(f"{withdrawn} of {held} periods held are gone from the answer")
    return rows


def ingest(data: Path = config.DATA, series: list[dict] | None = None) -> dict:
    series = config.series() if series is None else series
    now = datetime.now(UTC)
    run = {"source": "ingest", "at": now.isoformat(), "appended": {}, "errors": []}
    for entry in series:
        if entry["status"] != "active":
            continue
        try:
            run["appended"][entry["id"]] = ingest_series(data, entry)
        except SchemaError as error:
            run["errors"].append({"code": entry["id"], "error": str(error)[:500]})
    export_series(data, series)
    with (data / "runs.jsonl").open("a", encoding="utf-8") as runs:
        runs.write(json.dumps(run) + "\n")
    return run


def last_seen(data: Path, entry: dict) -> datetime | None:
    """When the source was last successfully asked about this series."""
    state = read_state(data, entry["source"])
    table = state["tables"].get(entry["code"])
    if not table:
        return None
    stamps = [state.get("checked_at"), table.get("fetched_at")]
    return max((utc_naive(datetime.fromisoformat(s)) for s in stamps if s), default=None)


def export_series(data: Path, series: list[dict]) -> None:
    """Write the series list where dbt can read it. Derived from config, so not committed."""
    columns = ["source", "code", "title", "unit", "frequency", "status", "replaced_by", "why"]
    records = [
        {"series_id": s["id"], "last_seen": last_seen(data, s)}
        | {c: (s.get(c) or "").strip() or None for c in columns}
        | {"rounding": s.get("rounding", 0.0)}
        for s in series
    ]
    schema = pa.schema(
        [("series_id", pa.string()), ("last_seen", pa.timestamp("us"))]
        + [(c, pa.string()) for c in columns]
        + [("rounding", pa.float64())]
    )
    data.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(records, schema=schema), data / "series.parquet")


if __name__ == "__main__":
    # Used when building the database by hand or into the container image.
    print(json.dumps(ingest()))
