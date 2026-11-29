"""ECB Data Portal series as CSV."""

import csv
import io
from datetime import datetime

from vintage.sources.cso import SchemaError
from vintage.sources.http import Client

BASE = "https://data-api.ecb.europa.eu/service/data"
REQUIRED = {"KEY", "TIME_PERIOD", "OBS_VALUE", "ACTION", "VALID_FROM", "VALID_TO"}


def history(client: Client, code: str) -> bytes:
    """Fetch every row for a series code such as HICP.M.IE.N.000000.4D0.ANR.

    The full series is fetched each time. `updatedAfter` was tested at the Stage 0 gate:
    its rows carry no VALID_FROM, so they cannot say when a value took effect.
    """
    flow, key = code.split(".", 1)
    response = client.get(f"{BASE}/{flow}/{key}", {"includeHistory": "true", "format": "csvdata"})
    response.raise_for_status()
    return response.content


def check(body: bytes, code: str) -> datetime:
    """Return the latest VALID_FROM. Raise if the columns or the series changed."""
    reader = csv.DictReader(io.StringIO(body.decode("utf-8-sig")))
    missing = REQUIRED - set(reader.fieldnames or [])
    if missing:
        raise SchemaError(f"missing columns {sorted(missing)}")
    rows = list(reader)
    keys = {row["KEY"] for row in rows}
    if keys != {code}:
        raise SchemaError(f"expected series {code}, got {sorted(keys)}")
    stamps = [datetime.fromisoformat(row["VALID_FROM"]) for row in rows if row["VALID_FROM"]]
    if not stamps:
        raise SchemaError("no VALID_FROM on any row")
    return max(stamps)
