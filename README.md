<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.svg">
    <img alt="Vintage" src="docs/brand/logo-light.svg" width="320">
  </picture>
</h1>

<div align="center">

**An open archive of Irish economic statistics that keeps every version it can find, so you can ask what was known about a figure on any date.**

[![Live website](https://img.shields.io/badge/%E2%96%B6%20LIVE%20WEBSITE-OPEN-1e1517?style=for-the-badge&labelColor=f2b51d)](https://abinashprasana.github.io/irish-stats-vintages/)
[![Live API](https://img.shields.io/badge/%E2%96%B6%20LIVE%20API-DOCS-1e1517?style=for-the-badge&labelColor=92b3c1)](https://vintage-api-fv9r.onrender.com/docs)
<br/>
[![CI](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/ci.yml/badge.svg)](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/ci.yml)
[![Daily capture](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/daily_capture.yml/badge.svg)](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/daily_capture.yml)
[![Weekly feed](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/weekly_feed.yml/badge.svg)](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/weekly_feed.yml)
[![Pages](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/pages.yml/badge.svg)](https://github.com/abinashprasana/irish-stats-vintages/actions/workflows/pages.yml)
<br/>
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![uv](https://img.shields.io/badge/uv-packaging-DE5FE9?style=for-the-badge&logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
[![FastAPI](https://img.shields.io/badge/FastAPI-read%20only-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![DuckDB](https://img.shields.io/badge/DuckDB-2.0-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)](https://duckdb.org)
<br/>
[![dbt](https://img.shields.io/badge/dbt-1.12-FF694B?style=for-the-badge&logo=dbt&logoColor=white)](https://www.getdbt.com)
[![Dagster](https://img.shields.io/badge/Dagster-assets-4F43DD?style=for-the-badge)](https://dagster.io)
[![Docker](https://img.shields.io/badge/Docker-one%20command-2496ED?style=for-the-badge&logo=docker&logoColor=white)](docker-compose.yml)
[![Render](https://img.shields.io/badge/Render-free%20plan-46E3B7?style=for-the-badge&logo=render&logoColor=black)](render.yaml)
<br/>
[![Svelte](https://img.shields.io/badge/Svelte-5-FF3E00?style=for-the-badge&logo=svelte&logoColor=white)](https://svelte.dev)
[![Vite](https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev)
[![three.js](https://img.shields.io/badge/three.js-3D%20ground-1e1517?style=for-the-badge&logo=threedotjs&logoColor=white)](https://threejs.org)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-daily-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows)
<br/>
[![CSO](https://img.shields.io/badge/data-CSO%20Ireland-169B62?style=flat-square)](https://data.cso.ie)
[![ECB](https://img.shields.io/badge/data-ECB-003299?style=flat-square)](https://data.ecb.europa.eu)
[![OECD](https://img.shields.io/badge/data-OECD-0B3C6B?style=flat-square)](https://data-explorer.oecd.org)
[![Internet Archive](https://img.shields.io/badge/data-Internet%20Archive-555555?style=flat-square&logo=internetarchive&logoColor=white)](https://web.archive.org)
<br/>
[![Tests](https://img.shields.io/badge/tests-91%20Python%20%C2%B7%2018%20web%20%C2%B7%2025%20dbt-2ea44f?style=flat-square)](tests/)
[![Last commit](https://img.shields.io/github/last-commit/abinashprasana/irish-stats-vintages?style=flat-square&label=last%20capture%20or%20change)](https://github.com/abinashprasana/irish-stats-vintages/commits/main)

<br/>

*Two dates on every number · Nothing overwritten · Free tiers only*

</div>

---

## 🗂️ What this is

Vintage is an archive for Irish economic figures that remembers. Government statistics like GDP, inflation, unemployment and exports are published, then quietly corrected for months or years afterwards. Vintage stores every version it can find, each with the date it was published, so you can see a figure as it stood on any day in the past.

It does three things, by itself, on free services:

- 📥 **Collects** 11 Irish series every day from the Central Statistics Office, the European Central Bank and the OECD, plus older versions recovered from the Internet Archive.
- 🗄️ **Keeps** every version side by side, never overwriting one, so the history can't be lost.
- 🔎 **Answers** questions like *"what did we know about GDP on 1 May 2017?"* or *"how much do first figures usually change?"*, through a [website](https://abinashprasana.github.io/irish-stats-vintages/), an [open API](https://vintage-api-fv9r.onrender.com/docs) and a weekly feed of changes.

It's for anyone who needs to know what the numbers said at the time: journalists checking a past claim, economists testing a forecast fairly, or anyone curious how much official figures move.

---

## 🎬 See it in action

<div align="center">

https://github.com/user-attachments/assets/a8a0e4dc-8c90-458e-b334-aef93dae19df

</div>

A walk through the site, API and GitHub in under 4 minutes. It was recorded before the website was redesigned in December 2026, so the site looks different now:

**The problem** · **Two dates on every number** · **The biggest revision on record** · **The time machine**, dragged back to 31 January 2017 · **How far first figures move** · **What changed this week** · **The API** answering *"what was known on 1 May 2017?"* · **GitHub Actions** capturing the sources every day

---

## 📖 The problem

In April 2017 the OECD's figures said Irish GDP grew **2.46%** in the last quarter of 2016. Today the same quarter reads **10.78%**. The archive holds **46 versions** of it. Download the data now and you only get the last one, and the number people were actually working with in 2017 is gone.

```mermaid
xychart-beta
    title "Irish GDP growth in Q4 2016, as published in each edition (%)"
    x-axis ["Apr 2017", "Oct 2017", "Oct 2018", "Oct 2019", "Mar 2021", "Dec 2021", "Dec 2022", "Dec 2023", "Oct 2024", "Dec 2025", "Dec 2026"]
    y-axis "% change on previous quarter" 0 --> 16
    line [2.46, 5.82, 10.03, 11.17, 14.53, 11.78, 10.88, 10.91, 9.57, 9.42, 10.78]
```

<sub>Real values from the OECD's revisions database: 11 of the 46 versions, one per year or so. The peak, 14.53%, was the March 2021 edition.</sub>

**Vintage keeps every one of those versions.** Each value is stored with two dates, so you can ask what was known on any day, see how far first releases usually move, and get a weekly list of what the sources changed.

> 🔎 Keeping old versions isn't a new idea: the St. Louis Fed's ALFRED, the ECB's Real Time Database and Croushore and Stark's work all do it. What Vintage adds is an open, automated record for Irish series, a measure of how far first releases move, and a weekly feed of changes.

---

## 🌐 Try it

| | Where | What you can do |
|:--:|:--|:--|
| 🖥️ | **[Website](https://abinashprasana.github.io/irish-stats-vintages/)** | Dig down through every published version of a figure, laid one on another like peat, and read what was known on any date. See one GDP figure change 45 times, and how far first figures usually move. [More about it](#%EF%B8%8F-the-website) |
| 🔌 | **[API](https://vintage-api-fv9r.onrender.com/docs)** | Ask the same questions yourself. No key, read only. |
| 📰 | **[Weekly feed](feed/)** | A JSON and Markdown summary of what the sources changed each week. |

<sub>💤 The API runs on a free server that sleeps when nobody uses it, so its first answer after a quiet spell can take about a minute. The website doesn't wait for it.</sub>

---

## 🖥️ The website

An Irish bog lays down a new layer every year and keeps everything beneath it. The site shows the archive the same way: each release is a layer of ground, and to see what was known on a date, you dig down to it.

| | Section | What it does |
|:--:|:--|:--|
| 🌾 | **Surface** | Drag a peat corer down through every edition of Irish unemployment since 2015. The reading follows the corer as it goes. |
| 🪵 | **One figure** | Every version of a single GDP growth figure, as a core pulled from the ground. |
| ⛏️ | **Dig anywhere** | All 11 series on any date, as layers or a chart. One click picks the period and the date, and it can be played from the start. |
| 📏 | **Corrections** | How far first figures move, on average after 1, 2 and 3 years, and where most have ended up. |
| 📰 | **This week** | What the sources published or corrected in the last seven days. |
| 🧱 | **Method** | How the archive works, what it can't tell you, and where the figures come from. |

- **The ground is the data.** Its layers are drawn from the archive's own figures, in 3D with three.js, or flat where a device has no 3D.
- **It doesn't wait for the API.** The figures are written into the site after each capture, by the API's own functions, and dates are worked out in the browser.
- **One wind moves the scenery**, at speeds taken from [filmed crops](https://yakari.polytechnique.fr/Django-pub/documents/py2006rp-1pp.pdf). A button stops it, and it starts stopped for anyone whose device asks for less motion.
- **It works by mouse, touch and keyboard**, on phones and wide screens.

<sub>The painting, the plants and the 3D models of the corer, bog oak and moss were made with AI tools. The logo, colours and type are described in [docs/brand](docs/brand/README.md).</sub>

---

## ⚡ In numbers

<div align="center">

| 📈 Series | 🗂️ Versions held | ✏️ Periods revised | 🏛️ Archived copies | 📏 Revision bands | 🔌 Endpoints |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **11** | **7,799** | **757** | **21** | **5** | **8** |

</div>

<sub>On 26 December 2026. These grow as the daily capture finds new versions.</sub>

---

## ⏱️ Two dates on every number

Every value carries the **period** it describes and the day it became **known**. A made-up example shows why both matter:

<div align="center">

| Known on ↓ · Period → | Jan | Feb | Mar |
|:--|:--:|:--:|:--:|
| **5 Jan** | 1.0 | · | · |
| **12 Jan** | 1.5 ✏️ | 10 | · |
| **19 Jan** | 1.0 ↩️ | 12 ✏️ | 20 |

<sub>Example, not real data.</sub>

</div>

Read across a row to see what was known that day. Read down a column to see one figure's history. January was revised and then changed back, and that return gets its own row too, because a database that kept only distinct values would give the wrong answer for 19 January.

Here's the real thing. Asking the API what was known on 1 May 2017 returns the first published value (the answer below is trimmed to that one period):

```bash
curl "https://vintage-api-fv9r.onrender.com/series/oecd_gdp_growth/asof?date=2017-05-01"
```

```json
{
  "period": "2016-Q4",
  "value": 2.46,
  "published_at": "2017-04-30T23:59:59Z",
  "vintage_origin": "source_history"
}
```

---

## 🕰️ Where the old versions come from

Most sources only publish their latest figures, so the history has to come from somewhere else. It comes from three places, and every value says which one.

```mermaid
timeline
    title Three sources of history
    2015 : 🌍 OECD editions
         : every monthly edition from here on
    2020 : 🏛️ Internet Archive
         : first saved copy of a CSO table, November
    2026 : 👁️ Daily capture
         : this archive starts watching, 29 November
```

```mermaid
%%{init: {"theme": "base", "themeVariables": {"pie1": "#f2b51d", "pie2": "#b9814f", "pie3": "#92b3c1", "pieStrokeColor": "#1e1517", "pieSectionTextColor": "#1e1517", "pieTitleTextColor": "#888888", "pieLegendTextColor": "#888888"}}}%%
pie showData
    title Where the 7,799 versions came from
    "OECD editions" : 4663
    "Internet Archive copies" : 1787
    "Daily capture" : 1349
```

| | Source | What it gives |
|:--:|:--|:--|
| 🌍 | **OECD** (`source_history`) | Every monthly edition of its Main Economic Indicators. Three Irish series, back to 2015. These are the OECD's republished figures, so they can differ a little from the CSO's own. |
| 🏛️ | **Internet Archive** (`web_archive`) | Old answers from the CSO's API that the Wayback Machine happened to save. 21 copies fill in history for five CSO tables, each with the CSO's own release time. |
| 👁️ | **Daily capture** (`observed`) | Everything from the CSO and the ECB, every day since 29 November 2026. Until 10 December 2026 the ECB also said when each value took effect, which showed its Irish inflation figures unrevised since release. It stopped sending those dates then, so newer ECB values are dated when they're captured. |

The plan was to load the ECB's past versions too. A check on 29 November 2026 asked for history on 54 Irish series and two euro area ones, and not one request returned an older value. The reason is unverified. The results are in [docs/GATE_RESULTS.md](docs/GATE_RESULTS.md).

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
    OECD["🌍 OECD<br/>every edition"]:::src
    IA["🏛️ Internet Archive<br/>loaded once"]:::src

    subgraph RUN["⏰ GitHub Actions, daily at 12:30 UTC"]
        direction LR
        CAP["📥 Capture<br/>1 request per second per host"]:::flow
        RAW[("🧾 Raw answers<br/>gzip · SHA-256")]:::store
        ING["🔍 Parse and check<br/>pandera schemas"]:::flow
        OBS[("🗂️ Append-only Parquet<br/>period · known on")]:::store
        DBT["🧱 dbt in DuckDB<br/>as-of · revisions · diffs"]:::flow
        CAP --> RAW --> ING --> OBS --> DBT
    end

    API["🔌 API<br/>FastAPI on Render"]:::out
    WEB["🖥️ Website<br/>Svelte and three.js on GitHub Pages"]:::out
    FEED["📰 Weekly feed"]:::out

    CSO --> CAP
    ECB --> CAP
    OECD --> CAP
    IA -.-> ING
    DBT --> API
    DBT --> WEB
    DBT --> FEED
```

And here is one day in the life of the archive:

```mermaid
sequenceDiagram
    autonumber
    participant GA as ⏰ GitHub Actions
    participant S as ☘️🇪🇺🌍 Sources
    participant R as 📦 This repository
    participant API as 🔌 Render API
    participant W as 🖥️ Website
    participant V as 🙋 Visitor

    GA->>S: What changed since yesterday?
    S-->>GA: Changed tables and series
    GA->>GA: Keep the raw answer, add a row only where a value differs
    GA->>R: Commit the new data, signed by the owner
    R-->>API: The commit triggers a rebuild
    R-->>W: The site is built again with the new figures
    V->>W: Dig down to a date
    W-->>V: Worked out in the browser, no server needed
    V->>API: What was known on 1 May 2017?
    API-->>V: Only what had been published by then
```

A value is dated by the source's own timestamp where that can be trusted, and never later than the moment this archive saw it. If a source quietly changes a number without updating its timestamp, the new value is dated when it was seen instead. Dagster describes the steps, but nothing runs a Dagster server; GitHub Actions starts the job once a day. The full rules are in [docs/DESIGN.md](docs/DESIGN.md).

---

## 🔌 API

| Request | Answer |
|:--|:--|
| `GET /series` | Every series and how far back its record goes |
| `GET /series/{id}/asof?date=2017-05-01` | What was known at the end of that day, UTC |
| `GET /series/{id}/vintages?period=2016-Q4` | Every version of one period |
| `GET /series/{id}/history` | Every version of a series at once |
| `GET /series/{id}/revisions` | How first releases compare with today's values, with a band once there's enough history, and how far they had moved after 1, 2 and 3 years |
| `GET /feed/changes?since=2026-11-23` | What the sources published since that date, plus anything captured late since then |
| `GET /health` | Whether the database can be read and when each source was last asked |
| `GET /summary` | The same answer under another name, because privacy blockers stop web pages calling `/health` |

Answers are cached for an hour, and only the website may read them from another site. Try them all in the **[interactive docs](https://vintage-api-fv9r.onrender.com/docs)**.

<details>
<summary><b>📈 The 11 series</b></summary>

<br/>

| | Series | Source | Compared as |
|:--:|:--|:--|:--|
| 🛒 | Consumer Price Index | CSO `CPM20` | level |
| 🏠 | Residential Property Price Index | CSO `HPM09` | level |
| 👷 | Monthly unemployment rate | CSO `MUM01` | level |
| 🏭 | GDP at constant market prices | CSO `NAQ03` | no revisions given, see limits |
| 🧺 | Modified total domestic demand | CSO `NAQ05` | no revisions given, see limits |
| 🚢 | Total merchandise exports | CSO `TSM01` | level |
| 🛍️ | Retail sales volume | CSO `RSM08` | level |
| 💶 | Ireland HICP, annual rate | ECB, compiled by Eurostat | level |
| 🌍 | Unemployment rate | OECD | level |
| 🌍 | GDP volume | OECD | growth on the previous quarter |
| 🌍 | Retail trade volume | OECD | growth on the previous month |

The OECD's GDP and retail levels get rebased now and then, which moves every period at once and would look like a mass revision. Comparing growth, worked out inside each edition, cancels that out. Two more series are listed but no longer captured: the CSO's old price table `CPM01`, which stopped updating, and the ECB's `ICP` series, replaced by `HICP` in February 2026. The reasons for each choice are in [config/series.yaml](config/series.yaml).

</details>

---

## 🛡️ How the numbers stay honest

<details>
<summary><b>🧾 Nothing is ever overwritten</b></summary>

<br/>

Raw answers are kept gzipped and named by their SHA-256 hash. Values go into append-only Parquet files that are never rewritten, and a row is added only when a value differs from the last one held. The database is rebuilt from those files, so it can always be recreated from scratch.

</details>

<details>
<summary><b>📏 Revisions only count real first releases</b></summary>

<br/>

A period counts only if its first release is on record and the source has published again since. A period's first value counts as its first release only if that period was the newest one in the release. One rule covers daily captures, archive copies, ECB dates and OECD editions. A band appears once 8 periods qualify. The bands were checked against an independent recalculation from the raw files.

</details>

<details>
<summary><b>🔒 The API can only read</b></summary>

<br/>

Every query is parameterised, series ids and dates are checked before anything runs, errors never show internals, and responses carry `nosniff` and `no-referrer` headers. A review sent about 400 hostile and edge-case requests at it with no server error, and found no known vulnerability in any Python or npm dependency.

</details>

<details>
<summary><b>✅ Answers agree with each other</b></summary>

<br/>

The as-of rule is written once, as a DuckDB table macro, and the database models, the API and the property tests all call it. The website works the same rule out in the browser. A check compared the two on 1,785 series and dates: no mismatches.

</details>

<details>
<summary><b>🧪 Tests</b></summary>

<br/>

| Layer | What it covers | Count |
|:--|:--|--:|
| 🐍 Python (pytest, Hypothesis) | Capture, parsing of JSON-stat and SDMX, the dating rules, the as-of query as property tests, OECD editions, archive loading, revision measures, the weekly feed, every endpoint, CORS and headers, the files the website reads | **91** |
| 🧱 dbt | Checks that values are present, unique and from the allowed list, on the models and sources | **25** |
| 🧩 Web (Vitest) | What was known on a day, first releases, the shape of the ground, the wind, and how figures are written | **18** |

CI runs them all, plus lint and a production build of the site, on every push. No test calls a live source.

</details>

---

## ⚠️ Limits

- Consumer prices and Irish inflation have no archived copies, and the one copy of CSO unemployment is from the same release as the first capture, so their history starts on 29 November 2026. A revision can't be seen until the source publishes one after that.
- The Internet Archive copies have gaps between them, so for those tables some first releases are unknown.
- The OECD gives only the month of each edition, so its values are dated at the end of that month. They may look known slightly later than they were, never earlier.
- A revision band needs 8 qualifying periods. That number is a judgement call, not a statistical rule.
- GDP and domestic demand levels are re-referenced every year, which moves every quarter at once, so no revisions are given for them.

<details>
<summary><b>More limits</b></summary>

<br/>

- Asking about a date before the first capture can still return CSO or ECB values, placed there by the source's own timestamp. The answer says so.
- The revision band pools periods of different ages, so older periods have had longer to move. The API's `horizons` compare every period at the same age instead, but so far only the OECD series have enough history for them.
- The OECD's retail index has one decimal, so rounding alone could explain a growth change of 0.1 points. Those changes are kept and marked `within_rounding`.
- If a source changes a unit or index base for good, that series stops until the configuration is updated. A rebase that keeps the same unit label would look like a mass revision.
- A value that changes and changes back between two captures is never seen.
- GitHub runs scheduled workflows on a best-effort basis, so a capture can run hours late or be skipped.

</details>

<details>
<summary><b>✅ What is checked and what isn't</b></summary>

<br/>

| | Item | State |
|:--:|:--|:--|
| ✅ | Tests | Pass locally and on GitHub on every push |
| ✅ | Website and API | Live since 30 November 2026, redesigned on 26 December 2026 and tested end to end in a browser |
| ❔ | Website on a real phone | Tested at phone sizes in a desktop browser only |
| ✅ | Daily capture | Passed on GitHub on 30 November 2026, started by hand, and on its own schedule on 1 December 2026 |
| ✅ | Weekly feed | Ran on its schedule on 30 November 2026 |
| ✅ | Revision bands | Match an independent recalculation from the raw files |
| ✅ | OECD rate limit | 60 downloads an hour, stated by the OECD. The daily run makes three |
| ❔ | CSO and ECB rate limits | Unverified. None is stated where we looked |
| ❔ | Why the ECB returns no older versions | Unverified |

</details>

---

## ⚙️ Run it locally

```bash
docker compose up --build
```

That builds the database from the data in this repository and serves the API at http://localhost:8000/docs. If port 8000 is taken, set `VINTAGE_PORT` first.

<details>
<summary><b>Without Docker, the website, tests and a fresh capture</b></summary>

<br/>

With Python 3.12 and [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run python -m vintage.ingest
uv run dbt build --project-dir dbt --profiles-dir dbt
uv run uvicorn vintage.api.app:app --port 8770
```

The website carries its own copy of the figures, written from the database built above:

```bash
uv run python -m vintage.site web/public/data
cd web
npm install
npm run dev
```

Tests: `uv run pytest`, `uv run ruff check .` and, in `web/`, `npm test`.

To capture new data the way the daily workflow does, set `CONTACT` to a web address or email the sources can reach you at, then:

```bash
uv run dbt parse --project-dir dbt --profiles-dir dbt
uv run dagster asset materialize -f orchestration/definitions.py --select "raw_cso,raw_ecb,raw_oecd,capture/observations,capture/series,stg_cso,stg_ecb,stg_oecd,vintages,mart_asof,mart_release_diff,mart_revisions,mart_revision_horizons,mart_series_catalogue,capture_health"
```

</details>

<details>
<summary><b>📁 Project structure</b></summary>

<br/>

```
irish-stats-vintages/
├── 🐍 src/vintage/
│   ├── 🌐 sources/        CSO, ECB and OECD clients
│   ├── 🔍 parse/          JSON-stat 1.0 and 2.0, SDMX CSV, OECD editions
│   ├── 🗂️ store/          raw answers, append-only values, schemas
│   ├── 🔌 api/            the FastAPI app
│   ├── 📰 feed/           the weekly feed
│   ├── 🖥️ site.py         the figures the website carries
│   ├── 📥 capture.py      one capture of every source
│   ├── 🧮 ingest.py       raw answers into values
│   └── 🏛️ backfill.py     Internet Archive copies, run once
├── 🧱 dbt/models/         staging, versions, as-of, revisions, diffs, catalogue
├── ⏰ orchestration/      Dagster assets, run from GitHub Actions
├── 🖥️ web/                the Svelte website, its artwork and 3D models
├── 🗃️ data/               raw answers, values, run records
├── 📰 feed/               weekly feeds
├── ⚙️ config/             series and revision settings
├── 🧪 tests/              unit, property and API tests
├── 📚 docs/               design, data sources, gate results, roadmap, brand
├── 🐳 Dockerfile          the API image
└── 🚀 render.yaml         the free Render service
```

</details>

---

## 📚 Sources and licences

- ☘️ **Central Statistics Office, Ireland.** Source: CSO, https://data.cso.ie. The CSO states that statistical information on its website is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The licence of each individual table is unverified beyond that.
- 🇪🇺 **European Central Bank.** Source: ECB statistics. The Irish inflation series is compiled by Eurostat and fetched from the ECB Data Portal. Source: Eurostat.
- 🌍 **OECD.** OECD (2026), Main Economic Indicators: original release data and revisions database, https://data-explorer.oecd.org (accessed on 30 November 2026). The OECD's terms allow reuse for any purpose with this citation. Whether any series carries third-party restrictions is unverified.
- 🏛️ **Internet Archive.** Copies of the CSO's own API answers, saved by the Wayback Machine. The figures in them are the CSO's.

Published values are never changed. This project picks the series, writes periods in one format and records when each value was seen. The two OECD growth series are worked out by this archive from the published levels. No source endorses this project. Full details are in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

No licence has been chosen for the code yet. Forecasting and backtests that only see what was known on the date they pretend to run are possible next steps, not built yet ([docs/ROADMAP.md](docs/ROADMAP.md)).

---

<div align="center">

Made by **Abinash Prasana Selvanathan**

*If you find this useful, a ⭐ on the repository is always welcome.*

</div>
