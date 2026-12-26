"""Every published version of one OECD series, from its editions.

Each edition is a full snapshot, and every value in it is returned. Dropping the values that
repeat an earlier edition is left to the store, which knows what is already held: a value that
changes and changes back inside one edition's month looks like a repeat from here.

transform "growth" compares each period with the previous one inside the same edition. Index
rebases and the yearly re-referencing of volume figures move a whole edition by the same ratio,
which growth cancels out, so they do not look like revisions.
"""

from collections import defaultdict

import pandas as pd

from vintage import SchemaError, parse, utc_naive
from vintage.sources.oecd import edition_end, rows


def previous(period: str) -> str:
    year, part = period.split("-")
    if part.startswith("Q"):
        quarter = int(part[1:])
        return f"{int(year) - 1}-Q4" if quarter == 1 else f"{year}-Q{quarter - 1}"
    month = int(part)
    return f"{int(year) - 1}-12" if month == 1 else f"{year}-{month - 1:02d}"


def parse_editions(body: bytes, transform: str, decimals: int | None = None) -> pd.DataFrame:
    editions: dict[str, dict[str, float]] = defaultdict(dict)
    try:
        for row in rows(body):
            if row["OBS_VALUE"]:
                # The CSV carries float noise such as 4.09999999999999. DECIMALS says the precision.
                value = round(float(row["OBS_VALUE"]), int(row["DECIMALS"] or 0))
                editions[row["EDITION"]][row["TIME_PERIOD"]] = value
    except (KeyError, ValueError) as error:
        raise SchemaError(f"{type(error).__name__}: {error}") from error

    if transform == "growth":
        editions = {
            edition: {
                period: round((value / values[previous(period)] - 1) * 100, decimals)
                for period, value in values.items()
                if values.get(previous(period))
            }
            for edition, values in editions.items()
        }
    elif transform != "level":
        raise SchemaError(f"unknown transform {transform!r}")

    found = sorted(
        (period, utc_naive(edition_end(edition)), value)
        for edition, values in editions.items()
        for period, value in values.items()
    )
    return parse.frame([p for p, _, _ in found], [v for _, _, v in found], [s for _, s, _ in found])
