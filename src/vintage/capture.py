"""Fetch what changed at one source, store it, and record what happened.

State is one small JSON file per source, so that a change shows up in git and no two
sources write to the same file.
"""

import json
import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

from vintage import config
from vintage.sources import cso, ecb, oecd
from vintage.sources.http import Client
from vintage.store import raw

log = logging.getLogger("vintage.capture")

# ValueError covers SchemaError, and an answer that is not text or holds an unreadable date. One
# source's bad answer must not end the run, or the other sources' answers are not loaded.
FAILURES = (httpx.HTTPError, ValueError)

# The CSO's list of changes is trusted to say what to fetch, but a table is fetched again after
# this long even if it is not listed, so a figure changed without a new timestamp is still found.
RECHECK = timedelta(days=7)


def read_state(data: Path, source: str) -> dict:
    path = data / "state" / f"{source}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"tables": {}}


def write_state(data: Path, source: str, state: dict) -> None:
    path = data / "state" / f"{source}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def store_table(
    data: Path, source: str, code: str, body: bytes, check, state: dict, now: datetime, run: dict
) -> None:
    """Save first, check second: a response with a surprising shape is still evidence."""
    known = state["tables"].setdefault(code, {})
    digest = raw.save(
        data, source, code, body, "json" if source == "cso" else "csv", now, known.get("sha256")
    )
    new = digest != known.get("sha256")
    known["sha256"] = digest
    # If this raises, `updated` stays old, so the table is fetched and reported again next run.
    updated = check(body)
    if updated:
        known["updated"] = updated.isoformat()
    elif new or "updated" not in known:
        # No timestamp from the source. Only a different answer counts as an update, or a
        # series that has stopped would look fresh every day.
        known["updated"] = now.isoformat()
    known["fetched_at"] = now.isoformat()
    run["stored" if new else "unchanged"].append(code)


def capture_cso(client: Client, data: Path, series: list[dict], now: datetime, run: dict) -> None:
    wanted: dict[str, list[dict]] = {}
    for entry in series:
        wanted.setdefault(entry["code"], []).append(entry["dimensions"])
    state = read_state(data, "cso")
    known = state["tables"]

    todo = [code for code in wanted if "updated" not in known.get(code, {})]
    if len(todo) < len(wanted):
        # Two days of overlap, in case the filter date is read in another time zone.
        # checked_at is missing if the first run had a failure, so fall back to the oldest fetch.
        last = state.get("checked_at") or min(
            t["fetched_at"] for t in known.values() if "updated" in t
        )
        since = datetime.fromisoformat(last).date() - timedelta(days=2)
        try:
            changed = cso.changed_since(client, since)
        except (*FAILURES, KeyError) as error:
            run["errors"].append({"code": "collection", "error": str(error)})
            return
        for code in wanted:
            if code in todo:
                continue
            listed = code in changed and changed[code] != cso.timestamp(known[code]["updated"])
            if listed or now - datetime.fromisoformat(known[code]["fetched_at"]) >= RECHECK:
                todo.append(code)
            else:
                run["unchanged"].append(code)

    errors_before = len(run["errors"])
    for code in todo:
        try:
            body = cso.dataset(client, code)
            store_table(
                data, "cso", code, body, lambda b, c=code: cso.check(b, wanted[c]), state, now, run
            )
        except FAILURES as error:
            run["errors"].append({"code": code, "error": str(error)})
    # Only move the window forward when nothing failed, or a missed change could fall out of it.
    if len(run["errors"]) == errors_before:
        state["checked_at"] = now.isoformat()
    write_state(data, "cso", state)


def capture_ecb(client: Client, data: Path, series: list[dict], now: datetime, run: dict) -> None:
    state = read_state(data, "ecb")
    for code in dict.fromkeys(entry["code"] for entry in series):
        try:
            body = ecb.history(client, code)
            store_table(data, "ecb", code, body, lambda b, c=code: ecb.check(b, c), state, now, run)
        except FAILURES as error:
            run["errors"].append({"code": code, "error": str(error)})
    write_state(data, "ecb", state)


def capture_oecd(client: Client, data: Path, series: list[dict], now: datetime, run: dict) -> None:
    state = read_state(data, "oecd")
    for entry in series:
        code = entry["code"]
        try:
            body = oecd.history(client, code, entry["start"])
            store_table(
                data, "oecd", code, body, lambda b, c=code: oecd.check(b, c), state, now, run
            )
        except FAILURES as error:
            run["errors"].append({"code": code, "error": str(error)})
    write_state(data, "oecd", state)


def stale_series(data: Path, series: list[dict], limits: dict, now: datetime) -> list[str]:
    """Series whose source has not published anything for longer than expected."""
    late = []
    for entry in series:
        updated = read_state(data, entry["source"])["tables"].get(entry["code"], {}).get("updated")
        limit = timedelta(days=limits[entry["frequency"]])
        if updated is None or now - datetime.fromisoformat(updated) > limit:
            late.append(entry["id"])
    return late


def capture(
    source: str,
    client: Client | None = None,
    data: Path = config.DATA,
    series: list[dict] | None = None,
    now: datetime | None = None,
) -> dict:
    """Capture one source and append the run record to data/runs.jsonl."""
    now = now or datetime.now(UTC)
    client = client or Client()
    series = config.series() if series is None else series
    active = [s for s in series if s["source"] == source and s["status"] == "active"]
    run = {"source": source, "at": now.isoformat(), "stored": [], "unchanged": [], "errors": []}

    captures = {"cso": capture_cso, "ecb": capture_ecb, "oecd": capture_oecd}
    captures[source](client, data, active, now, run)

    run["stale"] = stale_series(data, active, config.settings()["max_age_days"], now)
    run["requests"] = len(client.log)
    run["bytes"] = sum(entry["bytes"] for entry in client.log)
    data.mkdir(parents=True, exist_ok=True)
    with (data / "runs.jsonl").open("a", encoding="utf-8") as runs:
        runs.write(json.dumps(run) + "\n")
    log.info("run", extra={"data": run})
    return run
