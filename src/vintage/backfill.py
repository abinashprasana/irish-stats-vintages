"""Past CSO releases kept by the Internet Archive's Wayback Machine, loaded once.

The CSO's public API serves only the live version of a table. When the Wayback Machine
happened to save a copy of a table's API answer, that copy is the table as the CSO published
it then, with the CSO's own `updated` time inside. Each copy is stored as raw evidence and
loaded with vintage_origin "web_archive".

Run with: python -m vintage.backfill
"""

import json
import math
import sys
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pandera.errors

from vintage import SchemaError, config, utc_naive
from vintage.parse.jsonstat import parse_table
from vintage.sources.http import Client
from vintage.store import observations, raw
from vintage.store.schema import PARSED

CDX = "https://web.archive.org/cdx/search/cdx"
TABLE = "ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{code}/JSON-stat/"


def copies(client: Client, code: str) -> list[tuple[str, str]]:
    """Every saved JSON-stat answer for a table, as (timestamp, address), oldest first."""
    response = client.get(
        CDX,
        {
            "url": TABLE.format(code=code) + "*",
            "output": "json",
            "fl": "timestamp,original",
            "filter": "statuscode:200",
            "collapse": "digest",
        },
    )
    response.raise_for_status()
    rows = response.json()[1:] if response.content.strip() else []
    return sorted((timestamp, original) for timestamp, original in rows)


def archived_at(timestamp: str) -> datetime:
    return datetime.strptime(timestamp, "%Y%m%d%H%M%S").replace(tzinfo=UTC)


def load_series(client: Client, data: Path, entry: dict, run: dict) -> None:
    held = {}
    for timestamp, original in copies(client, entry["code"]):
        seen = archived_at(timestamp)
        target = observations.path_for(data, entry["id"], utc_naive(seen))
        if target.exists():
            continue
        response = client.get(f"https://web.archive.org/web/{timestamp}id_/{original}")
        if response.status_code != 200:
            run["skipped"].append(
                {"code": entry["code"], "copy": timestamp, "why": response.status_code}
            )
            continue
        body = response.content
        try:
            parsed = PARSED.validate(
                parse_table(
                    body, entry["dimensions"], entry["unit"], tuple(entry.get("unit_aliases", ()))
                )
            )
        except (SchemaError, pandera.errors.SchemaError) as error:
            # An old copy can predate a dimension or unit the config uses, so it is not loaded.
            run["skipped"].append(
                {"code": entry["code"], "copy": timestamp, "why": str(error)[:200]}
            )
            continue
        released = parsed["published_at"].iloc[0].to_pydatetime()
        # Two copies of the same release add nothing. Keep the earlier one, and mark the later
        # one as done with an empty file so a rerun does not load it.
        if released in held:
            observations.append(
                data, entry["id"], "cso", utc_naive(seen), "duplicate", [], "web_archive"
            )
            continue
        held[released] = timestamp
        digest = raw.save(data, "web_archive", entry["code"], body, "json", seen, None)
        rows = [
            (period, value, min(stamp.to_pydatetime(), utc_naive(seen)))
            for period, value, stamp in parsed.itertuples(index=False)
            if not math.isnan(value)  # an archived copy is evidence of values, not of gaps
        ]
        observations.append(data, entry["id"], "cso", utc_naive(seen), digest, rows, "web_archive")
        run["loaded"].append(
            {"code": entry["code"], "copy": timestamp, "released": released.isoformat()}
        )


def backfill(
    data: Path = config.DATA, series: list[dict] | None = None, client: Client | None = None
) -> dict:
    series = config.series() if series is None else series
    # The Wayback Machine asks for gentle use, so requests are at least two seconds apart.
    client = client or Client(min_gap=2.0)
    run = {
        "source": "web_archive",
        "at": datetime.now(UTC).isoformat(),
        "loaded": [],
        "skipped": [],
        "errors": [],
    }
    for entry in series:
        if entry["source"] != "cso" or entry["status"] != "active":
            continue
        try:
            load_series(client, data, entry, run)
        except (httpx.HTTPError, ValueError) as error:
            run["errors"].append({"code": entry["code"], "error": str(error)[:300]})
    with (data / "runs.jsonl").open("a", encoding="utf-8") as runs:
        runs.write(json.dumps(run) + "\n")
    return run


if __name__ == "__main__":
    result = backfill()
    print(json.dumps({k: len(v) if isinstance(v, list) else v for k, v in result.items()}))
    sys.exit(1 if result["errors"] else 0)
