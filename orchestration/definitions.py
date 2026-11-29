"""Dagster assets. GitHub Actions runs them once with `dagster asset materialize`.

Nothing here is an always on service. The schedule is declared so the intent is visible
in Dagster, but the cron entry in .github/workflows/daily_capture.yml is what runs it.
"""

import json
import logging

from dagster import (
    AssetSelection,
    Definitions,
    Failure,
    MaterializeResult,
    ScheduleDefinition,
    asset,
    define_asset_job,
)

from vintage.capture import capture


class JsonLines(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        line = {"level": record.levelname, "logger": record.name, "event": record.getMessage()}
        return json.dumps(line | getattr(record, "data", {}))


handler = logging.StreamHandler()
handler.setFormatter(JsonLines())
logger = logging.getLogger("vintage")
logger.handlers = [handler]
logger.setLevel(logging.INFO)


def run_capture(source: str) -> MaterializeResult:
    run = capture(source)
    if run["errors"] or run["stale"]:
        raise Failure(f"{source}: errors={run['errors']} stale={run['stale']}")
    return MaterializeResult(
        metadata={k: len(run[k]) for k in ("stored", "unchanged")} | {"requests": run["requests"]}
    )


@asset
def raw_cso() -> MaterializeResult:
    return run_capture("cso")


@asset
def raw_ecb() -> MaterializeResult:
    return run_capture("ecb")


capture_job = define_asset_job("daily_capture", selection=AssetSelection.assets(raw_cso, raw_ecb))

defs = Definitions(
    assets=[raw_cso, raw_ecb],
    jobs=[capture_job],
    # CSO releases carry an 11:00 UTC stamp, so run after that.
    schedules=[ScheduleDefinition(job=capture_job, cron_schedule="30 12 * * *")],
)
