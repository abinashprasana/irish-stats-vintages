"""Response shapes. These are what the OpenAPI page documents."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class Health(BaseModel):
    status: Literal["ok"]
    series: int
    latest_check: datetime | None = Field(description="When a source was last successfully asked")
    first_capture: datetime | None = Field(
        description="This archive's own first capture. Older values come from source "
        "history or Internet Archive copies"
    )
    observations: int = Field(description="Values held, counting each version once")
    revised_periods: int = Field(description="Periods with more than one version on record")
    changes_since_first_capture: int = Field(
        description="Revisions and withdrawals seen after each series' first capture"
    )


class Series(BaseModel):
    series_id: str
    source: str
    code: str
    title: str
    unit: str | None
    frequency: str
    status: Literal["active", "retired", "replaced"]
    replaced_by: str | None
    why: str | None
    data_status: str | None = Field(
        description="source_history, archived_since: <date> or observed_since: <date>. Null when nothing is held."
    )
    first_period: str | None
    last_period: str | None
    first_seen: datetime | None
    last_seen: datetime | None
    last_changed: datetime | None


class Observation(BaseModel):
    period: str
    value: float | None = Field(description="Null means the figure had been withdrawn")
    published_at: datetime
    fetched_at: datetime
    vintage_origin: Literal["source_history", "web_archive", "observed"]


class AsOf(BaseModel):
    series_id: str
    as_of: date = Field(description="Values published up to the end of this day, UTC")
    unit: str | None
    data_status: str | None
    note: str | None
    observations: list[Observation]


class Vintages(BaseModel):
    series_id: str
    period: str
    unit: str | None
    data_status: str | None
    vintages: list[Observation]


class History(BaseModel):
    series_id: str
    unit: str | None
    data_status: str | None
    vintages: list[Observation] = Field(description="Every value held, by period, oldest first")


class RevisionSummary(BaseModel):
    revised_periods: int
    within_rounding: int = Field(
        description="Revised periods whose change is small enough to be the source's rounding"
    )
    mean_revision: float
    mean_absolute_revision: float


class Horizon(BaseModel):
    months: int = Field(description="Age at which each period is compared with its first value")
    periods: int
    mean_revision: float
    t_statistic: float | None = Field(
        description="Mean revision over its Newey-West standard error. Beyond about 2 either way "
        "suggests first values lean one way. Rough when few periods count"
    )
    mean_absolute_revision: float
    relative_mean_absolute_revision: float | None = Field(
        description="Mean absolute revision as a share of the mean size of the later values"
    )
    same_sign: float | None = Field(
        description="Share of periods whose later value kept the sign of the first. Growth only"
    )


class Revisions(BaseModel):
    series_id: str
    unit: str | None
    periods_counted: int = Field(
        description="Periods whose first release was seen and that have since had another release"
    )
    periods_required: int = Field(description="A design choice, not a statistical rule")
    band_status: Literal["ok", "insufficient_history", "not_comparable"]
    reason: str | None = Field(default=None, description="Why no statistics are given, if none are")
    summary: RevisionSummary | None = Field(description="Latest value minus first value")
    band: dict[str, float] | None = Field(
        description="Quantiles of latest minus first value, in the series' own unit"
    )
    horizons: list[Horizon] = Field(
        description="The same comparison with every period at the same age. Empty without enough "
        "periods. Periods first held from Internet Archive copies are left out"
    )


class Change(BaseModel):
    series_id: str
    title: str
    unit: str | None
    period: str
    change_type: Literal["new", "first_held", "revised", "withdrawn"] = Field(
        description="first_held: a period seen for the first time that the source published in "
        "an earlier release, which this archive holds no copy of"
    )
    previous_value: float | None
    previous_published_at: datetime | None = Field(
        description="When the version it is compared with was published. Can be several releases back"
    )
    value: float | None
    published_at: datetime
    fetched_at: datetime
    within_rounding: bool = Field(
        description="The change is small enough to be only the source's rounding"
    )
    late: bool = Field(description="Published before this window, but not captured until inside it")


class Churn(BaseModel):
    series_id: str
    title: str
    status: Literal["retired", "replaced"]
    replaced_by: str | None
    why: str | None


class Changes(BaseModel):
    since: date
    changes: list[Change]
    first_captured: list[str] = Field(
        description="Series whose record starts in this window. Their first values are not changes."
    )
    retired_or_replaced: list[Churn]
