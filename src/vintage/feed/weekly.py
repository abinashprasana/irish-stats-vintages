"""Write feed/YYYY-Www.json and .md for one ISO week.

The output depends only on the stored data and the week asked for, so running it twice
gives identical files. Run with: python -m vintage.feed.weekly [YYYY-Www]
With no week, every finished week that has no file yet is written.
"""

import json
import sys
from datetime import UTC, date, datetime, time, timedelta
from itertools import groupby
from pathlib import Path

from vintage import config, db

# How many individual changes the Markdown lists per series. The JSON always has all of them.
SHOWN = 10
FOLDER = config.ROOT / "feed"


def default_week(today: date) -> str:
    """The last week that has fully ended. GitHub can start the Monday run a day late, so
    counting back to the previous Sunday keeps a Tuesday run on the same week."""
    year, week, _ = (today - timedelta(days=today.isoweekday())).isocalendar()
    return f"{year}-W{week:02d}"


def bounds(week: str) -> tuple[datetime, datetime]:
    year, number = week.split("-W")
    start = datetime.combine(date.fromisocalendar(int(year), int(number), 1), time.min)
    return start, start + timedelta(days=7)


def build(week: str) -> dict:
    start, end = bounds(week)
    return {
        "week": week,
        "from": start.date().isoformat(),
        "to": (end - timedelta(days=1)).date().isoformat(),
        "changes": db.changes(start, end),
        "first_captured": db.first_captured(start, end),
        "retired_or_replaced": db.churn(),
    }


def number(value: float | None) -> str:
    return "no value" if value is None else f"{value:,.10g}"


def describe(change: dict) -> str:
    text = what_changed(change)
    if change["within_rounding"]:
        text += ". The source's rounding alone could explain this"
    if change["late"]:
        text += f". Published {change['published_at']:%d %b %Y}, captured late"
    return text


def what_changed(change: dict) -> str:
    if change["change_type"] == "new":
        return f"{change['period']}: first value {number(change['value'])}"
    if change["change_type"] == "first_held":
        return (
            f"{change['period']}: {number(change['value'])}, first held here. Published in an "
            "earlier release this archive has no copy of"
        )
    if change["change_type"] == "withdrawn":
        return f"{change['period']}: withdrawn, was {number(change['previous_value'])}"
    held = change["previous_published_at"]
    since = f" (held since {held:%d %b %Y})" if held else ""
    return (
        f"{change['period']}: revised from {number(change['previous_value'])}{since} "
        f"to {number(change['value'])}"
    )


def render(feed: dict) -> str:
    lines = [
        f"# What changed in week {feed['week']}",
        "",
        (
            f"Changes the sources published from {feed['from']} to {feed['to']}, UTC. A revision is "
            "compared with the last version this archive holds, which can be several releases older."
        ),
        "",
    ]
    if not feed["changes"]:
        lines += ["No published figure changed this week.", ""]
    by_series = sorted(feed["changes"], key=lambda c: c["series_id"])
    for _, group in groupby(by_series, key=lambda c: c["series_id"]):
        found = list(group)
        kinds = [c["change_type"] for c in found]
        counts = ", ".join(
            f"{kinds.count(k)} {k.replace('_', ' ')}"
            for k in ("new", "first_held", "revised", "withdrawn")
            if k in kinds
        )
        lines += [
            f"## {found[0]['title']}",
            "",
            f"Periods: {counts}. Unit: {found[0]['unit']}.",
            "",
        ]
        # Revisions and withdrawals first, then the newest periods.
        found.sort(key=lambda c: c["period"], reverse=True)
        found.sort(key=lambda c: c["change_type"] in ("new", "first_held"))
        lines += [f"* {describe(c)}" for c in found[:SHOWN]]
        if len(found) > SHOWN:
            lines.append(f"* and {len(found) - SHOWN} more in the JSON file")
        lines.append("")
    if feed["first_captured"]:
        lines += ["## Record started this week", ""]
        lines += [f"* {series_id}" for series_id in feed["first_captured"]]
        lines.append("")
    lines += ["## Retired and replaced series", ""]
    for entry in feed["retired_or_replaced"]:
        successor = f" by {entry['replaced_by']}" if entry["replaced_by"] else ""
        lines.append(f"* {entry['series_id']}: {entry['status']}{successor}. {entry['why']}")
    return "\n".join(lines) + "\n"


def write(week: str, folder: Path = FOLDER) -> Path:
    feed = build(week)
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{week}.json"
    text = json.dumps(feed, indent=2, default=lambda moment: moment.isoformat())
    target.write_text(text + "\n", encoding="utf-8", newline="\n")
    target.with_suffix(".md").write_text(render(feed), encoding="utf-8", newline="\n")
    return target


def write_missing(folder: Path = FOLDER, today: date | None = None) -> list[Path]:
    """Write every finished week that has no feed, so a run GitHub drops is made up later."""
    [row] = db.query(
        "select min(fetched_at) as first from vintages where vintage_origin='observed'"
    )
    if row["first"] is None:
        return []
    last, _ = bounds(default_week(today or datetime.now(UTC).date()))
    day = row["first"].date()
    written = []
    while day < (last + timedelta(days=7)).date():
        year, number, _ = day.isocalendar()
        week = f"{year}-W{number:02d}"
        if not (folder / f"{week}.json").exists():
            written.append(write(week, folder))
        day += timedelta(days=7)
    return written


if __name__ == "__main__":
    print(write(sys.argv[1]) if len(sys.argv) > 1 else write_missing())
