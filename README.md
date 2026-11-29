# Vintage

Official statistics get revised, and the latest download no longer shows what was published before.
Vintage keeps each version of selected Irish figures as it captures them, so you can ask what was
known about a series on a given date.

"Vintage" is a working title. The project is backend only: capture, store, model and serve.

## What history exists

**The archive of Irish versions starts on the first capture of each series, 29 November 2026.**
It cannot show what a figure was before then.

The plan was to also load past versions from the European Central Bank (ECB). A check on
29 November 2026 asked for history on 54 Irish series and two euro area series, and no request
returned an older value. The reason is unverified. The ECB Real-Time Database was also checked, and
it holds no Irish series. The project was therefore narrowed to capturing
forward from now. The full results are in [docs/GATE_RESULTS.md](docs/GATE_RESULTS.md).

## What is verified and what is not

| Item | State |
|---|---|
| CSO and ECB endpoints answer from a local machine | Verified 29 November 2026 |
| Tests, property tests and `dbt build` pass | Verified locally |
| API and weekly feed on real captured data | Verified locally |
| GitHub Actions workflows | **Unverified.** They have not run yet |
| Daily capture running on a schedule | **Not happening yet.** Captures so far were run by hand |
| Deployment on Render | **Not done.** `render.yaml` is untested |
| An Irish figure observed with two different values | **Not yet seen** |
| CSO and ECB rate limits | Unverified. None is stated where we looked |

## How it works

```mermaid
flowchart LR
    CSO[CSO PxStat] --> capture
    ECB[ECB Data Portal] --> capture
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
uv run dagster asset materialize -f orchestration/definitions.py --select "raw_cso,raw_ecb,capture/observations,capture/series,stg_cso,stg_ecb,vintages,mart_asof,mart_release_diff,mart_revisions,mart_series_catalogue,capture_health"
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
[pages.yml](.github/workflows/pages.yml). **Not deployed yet.**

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

Eight series are captured: consumer prices, residential property prices, unemployment, GDP,
modified domestic demand, goods exports, retail sales volume and Irish harmonised inflation. The
choices and the reasons are in [config/series.yaml](config/series.yaml). The old Consumer Price
Index table `CPM01` is excluded, and the discontinued ECB `ICP` series is marked replaced.

## Data sources and licences

* **Central Statistics Office, Ireland.** Source: CSO, <https://data.cso.ie>. The CSO states that
  statistical information on its website is licensed under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Licences of individual tables are
  unverified beyond that statement.
* **European Central Bank.** Source: ECB statistics. The Irish harmonised inflation series is
  compiled by Eurostat and fetched from the ECB Data Portal. Source: Eurostat.

Values are not altered. This project changes their layout: it selects series, writes periods in one
format and records when each value was seen. Neither the CSO, the ECB nor Eurostat endorses it.
Details are in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

No licence has been chosen for the code yet.

## Limits

* History starts at the first capture. Nothing earlier is held.
* A date before the first capture can still return values, placed there by the source's own
  timestamp. The response says so.
* The revision band returns `insufficient_history` until 8 periods qualify. For monthly series that
  is at least nine months of captures, and longer for quarterly series. The number 8 is a design
  choice, not a statistical rule.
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

Forecasting, backtests and a frontend are out of scope. See [docs/ROADMAP.md](docs/ROADMAP.md).
