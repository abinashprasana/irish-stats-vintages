"""CSO PxStat. The collection says what changed, the dataset call returns one table."""

import json
from datetime import date, datetime

from vintage.sources.http import Client

BASE = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API"


class SchemaError(ValueError):
    """The source answered, but not with the shape this project relies on."""


def timestamp(text: str) -> datetime:
    # The collection writes ...:00Z and the dataset writes ...:00.000Z for the same moment.
    return datetime.fromisoformat(text)


def changed_since(client: Client, since: date) -> dict[str, datetime]:
    """Map matrix code to `updated` for every table updated since a date."""
    # About 7 MB for two weeks of updates, which is fine to parse in memory.
    response = client.get(f"{BASE}.ReadCollection/{since.isoformat()}")
    response.raise_for_status()
    items = response.json()["link"]["item"]
    return {
        item["extension"]["matrix"]: timestamp(item["updated"])
        for item in items
        if item.get("updated")
    }


def dataset(client: Client, matrix: str) -> bytes:
    # Built from the matrix code. The `href` fields in the collection are not used.
    response = client.get(f"{BASE}.ReadDataset/{matrix}/JSON-stat/2.0/en")
    response.raise_for_status()
    return response.content


def check(body: bytes, selections: list[dict[str, str]]) -> datetime:
    """Return the table's `updated` time. Raise if a configured series is no longer there."""
    try:
        data = json.loads(body)
        if data["class"] != "dataset":
            raise SchemaError(f"class is {data['class']!r}, not 'dataset'")
        time_dim = data["role"]["time"][0]
        expected = set(data["id"]) - {time_dim}
        for selection in selections:
            if set(selection) != expected:
                raise SchemaError(f"dimensions are {sorted(expected)}, config {sorted(selection)}")
            for dimension, code in selection.items():
                if code not in data["dimension"][dimension]["category"]["index"]:
                    raise SchemaError(f"code {code!r} is not in dimension {dimension}")
        return timestamp(data["updated"])
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as error:
        raise SchemaError(f"{type(error).__name__}: {error}") from error
