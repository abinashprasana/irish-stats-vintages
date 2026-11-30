"""OECD Main Economic Indicators revisions database: every monthly edition of a series.

The OECD publishes the month of each edition, not the day. An edition's values are dated at the
end of that month, so a value can only ever look known later than it was, never earlier.
"""

import csv
import io
from datetime import UTC, datetime, timedelta

from vintage import SchemaError
from vintage.sources.http import Client

BASE = (
    "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES_REVISIONS@DF_STES_REVISIONS,4.0"
)
KEY = ["REF_AREA", "FREQ", "MEASURE", "UNIT_MEASURE", "ACTIVITY"]
REQUIRED = {*KEY, "EDITION", "TIME_PERIOD", "OBS_VALUE", "DECIMALS"}


def edition_end(edition: str) -> datetime:
    """'202611' to the last moment of November 2026, UTC."""
    year, month = int(edition[:4]), int(edition[4:])
    first_of_next = datetime(year + month // 12, month % 12 + 1, 1, tzinfo=UTC)
    return first_of_next - timedelta(seconds=1)


def history(client: Client, code: str, start: str) -> bytes:
    """Every edition of one series, such as IRL.M.UNEMP.PT_LF._T, from a start period."""
    response = client.get(f"{BASE}/{code}.", {"startPeriod": start, "format": "csvfile"})
    response.raise_for_status()
    return response.content


def rows(body: bytes) -> list[dict]:
    reader = csv.DictReader(io.StringIO(body.decode("utf-8-sig")))
    missing = REQUIRED - set(reader.fieldnames or [])
    if missing:
        raise SchemaError(f"missing columns {sorted(missing)}")
    return list(reader)


def check(body: bytes, code: str) -> datetime:
    """Return the end of the newest edition. Raise if the series or columns changed."""
    found = rows(body)
    keys = {".".join(row[k] for k in KEY) for row in found}
    if keys != {code}:
        raise SchemaError(f"expected series {code}, got {sorted(keys)}")
    return edition_end(max(row["EDITION"] for row in found))
