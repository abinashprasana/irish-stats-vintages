# Design

## Two time axes

Every observation has:

* **period**, the time the figure describes, written `2026-09` or `2026-Q2`.
* **published_at**, when that value became known. This is the source's own timestamp where it can be
  trusted.

It also records `fetched_at` (when we saw it), `payload_hash` (which raw response it came from) and
`vintage_origin`. The origin is `source_history` if a source supplied past versions,
`web_archive` if it came from an Internet Archive copy of a source's answer, and `observed` if we
saw the value ourselves. The OECD series are `source_history`. The CSO and ECB series are
`observed`, as neither source serves past versions, plus `web_archive` rows for five CSO tables.

All stored times are UTC without a zone.

## What counts as a new vintage

A row is added when a value differs from the last one stored for that series and period.

* A value that goes from A to B and back to A gives three rows. Keeping only distinct values would
  lose the return to A, and the answer for today would be wrong.
* A period that has never had a value is not recorded.
* A figure that disappears or is emptied is stored as a null value, meaning withdrawn.

## Dating a value

A value cannot have become known after we saw it, so a source timestamp later than our fetch is
replaced by the fetch time.

The source's timestamp is used only if it is later than the previous capture that was ingested.
Otherwise the source changed something without moving its timestamp, and using it would claim the
new value was known on a day when we saw the old one. The row is then dated when we fetched it. A
property test found this case before the rule existed.

One gap remains. Captures that find a response unchanged are not ingested, so a source that later
backdates a change to before such a check is taken at its word.

## A source's own history

The OECD returns every past edition in each response. Each edition is dated at the end of its
month, because the day is not given, and capped at the fetch time like any other value. A version
is stored only if its value differs from the last one stored for that period at an earlier time,
so fetching the same history again adds nothing, and a new edition adds only what it changed.
A period missing from a later edition is not read as withdrawn.

GDP and retail volume are compared as growth on the previous period, computed inside each edition
and rounded to two and one decimals. A rebase multiplies a whole edition by one number, which
growth cancels. Rounding can still move a growth figure by one step in the last decimal.

For the ECB, until about 10 December 2026 each row carried `VALID_FROM`. A `Delete` row carried
only `VALID_TO` and no value, read as a withdrawal at that time (unverified). Since then the API
sends no validity dates in any format, so ECB values are dated when they are fetched, like any
value without a source timestamp.

## Storage

1. **Raw responses**, gzipped and named by SHA-256, with a manifest. A response identical to the
   last one is not stored again.
2. **Observations**, one Parquet file for each series and stored response. A file is never
   rewritten. A file is written even when nothing changed, which marks that response as done.
3. **DuckDB**, rebuilt from the two above by dbt. It is not committed.

State used for change detection is one small JSON file for each source, so changes show in git. The
CSO collection response that lists changed tables is several megabytes, holds no figures and is not
stored.

## Why not dbt snapshots

The dbt documentation says that under the check strategy the current timestamp fills the snapshot
time columns unless an `updated_at` column is configured. That is database time, not the time a
statistician published the figure. Snapshots are also built to record changes as they arrive, which
makes loading a backlog awkward. An explicit append only table states both times and can be rebuilt
from the raw responses.

## The as-of query

It is defined once, as a DuckDB table macro in `dbt/macros/known_at.sql`. For each series and period
it returns the last value published on or before a cutoff. The mart, the API and the property tests
all call it. It is named `known_at` because DuckDB reserves `asof` for ASOF joins.

The API reads `date=` as the end of that day in UTC, including that day.

The property tests check that the answer never contains anything published after the cutoff, that
asking for now gives the latest values, that answers change only at a publication time, that
ingesting the same response again adds nothing, that series do not affect each other, and that each
past day reads back as it was seen.

## Revision statistics and the band

A revision is the latest value minus the first value, in the series' own unit.

A period counts only if both are true:

* **Its first release is on record.** A period's first value on record is its first release only
  if the period was the newest one in the release that first shows it. Each release adds a new
  period, so the newest one is new, while older periods in the same release may already have been
  revised. One rule covers daily captures, Internet Archive copies, ECB validity dates and OECD
  editions. It assumes a release adds at most one new period.
* **There has been a later release since.** A period that only just appeared has had no chance to be
  revised, and counting it would pull every revision towards zero.

The band is the 10th, 25th, 50th, 75th and 90th percentile of past revisions. It is returned only
when at least `min_periods` periods count, set to 8 in `config/settings.yaml`. Eight is a design
choice, not a statistical rule, and quantiles from so few points are rough.

Limits: periods of different ages are pooled, so older periods have had longer to be revised.

Series whose levels are re-referenced every year (`levels_comparable: false` in the config) get
no revision statistics and say why.

## Weekly feed

For one ISO week it lists every change the sources published in that week. It is windowed on
publication, not on when this archive noticed: a change found by comparing an old archived copy
with a new capture happened some time in between. Each revision names when the version it is
compared with was published, since that can be several releases back. A period seen for the
first time is `new` only if it was the newest period in its release, by the same rule as the
revision band. Otherwise it is `first_held`: the source published it in an earlier release
that no copy here holds. A series' first capture is reported as the start of its record, not as
changes. Retired
and replaced series are listed every week. The output depends only on the data and the week, so
running it twice gives the same files.

## Dagster on cron

Dagster describes the assets and their order. **It is not an always on service here.** Nothing runs
a Dagster daemon or web server in production. GitHub Actions starts on a cron schedule and runs
`dagster asset materialize` once. The schedules declared in Dagster show intent only.

`dagster asset materialize` prints a notice that `dg launch` supersedes it. It still works.

## When something fails

Each table is captured on its own, so one failure does not stop the others. A response with an
unexpected shape or unit is kept as evidence and its series stops, so later responses are not
applied out of order. The run record in `data/runs.jsonl` lists errors and stale series, and the
`capture_health` asset fails the run after everything that worked has been stored.

A check inside the daily job cannot notice that the job has stopped being scheduled.

## Where later work would attach

Forecasting and backtests should read through `known_at`, so that a model only sees what was known
on the date it pretends to run. Nothing for them is built.
