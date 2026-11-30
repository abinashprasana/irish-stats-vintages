<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.svg">
    <img alt="Vintage" src="docs/brand/logo-light.svg" width="240">
  </picture>
</h1>

Official statistics get revised, and the latest download no longer shows what was published before.
Vintage keeps each version of selected Irish figures as it captures them, so you can ask what was
known about a series on a given date.

**Live:** the website at <https://abinashprasana.github.io/irish-stats-vintages/> and the API at
<https://vintage-api-fv9r.onrender.com/docs>. The API sleeps when idle, so the first visit can
take about a minute.

"Vintage" is a working title. The project captures, stores, models and serves the figures, and a
static website reads the API.

## What history exists

There are two kinds of history here, and every value says which it is (`vintage_origin`).

* **Source history, back to 2015.** The OECD's Main Economic Indicators revisions database keeps
  every monthly edition since 1999. Three Irish series come from it: the unemployment rate, GDP
  growth and retail volume growth. These figures are the OECD's republication, not the CSO's own
  releases, and can differ from them. The OECD gives the month of each edition but not the day,
  so a value is dated at the end of its edition's month.
* **Archived history.** The CSO serves only its latest figures, but the Internet Archive saved some
  of its API answers. 21 such copies, back to November 2020, are loaded for five CSO tables
  (`web_archive`). Each carries the CSO's own release time.
* **Observed history, from 29 November 2026.** Everything else starts at this archive's first
  capture, and a revision can only be seen once the source publishes one after that. The ECB
  gives the date each current value took effect, which shows HICP values unrevised since release.

The plan was also to load past versions from the European Central Bank (ECB). A check on
29 November 2026 asked for history on 54 Irish series and two euro area series, and no request
returned an older value. The reason is unverified. The ECB Real-Time Database holds no Irish
series. The full results are in [docs/GATE_RESULTS.md](docs/GATE_RESULTS.md).

## What is verified and what is not

| Item | State |
|---|---|
| CSO and ECB endpoints answer from a local machine | Verified 29 November 2026 |
| Tests, property tests and `dbt build` pass | Verified locally |
| API and weekly feed on real captured data | Verified locally |
| GitHub Actions workflows | CI passed on GitHub on 30 November 2026. The weekly feed ran on its schedule the same day. The Pages deploy ran the same day. Daily capture and the gate check have not run yet |
| Daily capture running on a schedule | **Not happening yet.** Captures so far were run by hand |
| Deployment on Render | Live at <https://vintage-api-fv9r.onrender.com> since 30 November 2026, free plan |
| Irish figures with two different published values | Yes: in the OECD history, and in Internet Archive copies of CSO tables |
| Revision statistics | Checked against an independent recalculation from the raw files for the OECD series, exports and HICP, 30 November 2026 |
| Revision bands | Given for 5 series: three OECD series, goods exports, Irish HICP. Retail sales has 5 of 8 periods, property prices 2. None for CPI or CSO unemployment yet |
| CSO and ECB rate limits | Unverified. None is stated where we looked |
| OECD rate limit | 60 downloads an hour, stated by the OECD. The daily run makes three |

## How it works

```mermaid
flowchart LR
    CSO[CSO PxStat] --> capture
    ECB[ECB Data Portal] --> capture
    OECD[OECD revisions database] --> capture
    capture --> raw[(Raw responses, gzip and SHA-256)]
    raw --> ingest[Parse and validate]
    ingest --> obs[(Append only Parquet observations)]
    obs --> dbt[dbt models in DuckDB]
    dbt --> api[Read only API]
    dbt --> feed[Weekly feed]
```

Two time axes are kept for every figure: the period it describes, and when it became known.
[docs/DESIGN.md](docs/DESIGN.md) explains the rules.

## Run it

With Docker, one command builds the database from the committed data and serves the API:

```
docker compose up --build
```

Then open `http://localhost:8000/docs`.
If port 8000 is taken, set `VINTAGE_PORT` to another number first.

Without Docker, using Python 3.12 and [uv](https://docs.astral.sh/uv/), from the repository root:

```
uv sync
uv run python -m vintage.ingest
uv run dbt build --project-dir dbt --profiles-dir dbt
uv run uvicorn vintage.api.app:app
```

To capture new data, run the same pipeline the daily workflow runs. Set `CONTACT` to a web address
or email that the sources can use to reach you.

```
uv run dbt parse --project-dir dbt --profiles-dir dbt
uv run dagster asset materialize -f orchestration/definitions.py --select "raw_cso,raw_ecb,raw_oecd,capture/observations,capture/series,stg_cso,stg_ecb,stg_oecd,vintages,mart_asof,mart_release_diff,mart_revisions,mart_series_catalogue,capture_health"
```

Tests and lint:

```
uv run pytest
uv run ruff check .
```

## API

| Request | Answer |
|---|---|
| `GET /health` | Whether the database can be read, and when a source was last asked |
| `GET /summary` | The same answer, for the website: privacy blockers such as Brave Shields stop pages calling `/health` |
| `GET /series` | Every series with its status and how far back its record goes |
| `GET /series/{id}/asof?date=2026-11-29` | What was known at the end of that day, UTC |
| `GET /series/{id}/vintages?period=2026-09` | Every value held for one period |
| `GET /series/{id}/revisions` | First release against latest, with a band once history allows |
| `GET /feed/changes?since=2026-11-29` | What captures since that date changed |

The weekly summary is written to [feed/](feed/) as JSON and Markdown.

`GET /series/{id}/history` returns every value held for a series, for the website's date
scrubber. As-of answers always come from `asof`.

## Website

[web/](web/) is a static site (Svelte, GSAP, D3) that reads the API in the visitor's browser. It
shows the series as they were known on a chosen date, explains the two time axes with a labelled
example, and shows revision progress and the weekly changes. It is built for GitHub Pages by
[pages.yml](.github/workflows/pages.yml) and live at
<https://abinashprasana.github.io/irish-stats-vintages/>.

To run it locally, start the API on port 8770, then:

```
cd web
npm install
echo VITE_API_URL=http://127.0.0.1:8770 > .env.local
npm run dev
```

The API only answers browsers from the addresses in `CORS_ORIGINS`, which defaults to
`http://localhost:5173`. Add `?motion=reduced` to the page address to see it without animation.

## Series

Eight series are captured forward from the CSO and ECB: consumer prices, residential property
prices, unemployment, GDP, modified domestic demand, goods exports, retail sales volume and Irish
harmonised inflation. Three more come with their own history from the OECD: the unemployment rate,
GDP growth on the previous quarter, and retail volume growth on the previous month. That makes 11,
three more than the 5 to 8 first planned, because those three are where the revisions are.

The OECD's GDP and retail figures are levels that get rebased or re-referenced, which moves every
period at once and would look like a mass revision. So those two are compared as growth on the
previous period, computed by this archive inside each edition, which cancels the rebase. This is
the usual way revisions are studied (see Croushore and Stark).

The choices and the reasons are in [config/series.yaml](config/series.yaml). The old Consumer Price
Index table `CPM01` is excluded, and the discontinued ECB `ICP` series is marked replaced.

## Data sources and licences

* **Central Statistics Office, Ireland.** Source: CSO, <https://data.cso.ie>. The CSO states that
  statistical information on its website is licensed under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Licences of individual tables are
  unverified beyond that statement.
* **European Central Bank.** Source: ECB statistics. The Irish harmonised inflation series is
  compiled by Eurostat and fetched from the ECB Data Portal. Source: Eurostat.
* **OECD.** OECD (2026), Main Economic Indicators: original release data and revisions database,
  <https://data-explorer.oecd.org> (accessed on 30 November 2026). The OECD terms allow reuse
  for any purpose with this citation. Whether any series carries third-party restrictions is
  unverified.

Published values are not altered. This project changes their layout: it selects series, writes
periods in one format and records when each value was seen. The two OECD growth series are
calculated by this archive from published levels. No source endorses this project.
Details are in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

No licence has been chosen for the code yet.

## Limits

* For the CSO and ECB series, history starts at the first capture, except for the Internet
  Archive copies of five CSO tables. Those have gaps between copies, so a period first seen in
  a later copy is marked `first_held`, not `new`, and its first release is not known.
* A date before the first capture can still return CSO or ECB values, placed there by the source's
  own timestamp. The response says so.
* For those series the revision band returns `insufficient_history` until 8 periods qualify: at
  least nine months of captures for monthly series, longer for quarterly. The number 8 is a
  design choice, not a statistical rule.
* OECD values are dated at the end of their edition's month, so they may look known later than
  they were, never earlier.
* Revisions are pooled across periods of different ages, so older periods have had longer to move.
* A source that changes its unit or index base stops that series until the configuration is updated.
  A rebase that keeps the same unit label would look like a mass revision.
* A value changed and changed back between two captures is never seen.
* Scheduled GitHub workflows are best effort and can be late or skipped.
* A free Render service sleeps when idle, so the first request after a pause is slow.

## Related work

Keeping data vintages is an established idea. See the Federal Reserve Bank of St. Louis ALFRED
archive, the ECB Real-Time Database and the real time data set described by Croushore and Stark.
MacroTrace was named in the project brief and has not been reviewed here. This project does not
claim to be new. What it offers is an open, automated capture of Irish
series, a revision band and a weekly feed of changes.

Forecasting and backtests are out of scope. See [docs/ROADMAP.md](docs/ROADMAP.md).
