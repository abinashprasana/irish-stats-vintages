<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.svg">
    <img alt="Vintage" src="docs/brand/logo-light.svg" width="240">
  </picture>
</h1>

<div align="center">

**An open archive of Irish economic statistics that keeps every version it can find, so you can ask what was known about a figure on any date.**

[![Website on GitHub Pages](https://img.shields.io/badge/%E2%96%B2%20WEBSITE-GITHUB%20PAGES-0e1311?style=for-the-badge&labelColor=f0532f)](https://abinashprasana.github.io/irish-stats-vintages/)
[![API on Render](https://img.shields.io/badge/%E2%96%B2%20API-RENDER-0e1311?style=for-the-badge&labelColor=555555)](https://vintage-api-fv9r.onrender.com/docs)
<br/>
[![CI](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/ci.yml/badge.svg)](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/ci.yml)
[![Daily capture](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/daily_capture.yml/badge.svg)](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/daily_capture.yml)
<br/>
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-read%20only%20API-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![DuckDB](https://img.shields.io/badge/DuckDB-2.0-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)](https://duckdb.org)
[![dbt](https://img.shields.io/badge/dbt-1.12-FF694B?style=for-the-badge&logo=dbt&logoColor=white)](https://www.getdbt.com)
[![Dagster](https://img.shields.io/badge/Dagster-assets-4F43DD?style=for-the-badge)](https://dagster.io)
<br/>
[![Svelte](https://img.shields.io/badge/Svelte-5-FF3E00?style=for-the-badge&logo=svelte&logoColor=white)](https://svelte.dev)
[![GSAP](https://img.shields.io/badge/GSAP-motion-0AE448?style=for-the-badge&logo=greensock&logoColor=black)](https://gsap.com)
[![D3](https://img.shields.io/badge/D3-charts-F9A03C?style=for-the-badge&logo=d3dotjs&logoColor=white)](https://d3js.org)
[![Docker](https://img.shields.io/badge/Docker-one%20command-2496ED?style=for-the-badge&logo=docker&logoColor=white)](docker-compose.yml)
<br/>
[![Tests](https://img.shields.io/badge/tests-70%20Python%20%C2%B7%208%20web%20%C2%B7%2031%20dbt-2ea44f?style=for-the-badge)](tests/)

<br/>

*Central Statistics Office · European Central Bank · OECD · Internet Archive · free tiers only*

</div>

---

## 🌐 Live

**[The website](https://abinashprasana.github.io/irish-stats-vintages/)** shows each series as it was known on a date you choose, the biggest revision on record, how far first figures move, and what changed this week. **[The API](https://vintage-api-fv9r.onrender.com/docs)** serves the same answers to anyone.

The API runs on Render's free plan and sleeps after 15 minutes without visitors, so the first visit after a pause can take about a minute. The page says so while it waits.

---

## 📖 What this is

Official statistics get revised. GDP for a quarter is published, then changed a month later, then again a year after that. The latest download only shows today's number, so the figure a journalist quoted or a forecaster used last spring is gone.

Vintage keeps the versions. Every value carries **two dates**: the period it describes, and the day it became known. So you can ask what was known about Irish GDP on 31 January 2017, see how far first releases usually move, and read a weekly list of what the sources changed.

> 🔎 Keeping data vintages is an established idea (the St. Louis Fed's ALFRED, the ECB Real Time Database, Croushore and Stark). This project does not claim to be new. What it adds is an open, automated capture of Irish series, a revision band and a weekly feed of changes.

---

## ⚡ Quick stats

<div align="center">

| 📈 Series captured | 🗂️ Values held | ✏️ Periods revised | 🏛️ Archive copies | 📏 Revision bands | 🔌 API endpoints |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **11** | **7,465** | **722** | **21** | **5** | **8** |

| 🐍 Python tests | 🧩 Web tests | 🧱 dbt checks | 🕰️ Oldest edition | 💸 Running cost |
|:---:|:---:|:---:|:---:|:---:|
| **70** | **8** | **31** | **2015** | **free tiers only** |

</div>

<sub>Figures from the live API and the test suites on 30 November 2026. They grow as the daily capture adds versions.</sub>

---

## 🕰️ Where the history comes from

Every value says which kind of history it is (`vintage_origin`).

| | Kind | What it is |
|:--:|:--|:--|
| 🌍 | **Source history** (`source_history`) | The OECD's Main Economic Indicators revisions database keeps every monthly edition. Three Irish series come from it, back to 2015: the unemployment rate, GDP growth and retail volume growth. These are the OECD's republication and can differ from the CSO's own figures. Each value is dated at the end of its edition's month, because the OECD gives only the month. |
| 🏛️ | **Archived history** (`web_archive`) | The CSO serves only its latest figures, but the Internet Archive saved some of its API answers. 21 copies, back to November 2020, are loaded for five CSO tables, each carrying the CSO's own release time. |
| 👁️ | **Observed history** (`observed`) | Everything this archive captures itself, daily since 29 November 2026. The ECB gives the date each current value took effect, which shows Irish HICP values unrevised since release. |

The plan was also to load past versions from the ECB. A check on 29 November 2026 asked for history on 54 Irish series and two euro area series, and no request returned an older value. The reason is unverified. The full results are in [docs/GATE_RESULTS.md](docs/GATE_RESULTS.md).

---

## 🧠 How it works

```mermaid
flowchart LR
    classDef src   fill:#0f766e,color:#fff,stroke:#115e59
    classDef flow  fill:#1d4ed8,color:#fff,stroke:#1e40af
    classDef store fill:#334155,color:#fff,stroke:#1e293b
    classDef out   fill:#c2410c,color:#fff,stroke:#9a3412

    CSO["☘️ CSO PxStat<br/>tables that changed"]:::src
    ECB["🇪🇺 ECB Data Portal<br/>Irish HICP"]:::src
    OECD["🌍 OECD revisions database<br/>every edition"]:::src
    IA["🏛️ Internet Archive<br/>old CSO answers, loaded once"]:::src

    subgraph RUN["⏰ GitHub Actions · daily at 12:30 UTC"]
        direction LR
        CAP["📥 Capture<br/>one request per second per host"]:::flow
        RAW[("🧾 Raw responses<br/>gzip · SHA-256")]:::store
        ING["🔍 Parse and validate<br/>pandera schemas"]:::flow
        OBS[("🗂️ Append only Parquet<br/>period · known on")]:::store
        DBT["🧱 dbt in DuckDB<br/>as-of · revisions · diffs"]:::flow
        CAP --> RAW --> ING --> OBS --> DBT
    end

    API["🔌 Read only API<br/>FastAPI on Render"]:::out
    WEB["🖥️ Website<br/>Svelte on GitHub Pages"]:::out
    FEED["📰 Weekly feed<br/>JSON and Markdown"]:::out

    CSO --> CAP
    ECB --> CAP
    OECD --> CAP
    IA -.-> ING
    DBT --> API --> WEB
    DBT --> FEED
```

Each daily run commits the new data to this repository, and each commit rebuilds the API on Render, so the website always reads the latest versions. Dagster describes the steps and their order, but nothing runs a Dagster server: GitHub Actions starts it once a day. [docs/DESIGN.md](docs/DESIGN.md) explains every rule.

---

## 🖥️ The website

A Svelte site in [web/](web/), built for GitHub Pages, that reads the API in the visitor's browser. Dark, with one safelight orange: a figure published and then revised is like a photograph printed again.

| Section | What it shows |
|:--|:--|
| 🏠 **Hero** | The eight latest figures, each a small chart, plus the archive's totals. |
| ⏱️ **Two clocks** | A labelled example of the two time axes: a figure published, revised, then changed back. |
| 🔦 **Biggest revision** | For each OECD series, the period whose answer moved most, as a step chart through every edition. |
| 🎚️ **Time machine** | Pick a series and drag the date. The chart redraws with only what had been published by then, earlier versions behind it. |
| 📏 **Revisions** | How far first releases move for each series, as a band from the 10th to the 90th percentile, or how many periods it still needs. |
| 📰 **This week** | Every change the sources published in the last seven days, and the series retired or replaced. |
| 📚 **Method** | How the archive is kept, its limits and its sources. |

Every number on screen comes from the API. The only made-up figures are in the two clocks example, which says so. It works at phone width, under reduced motion (add `?motion=reduced` to try it), and with privacy blockers such as Brave Shields.

---

## 🔌 API

| Request | Answer |
|:--|:--|
| `GET /health` | Whether the database can be read, and when a source was last asked |
| `GET /summary` | The same answer, for the website, because privacy blockers stop pages calling `/health` |
| `GET /series` | Every series with its status and how far back its record goes |
| `GET /series/{id}/asof?date=2026-11-29` | What was known at the end of that day, UTC |
| `GET /series/{id}/vintages?period=2026-09` | Every value held for one period |
| `GET /series/{id}/history` | Every value held for a series, for the website's date scrubber |
| `GET /series/{id}/revisions` | First release against latest, with a band once history allows |
| `GET /feed/changes?since=2026-11-29` | What the sources published since that date |

Read only, no keys. Answers are cached for an hour, and only the website may read them from another site. Try it at **[/docs](https://vintage-api-fv9r.onrender.com/docs)**.

---

## 📈 Series

| | Series | Source | Compared as |
|:--:|:--|:--|:--|
| 🛒 | Consumer Price Index | CSO `CPM20` | level |
| 🏠 | Residential Property Price Index | CSO `HPM09` | level |
| 👷 | Monthly unemployment rate | CSO `MUM01` | level |
| 🏭 | GDP at constant market prices | CSO `NAQ03` | none, levels are re-referenced each year |
| 🧺 | Modified total domestic demand | CSO `NAQ05` | none, levels are re-referenced each year |
| 🚢 | Total merchandise exports | CSO `TSM01` | level |
| 🛍️ | Retail sales volume | CSO `RSM08` | level |
| 💶 | Ireland HICP, annual rate | ECB (compiled by Eurostat) | level |
| 🌍 | Unemployment rate | OECD revisions database | level |
| 🌍 | GDP volume | OECD revisions database | growth on the previous quarter |
| 🌍 | Retail trade volume | OECD revisions database | growth on the previous month |

The OECD's GDP and retail figures are levels that get rebased, which moves every period at once and would look like a mass revision. So they are compared as growth, computed by this archive inside each edition, which cancels the rebase. The old CSO table `CPM01` is retired and the ECB's discontinued `ICP` series is marked replaced. The reasons are in [config/series.yaml](config/series.yaml).

---

## 🛡️ How values are kept honest

<details>
<summary><b>🧾 Nothing is ever overwritten</b></summary>

<br/>

Raw responses are stored gzipped and named by their SHA-256 hash. Observations are append only Parquet files, one per series and response, never rewritten. A value that goes from A to B and back to A gives three rows, so the answer for any date stays right. The DuckDB database is rebuilt from these files by dbt and is not committed.

</details>

<details>
<summary><b>📅 A value is never dated earlier than it could have been known</b></summary>

<br/>

The source's own timestamp is used where it can be trusted. A timestamp later than our fetch is capped at the fetch time. If a source changes a value without moving its timestamp, the row is dated when we saw it, because using the old timestamp would claim the new value was known on a day we saw the old one. A property test found that case before the rule existed.

</details>

<details>
<summary><b>📏 Revisions count only real first releases</b></summary>

<br/>

A period counts only if its first release is on record and the source has published again since. A period's first value counts as its first release only if it was the newest period in that release, the same rule for daily captures, archive copies, ECB validity dates and OECD editions. A band is given once 8 periods qualify. Eight is a design choice, not a statistical rule. The bands were checked against an independent recalculation from the raw files.

</details>

<details>
<summary><b>🔒 The API cannot be talked into anything</b></summary>

<br/>

It only reads. Every query is parameterised, series ids and dates are validated before any query runs, errors never show internals, and it sends `nosniff` and `no-referrer` headers. Only the website's address may read answers from another site. A review sent about 400 hostile and boundary requests at it with no server error, and found no known vulnerability in any Python or npm dependency.

</details>

<details>
<summary><b>✅ Answers agree with each other</b></summary>

<br/>

The as-of rule is written once, as a DuckDB table macro, and the marts, the API and the property tests all call it. An experiment rebuilt 233 as-of answers from each series' full history and compared them with the API: no mismatch.

</details>

---

## 🧪 Testing

| Layer | What it proves | Count |
|:--|:--|--:|
| 🐍 **Python** (pytest, Hypothesis) | Capture, parsing of JSON-stat 1.0 and 2.0 and SDMX, dating rules, the as-of query as property tests, OECD editions, archive loading, every API endpoint, CORS and headers | **70** |
| 🧱 **dbt** | Not null, unique and accepted values on the models and sources. Source freshness is checked separately in the daily run | **31** |
| 🧩 **Web** (Vitest) | Number, period and unit formatting, and day counting | **8** |
| 🔁 **CI** (GitHub Actions) | Lint, format, all of the above and a production build of the site, on every push | every push |

No test calls a live source: captures are tested against recorded responses.

---

## 📁 Project structure

```
irish-stats-vintages/
├── 🐍 src/vintage/
│   ├── 🌐 sources/          CSO, ECB and OECD clients, one request per second per host
│   ├── 🔍 parse/            JSON-stat 1.0 and 2.0, SDMX CSV, OECD editions
│   ├── 🗂️ store/            raw responses, append only observations, pandera schemas
│   ├── 🔌 api/              FastAPI app and response models
│   ├── 📰 feed/             weekly feed in JSON and Markdown
│   ├── 📥 capture.py        one capture of every source
│   ├── 🧮 ingest.py         raw responses into observations
│   └── 🏛️ backfill.py       Internet Archive copies of CSO tables, run once
├── 🧱 dbt/models/           staging, vintages, as-of, revisions, release diffs, catalogue
├── ⏰ orchestration/        Dagster assets, run from GitHub Actions
├── 🖥️ web/                  Svelte site: sections, charts, the mark
├── 🗃️ data/                 raw responses, observations, run records
├── 📰 feed/                 weekly feeds
├── ⚙️ config/               series and revision settings
├── 🧪 tests/                unit, property and API tests
├── 📚 docs/                 design, data sources, gate results, roadmap, brand
├── 🐳 Dockerfile            the API image
└── 🚀 render.yaml           the free Render service
```

---

## ⚙️ How to run

**1. Start the API** (builds the database from the committed data)

```bash
docker compose up --build
```

Then open http://localhost:8000/docs. If port 8000 is taken, set `VINTAGE_PORT` first.

<details>
<summary>🐍 Without Docker</summary>

```bash
uv sync
uv run python -m vintage.ingest
uv run dbt build --project-dir dbt --profiles-dir dbt
uv run uvicorn vintage.api.app:app
```

</details>

**2. Run the website**, with the API on port 8770

```bash
cd web
npm install
echo VITE_API_URL=http://127.0.0.1:8770 > .env.local
npm run dev
```

**3. Run the tests**

```bash
uv run pytest && uv run ruff check .
cd web && npm test
```

<details>
<summary>📥 Capture new data yourself</summary>

The same pipeline the daily workflow runs. Set `CONTACT` to a web address or email the sources can use to reach you.

```bash
uv run dbt parse --project-dir dbt --profiles-dir dbt
uv run dagster asset materialize -f orchestration/definitions.py --select "raw_cso,raw_ecb,raw_oecd,capture/observations,capture/series,stg_cso,stg_ecb,stg_oecd,vintages,mart_asof,mart_release_diff,mart_revisions,mart_series_catalogue,capture_health"
```

</details>

---

## ☁️ Deploy

| Piece | What it does |
|:--|:--|
| 🚀 [`render.yaml`](render.yaml) | The API as a free Docker web service in Frankfurt. Each commit rebuilds it, so each daily data commit refreshes it. |
| 🌐 [`pages.yml`](.github/workflows/pages.yml) | Builds the site and publishes it on GitHub Pages. Skipped while the `API_URL` variable is unset. |
| ⏰ [`daily_capture.yml`](.github/workflows/daily_capture.yml) | Captures every source at 12:30 UTC and commits what changed. |
| 📰 [`weekly_feed.yml`](.github/workflows/weekly_feed.yml) | Writes the weekly feed every Monday. |
| 🔁 [`ci.yml`](.github/workflows/ci.yml) | Lint, tests, dbt and the site build on every push. |

No Render database and no Render cron: GitHub Actions does the scheduled work, and the data lives in this repository.

---

## ✅ What is verified and what is not

| | Item | State |
|:--:|:--|:--|
| ✅ | Tests, property tests and `dbt build` | Pass locally and on GitHub |
| ✅ | API and website | Live since 30 November 2026, tested end to end in a browser |
| ✅ | Daily capture on GitHub | First run passed on 30 November 2026, started by hand. A scheduled run is not yet observed |
| ✅ | Weekly feed on GitHub | Ran on its schedule on 30 November 2026 |
| ✅ | Revision statistics | Match an independent recalculation from the raw files, 30 November 2026 |
| ✅ | OECD rate limit | 60 downloads an hour, stated by the OECD. The daily run makes three |
| ❔ | CSO and ECB rate limits | Unverified. None is stated where we looked |
| ❔ | Why ECB history requests return no older values | Unverified |

---

## ⚠️ Limits

**📅 CSO and ECB history starts at the first capture**, except for the Internet Archive copies of five CSO tables. Those have gaps between copies, so a period first seen in a later copy is marked `first_held`, not `new`, and its first release is not known.

**🕰️ An early date can still return CSO or ECB values**, placed there by the source's own timestamp. The answer says so.

**📏 Bands need 8 qualifying periods.** Until then a series returns `insufficient_history`: at least nine months of captures for monthly series, longer for quarterly.

**🌍 OECD values are dated at the end of their edition's month**, so they may look known later than they were, never earlier.

**⚖️ Revisions are pooled across periods of different ages**, so older periods have had longer to move.

**🔄 A unit or index change stops a series** until the configuration is updated. A rebase that keeps the same unit label would look like a mass revision.

**👀 A value changed and changed back between two captures is never seen.**

**⏰ Scheduled GitHub workflows are best effort** and can run hours late or be skipped.

**💤 The free API sleeps when idle**, so the first request after a pause is slow.

---

## 📚 Data sources and licences

- ☘️ **Central Statistics Office, Ireland.** Source: CSO, https://data.cso.ie. The CSO states that statistical information on its website is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Licences of individual tables are unverified beyond that statement.
- 🇪🇺 **European Central Bank.** Source: ECB statistics. The Irish harmonised inflation series is compiled by Eurostat and fetched from the ECB Data Portal. Source: Eurostat.
- 🌍 **OECD.** OECD (2026), Main Economic Indicators: original release data and revisions database, https://data-explorer.oecd.org (accessed on 30 November 2026). The OECD terms allow reuse for any purpose with this citation. Whether any series carries third party restrictions is unverified.
- 🏛️ **Internet Archive.** Copies of the CSO's own API answers, saved by the Wayback Machine. The figures in them are the CSO's.

Published values are not altered. This project selects series, writes periods in one format and records when each value was seen. The two OECD growth series are calculated by this archive from published levels. No source endorses this project. Details are in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

No licence has been chosen for the code yet.

---

## 🗺️ Roadmap

Forecasting and backtests that only see what was known on the date they pretend to run, through the same as-of query. None of it is built yet. See [docs/ROADMAP.md](docs/ROADMAP.md).

---

## 👤 Author

**Abinash Prasana Selvanathan**

*If this was useful, a ⭐ on the repo is welcome.*
