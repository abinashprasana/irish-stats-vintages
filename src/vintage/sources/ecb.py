"""ECB Data Portal series as CSV."""

import csv
import io
from datetime import datetime

from vintage import SchemaError
from vintage.sources.http import Client

BASE = "https://data-api.ecb.europa.eu/service/data"
REQUIRED = {"KEY", "TIME_PERIOD", "OBS_VALUE"}
# Until about 10 December 2026, includeHistory=true added these. Since then the API leaves them
# out in every format, so values are dated when this archive fetched them.
HISTORY = {"ACTION", "VALID_FROM", "VALID_TO"}


def history(client: Client, code: str) -> bytes:
    """Fetch every row for a series code such as HICP.M.IE.N.000000.4D0.ANR.

    The full series is fetched each time. `updatedAfter` was tested at the Stage 0 gate:
    its rows carry no VALID_FROM, so they cannot say when a value took effect.
    """
    flow, key = code.split(".", 1)
    response = client.get(f"{BASE}/{flow}/{key}", {"includeHistory": "true", "format": "csvdata"})
    response.raise_for_status()
    return response.content


def check(body: bytes, code: str) -> datetime | None:
    """Return the latest VALID_FROM, or None if the response has no validity dates.

    Raise if the columns or the series changed.
    """
    reader = csv.DictReader(io.StringIO(body.decode("utf-8-sig")))
    columns = set(reader.fieldnames or [])
    missing = REQUIRED - columns
    if missing:
        raise SchemaError(f"missing columns {sorted(missing)}")
    rows = list(reader)
    keys = {row["KEY"] for row in rows}
    if keys != {code}:
        raise SchemaError(f"expected series {code}, got {sorted(keys)}")
    if not HISTORY <= columns:
        return None
    stamps = [datetime.fromisoformat(row["VALID_FROM"]) for row in rows if row["VALID_FROM"]]
    if not stamps:
        raise SchemaError("no VALID_FROM on any row")
    return max(stamps)
