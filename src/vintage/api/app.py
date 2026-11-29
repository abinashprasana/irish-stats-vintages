"""Read only API over the DuckDB file that dbt builds. No authentication, no writes."""

from datetime import date, datetime, time
from typing import Annotated

import duckdb
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse

from vintage import config, db
from vintage.api import models

app = FastAPI(
    title="Vintage",
    version="0.1.0",
    description=(
        "Irish economic statistics as they were known on a given date. Values are kept from "
        "this archive's first capture of each series. Sources: Central Statistics Office "
        "Ireland (CC BY 4.0) and the European Central Bank."
    ),
)

PERIOD = r"^\d{4}-(0[1-9]|1[0-2]|Q[1-4])$"


@app.middleware("http")
async def cache_headers(request: Request, call_next):
    response = await call_next(request)
    fresh = request.url.path == "/health" or response.status_code != 200
    # Data changes at most once a day, so an hour is a safe time to reuse an answer.
    response.headers["Cache-Control"] = "no-store" if fresh else "public, max-age=3600"
    return response


@app.exception_handler(duckdb.Error)
def database_unavailable(request: Request, error: duckdb.Error) -> JSONResponse:
    if db.path().exists():
        return JSONResponse({"detail": "The archive database could not be read."}, 503)
    return JSONResponse({"detail": "The archive database has not been built yet."}, 503)


def find(series_id: str) -> dict:
    rows = db.query("select * from mart_series_catalogue where series_id = ?", [series_id])
    if not rows:
        raise HTTPException(404, f"Unknown series {series_id!r}. GET /series lists them all.")
    return rows[0]


@app.get("/health", response_model=models.Health)
def health():
    [row] = db.query(
        "select count(*) as series, max(last_seen) as latest_check from mart_series_catalogue"
    )
    return {"status": "ok"} | row


@app.get("/series", response_model=list[models.Series])
def series():
    """Every series, including retired and replaced ones."""
    return db.query("select * from mart_series_catalogue order by series_id")


@app.get("/series/{series_id}/asof", response_model=models.AsOf)
def as_of(series_id: str, date: date):
    """What was known about a series at the end of a day, UTC."""
    entry = find(series_id)
    rows = db.query(
        "select period, value, published_at, fetched_at, vintage_origin from known_at(?) "
        "where series_id = ? order by period",
        [datetime.combine(date, time.max), series_id],
    )
    note = None
    if not rows:
        note = "The archive holds nothing published on or before this date."
    elif date < entry["first_seen"].date():
        # We did not see these values on that date. Only the source's timestamp says so.
        note = (
            f"This date is before the first capture on {entry['first_seen']:%Y-%m-%d}. "
            "The archive was not watching on this date. The source's own timestamp places "
            "these values here. "
            "Earlier values the source may have replaced are not held."
        )
    return entry | {"as_of": date, "note": note, "observations": rows}


@app.get("/series/{series_id}/vintages", response_model=models.Vintages)
def vintages(series_id: str, period: Annotated[str, Query(pattern=PERIOD)]):
    """Every value held for one period, oldest first. Period looks like 2026-09 or 2026-Q2."""
    entry = find(series_id)
    rows = db.query(
        "select period, value, published_at, fetched_at, vintage_origin from vintages "
        "where series_id = ? and period = ? order by published_at",
        [series_id, period],
    )
    if not rows:
        raise HTTPException(404, f"No values are held for {series_id!r} in period {period}.")
    return entry | {"period": period, "vintages": rows}


@app.get("/series/{series_id}/revisions", response_model=models.Revisions)
def revisions(series_id: str):
    """How first releases compare with the latest values. No band without enough history."""
    entry = find(series_id)
    rule = config.settings()["revisions"]
    counted = (
        "from mart_revisions where series_id = ? and first_release_seen and had_later_release "
        "and absolute_change is not null"
    )
    [summary] = db.query(
        "select count(*) as periods, count(*) filter (where vintage_count > 1) as revised_periods, "
        "avg(absolute_change) as mean_revision, "
        f"avg(abs(absolute_change)) as mean_absolute_revision {counted}",
        [series_id],
    )
    enough = summary["periods"] >= rule["min_periods"]
    band = None
    if enough:
        [row] = db.query(
            f"select quantile_cont(absolute_change, {rule['quantiles']}) as q {counted}",
            [series_id],
        )
        band = {f"p{q * 100:g}": v for q, v in zip(rule["quantiles"], row["q"], strict=True)}
    return {
        "series_id": series_id,
        "unit": entry["unit"],
        "periods_counted": summary["periods"],
        "periods_required": rule["min_periods"],
        "band_status": "ok" if enough else "insufficient_history",
        "summary": summary if summary["periods"] else None,
        "band": band,
    }


@app.get("/feed/changes", response_model=models.Changes)
def feed_changes(since: date):
    """What captures on or after a date changed, by when this archive saw the change."""
    start = datetime.combine(since, time.min)
    return {
        "since": since,
        "changes": db.changes(start),
        "first_captured": db.first_captured(start),
        "retired_or_replaced": db.churn(),
    }
