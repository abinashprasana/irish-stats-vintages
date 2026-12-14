"""One series out of an ECB csvdata response with history."""

import csv
import io
import math
from datetime import datetime

import pandas as pd

from vintage import SchemaError, parse, utc_naive


def parse_series(body: bytes, unit: str, fetched_at: datetime | None = None) -> pd.DataFrame:
    """One row per period: the current value, or empty if the period only has a Delete row.

    A Delete row carries VALID_TO and no value. Reading it as "withdrawn at VALID_TO" is
    unverified. No superseded values have been seen (see docs/GATE_RESULTS.md).
    Responses without ACTION and VALID_FROM (the API since about 10 December 2026) carry no
    date of their own, so every value is dated at `fetched_at`.
    """
    current: dict[str, tuple[float, datetime]] = {}
    deleted: dict[str, tuple[float, datetime]] = {}
    reader = csv.DictReader(io.StringIO(body.decode("utf-8-sig")))
    dated = "ACTION" in (reader.fieldnames or [])
    if not dated and fetched_at is None:
        raise SchemaError("no validity dates in the response and no fetch time to use")
    try:
        for row in reader:
            if dated and row["ACTION"] == "Delete":
                stamp = utc_naive(datetime.fromisoformat(row["VALID_TO"]))
                deleted[row["TIME_PERIOD"]] = (math.nan, stamp)
                continue
            if row["UNIT"] != unit:
                raise SchemaError(f"unit is {row['UNIT']!r}, config says {unit!r}")
            if row["TIME_PERIOD"] in current:
                raise SchemaError(f"two current rows for {row['TIME_PERIOD']}")
            value = float(row["OBS_VALUE"]) if row["OBS_VALUE"] else math.nan
            stamp = utc_naive(datetime.fromisoformat(row["VALID_FROM"])) if dated else fetched_at
            current[row["TIME_PERIOD"]] = (value, stamp)
    except SchemaError:
        raise
    except (KeyError, ValueError) as error:
        raise SchemaError(f"{type(error).__name__}: {error}") from error
    merged = sorted((deleted | current).items())
    return parse.frame(
        [p for p, _ in merged], [v for _, (v, _) in merged], [s for _, (_, s) in merged]
    )
