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
    """Append every stored payload not yet ingested. Return the number of rows added."""
    added = 0
    for payload in manifest(data, entry["source"], entry["code"]):
        fetched_at = utc_naive(datetime.fromisoformat(payload["fetched_at"]))
        if observations.path_for(data, entry["id"], fetched_at).exists():
            continue
        body = gzip.decompress((data / payload["path"]).read_bytes())
        if entry["source"] == "oecd":
            parsed = parse_editions(body, entry["transform"], entry.get("decimals"))
            HISTORY.validate(parsed)
            rows = observations.history_rows(
                observations.latest(data, entry["id"]),
                [(p, v, s.to_pydatetime()) for p, v, s in parsed.itertuples(index=False)],
                fetched_at,
                observations.previous_fetch(data, entry["id"]),
            )
            observations.append(
                data, entry["id"], "oecd", fetched_at, payload["sha256"], rows, "source_history"
            )
            added += len(rows)
            continue
        if entry["source"] == "cso":
            parsed = parse_table(
                body, entry["dimensions"], entry["unit"], tuple(entry.get("unit_aliases", ()))
            )
        else:
            parsed = parse_series(body, entry["unit"], fetched_at)
        PARSED.validate(parsed)
        rows = observations.new_rows(
            observations.latest(data, entry["id"]),
            [(p, v, s.to_pydatetime()) for p, v, s in parsed.itertuples(index=False)],
            fetched_at,
            observations.previous_fetch(data, entry["id"]),
        )
        observations.append(data, entry["id"], entry["source"], fetched_at, payload["sha256"], rows)
        added += len(rows)
    return added


def ingest(data: Path = config.DATA, series: list[dict] | None = None) -> dict:
    series = config.series() if series is None else series
    now = datetime.now(UTC)
    run = {"source": "ingest", "at": now.isoformat(), "appended": {}, "errors": []}
    for entry in series:
        if entry["status"] != "active":
            continue
        try:
            run["appended"][entry["id"]] = ingest_series(data, entry)
        # OSError covers a raw file that is missing or not valid gzip.
        except (SchemaError, pandera.errors.SchemaError, OSError) as error:
            # The series stops here so that later payloads are not applied out of order.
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
