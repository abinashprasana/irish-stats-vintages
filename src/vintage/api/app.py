"""Read only API over the DuckDB file that dbt builds. No authentication, no writes."""

import os
from datetime import date, datetime, time
from typing import Annotated

import duckdb
from fastapi import FastAPI, HTTPException, Path, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from vintage import config, db
from vintage import revisions as measured
from vintage.api import models

app = FastAPI(
    title="Vintage",
    version="0.1.0",
    description=(
        "Irish economic statistics as they were known on a given date. Every version held is "
        "kept: OECD editions back to 2015, Internet Archive copies of CSO tables, and this "
        "archive's own daily capture. Sources: OECD, Central Statistics Office "
        "Ireland (CC BY 4.0) and the European Central Bank."
    ),
)

PERIOD = r"^\d{4}-(0[1-9]|1[0-2]|Q[1-4])$"
SeriesId = Annotated[str, Path(max_length=64, pattern=r"^[a-z0-9_]+$")]

# The website calls this API from another origin. Only the listed sites may read the answers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["GET"],
)
# A series' full history can be a few hundred kilobytes of JSON, which compresses well.
app.add_middleware(GZipMiddleware, minimum_size=1024)


@app.middleware("http")
async def cache_headers(request: Request, call_next):
    response = await call_next(request)
    fresh = request.url.path in ("/health", "/summary") or response.status_code != 200
    # Data changes at most once a day, so an hour is a safe time to reuse an answer.
    response.headers["Cache-Control"] = "no-store" if fresh else "public, max-age=3600"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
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
# The same answer for the website. Privacy blockers such as Brave Shields stop a page from
# calling another site's /health.
@app.get("/summary", response_model=models.Health)
def health():
    [row] = db.query(
        "select (select count(*) from mart_series_catalogue) as series, "
        "(select max(last_seen) from mart_series_catalogue) as latest_check, "
        "(select min(fetched_at) from vintages where vintage_origin = 'observed') "
        "as first_capture, "
        "(select count(*) from vintages) as observations, "
        "(select count(*) from mart_revisions where vintage_count > 1) as revised_periods, "
        "(select count(*) from mart_release_diff where not is_first_capture "
        "and change_type in ('revised', 'withdrawn')) as changes_since_first_capture"
    )
    return {"status": "ok"} | row


@app.get("/series", response_model=list[models.Series])
def series():
    """Every series, including retired and replaced ones."""
    return db.query("select * from mart_series_catalogue order by series_id")


@app.get("/series/{series_id}/asof", response_model=models.AsOf)
def as_of(series_id: SeriesId, date: date):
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
    elif entry["data_status"] != "source_history" and date < entry["first_seen"].date():
        # We did not see these values on that date. Only the source's timestamp says so.
        note = (
            f"This date is before the earliest copy held, from {entry['first_seen']:%Y-%m-%d}. "
            "The archive was not watching on this date. The source's own timestamp places "
            "these values here. "
            "Earlier values the source may have replaced are not held."
        )
    return entry | {"as_of": date, "note": note, "observations": rows}


@app.get("/series/{series_id}/vintages", response_model=models.Vintages)
def vintages(series_id: SeriesId, period: Annotated[str, Query(pattern=PERIOD)]):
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


@app.get("/series/{series_id}/history", response_model=models.History)
def history(series_id: SeriesId):
    """Every value held for a series. For dates and old prints, not for as-of answers."""
    entry = find(series_id)
    rows = db.query(
        "select period, value, published_at, fetched_at, vintage_origin from vintages "
        "where series_id = ? order by period, published_at",
        [series_id],
    )
    return entry | {"vintages": rows}


def horizons(series_id: str, unit: str, min_periods: int) -> list[dict]:
    rows = db.query(
        "select months, list(first_value order by period) as first, "
        "list(later_value order by period) as later from mart_revision_horizons "
        "where series_id = ? group by months having count(*) >= ? order by months",
        [series_id, min_periods],
    )
    growth = unit == "PCCH" or unit.startswith("% change")
    return [
        {"months": r["months"]} | measured.measures(r["first"], r["later"], growth) for r in rows
    ]


@app.get("/series/{series_id}/revisions", response_model=models.Revisions)
def revisions(series_id: SeriesId):
    """How first releases compare with the latest values. No band without enough history."""
    entry = find(series_id)
    rule = config.settings()["revisions"]
    configured = next((s for s in config.series() if s["id"] == series_id), {})
    if configured.get("levels_comparable") is False:
        return {
            "series_id": series_id,
            "unit": entry["unit"],
            "periods_counted": 0,
            "periods_required": rule["min_periods"],
            "band_status": "not_comparable",
            "reason": (
                "Its levels are re-referenced every year, which moves every period at once. "
                "A level revision would mostly measure that, so none is given."
            ),
            "summary": None,
            "band": None,
            "horizons": [],
        }
    counted = (
        "from mart_revisions where series_id = ? and first_release_seen and had_later_release "
        "and absolute_change is not null"
    )
    [summary] = db.query(
        "select count(*) as periods, count(*) filter (where vintage_count > 1) as revised_periods, "
        "count(*) filter (where within_rounding) as within_rounding, "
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
        "horizons": horizons(series_id, entry["unit"] or "", rule["min_periods"]),
    }


@app.get("/feed/changes", response_model=models.Changes)
def feed_changes(since: date):
    """Changes the sources published on or after a date, or that were captured late since then."""
    start = datetime.combine(since, time.min)
    return {
        "since": since,
        "changes": db.changes(start),
        "first_captured": db.first_captured(start),
        "retired_or_replaced": db.churn(),
    }
