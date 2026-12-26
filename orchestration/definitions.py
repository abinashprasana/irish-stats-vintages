"""Dagster assets. GitHub Actions runs them once with `dagster asset materialize`.

Nothing here is an always on service. The schedule is declared so the intent is visible
in Dagster, but the cron entry in .github/workflows/daily_capture.yml is what runs it.

The dbt manifest must exist first: dbt parse --project-dir dbt --profiles-dir dbt
"""

import json
import logging
import os

from dagster import (
    AssetExecutionContext,
    AssetKey,
    AssetSelection,
    AssetSpec,
    Definitions,
    Failure,
    MaterializeResult,
    ScheduleDefinition,
    asset,
    define_asset_job,
    multi_asset,
)
from dagster_dbt import DbtCliResource, DbtProject, dbt_assets

from vintage import config
from vintage.capture import capture
from vintage.feed import weekly
from vintage.ingest import ingest


class JsonLines(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        line = {"level": record.levelname, "logger": record.name, "event": record.getMessage()}
        return json.dumps(line | getattr(record, "data", {}))


handler = logging.StreamHandler()
handler.setFormatter(JsonLines())
logger = logging.getLogger("vintage")
logger.handlers = [handler]
logger.setLevel(logging.INFO)

# dbt runs from its own folder, so it needs the data folder as an absolute path.
os.environ.setdefault("VINTAGE_DATA", config.DATA.as_posix())
DBT = DbtProject(project_dir=config.ROOT / "dbt", profiles_dir=config.ROOT / "dbt")


@asset
def raw_cso() -> dict:
    return capture("cso")


@asset
def raw_ecb() -> dict:
    return capture("ecb")


@asset
def raw_oecd() -> dict:
    return capture("oecd")


# These keys are the ones dagster-dbt gives the dbt sources, which links the two graphs.
STORE = [AssetKey(["capture", "observations"]), AssetKey(["capture", "series"])]


@multi_asset(specs=[AssetSpec(key, deps=[raw_cso, raw_ecb, raw_oecd]) for key in STORE])
def observation_store():
    run = ingest()
    for key in STORE:
        yield MaterializeResult(asset_key=key, metadata={"appended": sum(run["appended"].values())})


@dbt_assets(manifest=DBT.manifest_path)
def dbt_models(context: AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()


@asset(deps=STORE)
def capture_health(raw_cso: dict, raw_ecb: dict, raw_oecd: dict) -> None:
    """Fail the run loudly, after everything that did work has been stored."""
    runs = (config.DATA / "runs.jsonl").read_text(encoding="utf-8").splitlines()
    last_ingest = next(r for r in map(json.loads, reversed(runs)) if r["source"] == "ingest")
    problems = {
        "errors": raw_cso["errors"]
        + raw_ecb["errors"]
        + raw_oecd["errors"]
        + last_ingest["errors"],
        "stale": raw_cso["stale"] + raw_ecb["stale"] + raw_oecd["stale"],
    }
    if any(problems.values()):
        raise Failure(f"capture is unhealthy: {json.dumps(problems)}")


@asset(deps=[AssetKey("mart_release_diff"), AssetKey("mart_series_catalogue")])
def weekly_feed() -> MaterializeResult:
    return MaterializeResult(metadata={"files": [str(p) for p in weekly.write_missing()]})


feed_only = AssetSelection.assets(weekly_feed)
daily = define_asset_job("daily_capture", selection=AssetSelection.all() - feed_only)
# Rebuilds the database from the committed observations, then writes the feed. No capture.
rebuild_and_feed = define_asset_job(
    "weekly_feed",
    selection=AssetSelection.all()
    - AssetSelection.assets(raw_cso, raw_ecb, raw_oecd, capture_health),
)

defs = Definitions(
    assets=[raw_cso, raw_ecb, raw_oecd, observation_store, dbt_models, capture_health, weekly_feed],
    resources={"dbt": DbtCliResource(project_dir=DBT, profiles_dir=str(DBT.profiles_dir))},
    jobs=[daily, rebuild_and_feed],
    # CSO releases carry an 11:00 UTC stamp, so run after that.
    schedules=[
        ScheduleDefinition(job=daily, cron_schedule="30 12 * * *"),
        ScheduleDefinition(job=rebuild_and_feed, cron_schedule="17 6 * * 1"),
    ],
)
