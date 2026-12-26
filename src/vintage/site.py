"""Write the files the website reads, so that it opens without waiting for the API to wake.

Everything goes through the API's own functions and response models, so the site and the API
cannot disagree. Run with: python -m vintage.site web/public/data
"""

import json
import sys
from datetime import UTC, datetime, time, timedelta
from pathlib import Path

from vintage import db
from vintage.api import app as api
from vintage.api import models

# The page lists a week of changes. A few weeks are written so that a late build is not empty.
CHANGES = timedelta(days=28)


def write(folder: Path, name: str, content: object) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    text = json.dumps(content, separators=(",", ":"), ensure_ascii=False)
    (folder / f"{name}.json").write_text(text, encoding="utf-8", newline="\n")


def export(folder: Path) -> list[str]:
    """Write one file for each series and one for the rest. Return the ids of the series."""
    catalogue = [models.Series(**row).model_dump(mode="json") for row in api.series()]
    held = [s["series_id"] for s in catalogue if s["data_status"]]
    for series_id in held:
        vintages = models.History(**api.history(series_id)).model_dump(mode="json")["vintages"]
        # Rows, not objects: the same few keys thousands of times would be most of the file.
        rows = [[v["period"], v["value"], v["published_at"], v["vintage_origin"]] for v in vintages]
        write(folder, series_id, rows)
    since = datetime.combine(datetime.now(UTC).date() - CHANGES, time.min)
    write(
        folder,
        "archive",
        {
            "built_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "summary": models.Health(**api.health()).model_dump(mode="json"),
            "series": catalogue,
            "revisions": {
                s: models.Revisions(**api.revisions(s)).model_dump(mode="json") for s in held
            },
            "changes": [models.Change(**c).model_dump(mode="json") for c in db.changes(since)],
        },
    )
    return held


if __name__ == "__main__":
    print(export(Path(sys.argv[1])))
