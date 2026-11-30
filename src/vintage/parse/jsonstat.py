"""One series out of a CSO JSON-stat 2.0 table."""

import json
import math
from datetime import datetime

import pandas as pd

from vintage import SchemaError, parse, utc_naive


def period(code: str, time_dimension: str) -> str:
    """CSO writes 202610 for a month and 20262 for a quarter."""
    if time_dimension.endswith("(M1)") and len(code) == 6:
        return f"{code[:4]}-{code[4:]}"
    if time_dimension.endswith("(Q1)") and len(code) == 5:
        return f"{code[:4]}-Q{code[4]}"
    raise SchemaError(f"unexpected period {code!r} for {time_dimension}")


def positions(category: dict) -> dict[str, int]:
    index = category["index"]
    return {code: i for i, code in enumerate(index)} if isinstance(index, list) else index


def from_version_1(data: dict) -> dict:
    """JSON-stat 1.0, found in older archived copies, rearranged into the 2.0 layout.

    1.0 wraps the table in "dataset", keeps id, size and role inside "dimension", and names
    the unit label "base" instead of "label".
    """
    table = data["dataset"]
    dimension = table["dimension"]
    for name in dimension["id"]:
        for unit in dimension[name]["category"].get("unit", {}).values():
            unit.setdefault("label", unit.get("base"))
    return {
        "class": "dataset",
        "id": dimension["id"],
        "size": dimension["size"],
        "role": dimension["role"],
        "dimension": {name: dimension[name] for name in dimension["id"]},
        "updated": table["updated"],
        "value": table["value"],
    }


def parse_table(
    body: bytes, selection: dict[str, str], unit: str, aliases: tuple[str, ...] = ()
) -> pd.DataFrame:
    try:
        data = json.loads(body)
        if "dataset" in data:
            data = from_version_1(data)
        time_dimension = data["role"]["time"][0]
        published = utc_naive(datetime.fromisoformat(data["updated"]))
        offset, time_stride, stride = 0, 1, 1
        units = []
        # Values are stored row major over `id`, so walk the dimensions from the last.
        for name, size in zip(reversed(data["id"]), reversed(data["size"]), strict=True):
            category = data["dimension"][name]["category"]
            if name == time_dimension:
                time_stride = stride
                times = positions(category)
            else:
                code = selection[name]
                offset += positions(category)[code] * stride
                if code in category.get("unit", {}):
                    units.append(category["unit"][code].get("label"))
            stride *= size
        # A change of unit is how a rebased index shows up. Stop rather than mix the two.
        # aliases: earlier wordings of the same unit, named in config/series.yaml.
        if len(units) != 1 or units[0] not in (unit, *aliases):
            raise SchemaError(f"unit is {units}, config says {unit!r}")

        values = data["value"]
        periods, found = [], []
        for code, i in sorted(times.items(), key=lambda item: item[1]):
            at = offset + i * time_stride
            value = values.get(str(at)) if isinstance(values, dict) else values[at]
            periods.append(period(code, time_dimension))
            found.append(math.nan if value is None else float(value))
    except SchemaError:
        raise
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise SchemaError(f"{type(error).__name__}: {error}") from error
    return parse.frame(periods, found, [published] * len(periods))
