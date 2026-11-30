<h1 align="center">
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
[![DuckDB](https://img.shields.io/badge/DuckDB-dbt-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)](https://duckdb.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Svelte](https://img.shields.io/badge/Svelte-5-FF3E00?style=for-the-badge&logo=svelte&logoColor=white)](https://svelte.dev)

</div>

---

## 📖 What this is

In April 2017 the OECD's figures said Irish GDP grew 2.5% in the last quarter of 2016. Today the same quarter reads 10.8%. It has been revised 44 times. If you download the data now, you only get 10.8%, and the number people were actually working with back then is gone.

Vintage keeps those older numbers. Every value is stored with two dates: the period it describes, and the day it became known. That lets you ask what was known about a series on any date, see how far first releases tend to move, and read a weekly list of what the sources changed.

It covers 11 Irish series, from consumer prices and unemployment to GDP, exports and retail sales. New versions are captured every day, and a weekly summary of changes is written to [feed/](feed/).

Keeping old versions of data isn't a new idea. The St. Louis Fed's ALFRED archive and the ECB's Real Time Database do it, and Croushore and Stark described the method. What Vintage adds is an open, automated record for Irish series, a measure of how far first releases move, and that weekly feed.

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
| 🌍 | Unemployment rate | OECD revisions database | level |
| 🌍 | GDP volume | OECD revisions database | growth on the previous quarter |
| 🌍 | Retail trade volume | OECD revisions database | growth on the previous month |

The OECD's GDP and retail levels get rebased now and then, which moves every period at once and would look like a mass revision. Comparing growth, worked out inside each edition, cancels that out. Two more series are listed but no longer captured: the CSO's old price table `CPM01`, which stopped updating, and the ECB's `ICP` inflation series, which the ECB replaced with `HICP` in February 2026. The reasons for each choice are in [config/series.yaml](config/series.yaml).

</details>

## 🌐 Try it

**[The website](https://abinashprasana.github.io/irish-stats-vintages/)** has a time machine: pick a series, drag the date back, and the chart redraws with only what had been published by then. It also shows the biggest revision on record and how much first figures usually move.

**[The API](https://vintage-api-fv9r.onrender.com/docs)** gives the same answers to anyone, with no key. It runs on a free server that sleeps when nobody uses it, so the first visit can take about a minute.

## ⚡ In numbers

<div align="center">

| 📈 Series | 🗂️ Versions held | ✏️ Periods revised | 🏛️ Archived copies | 📏 Revision bands |
|:---:|:---:|:---:|:---:|:---:|
| **11** | **7,465** | **722** | **21** | **5** |

</div>

<sub>On 30 November 2026. The counts grow as the daily capture finds new versions.</sub>

## 🕰️ Where the old versions come from

The hard part is that most sources only publish their latest figures. So the history comes from three places, and every value says which one:

- 🌍 **The OECD** keeps every monthly edition of its Main Economic Indicators. Three Irish series come from there, going back to 2015. These are the OECD's republished figures, so they can differ a little from the CSO's own.
- 🏛️ **The Internet Archive** happened to save some old answers from the CSO's API. 21 of those copies, going back to November 2020, fill in history for five CSO tables.
- 👁️ **This archive's own daily capture** since 29 November 2026, for everything from the CSO and the European Central Bank. The ECB does say when each current value took effect, which shows its Irish inflation figures haven't been revised since release.

The plan was to load the ECB's past versions too. On 29 November 2026 a check asked for history on 54 Irish series and two euro area ones, and not one request returned an older value. Why is unverified. The results are in [docs/GATE_RESULTS.md](docs/GATE_RESULTS.md).

## 🧠 How it works

```mermaid
flowchart LR
    classDef src   fill:#0f766e,color:#fff,stroke:#115e59
    classDef flow  fill:#1d4ed8,color:#fff,stroke:#1e40af
    classDef out   fill:#c2410c,color:#fff,stroke:#9a3412

    CSO["☘️ CSO"]:::src
    ECB["🇪🇺 ECB"]:::src
    OECD["🌍 OECD"]:::src
    CAP["📥 Daily capture<br/>GitHub Actions"]:::flow
    STORE["🗂️ Every version kept<br/>never overwritten"]:::flow
    DBT["🧱 dbt and DuckDB<br/>as-of answers, revisions"]:::flow
    API["🔌 API on Render"]:::out
    WEB["🖥️ Website"]:::out

    CSO --> CAP
    ECB --> CAP
    OECD --> CAP
    CAP --> STORE --> DBT --> API --> WEB
```

Once a day, GitHub Actions asks each source what changed and saves the raw answers. A new row is added only when a value differs from the last one held, and nothing is ever overwritten. dbt then builds the database the API reads. Each daily commit rebuilds the API on Render, so the website always shows the latest versions.

A value is dated by the source's own timestamp where that can be trusted, and never later than the moment this archive saw it. If a source quietly changes a number without updating its timestamp, the new value is dated when it was seen instead. The full rules are in [docs/DESIGN.md](docs/DESIGN.md).

## 🔌 API

| Request | Answer |
|:--|:--|
| `GET /series` | Every series and how far back its record goes |
| `GET /series/{id}/asof?date=2020-06-30` | What was known at the end of that day |
| `GET /series/{id}/vintages?period=2026-09` | Every version of one period |
| `GET /series/{id}/revisions` | How first releases compare with today's values |
| `GET /feed/changes?since=2026-11-23` | What the sources published since that date |

`/series/{id}/history` returns every version of a series at once, for the website's date slider. `/health` reports whether the database can be read and when each source was last asked, and `/summary` gives the same answer for the website, because privacy blockers such as Brave Shields stop pages calling `/health`. Answers are cached for an hour, and only the website may read them from another site. The full list is in the [API docs](https://vintage-api-fv9r.onrender.com/docs).

## ⚠️ Limits

- Consumer prices, CSO unemployment and Irish inflation have no archived copies, so their history only starts on 29 November 2026. A revision can't be seen until the source publishes one after that.
- The Internet Archive copies have gaps between them, so for those tables some first releases are unknown.
- The OECD gives only the month of each edition, so its values are dated at the end of that month. They may look known slightly later than they were, never earlier.
- A revision band needs 8 periods whose first release is on record. That number is a judgement call, not a statistical rule.
- GDP and domestic demand levels are re-referenced every year, which moves every quarter at once, so no revisions are given for them.

<details>
<summary><b>More limits</b></summary>

<br/>

- Asking about a date before the first capture can still return CSO or ECB values, placed there by the source's own timestamp. The answer says so.
- Revisions are pooled across periods of different ages, so older periods have had longer to move.
- If a source changes a unit or index base, that series stops until the configuration is updated. A rebase that keeps the same unit label would look like a mass revision.
- A value that changes and changes back between two captures is never seen.
- GitHub runs scheduled workflows on a best effort basis, so a capture can run hours late or be skipped.

</details>

<details>
<summary><b>✅ What is checked and what isn't</b></summary>

<br/>

| | Item | State |
|:--:|:--|:--|
| ✅ | Tests (70 Python, 8 web, 31 dbt checks) | Pass locally and on GitHub on every push |
| ✅ | Website and API | Live since 30 November 2026 and tested end to end in a browser |
| ✅ | Daily capture | First run passed on GitHub on 30 November 2026, started by hand |
| ✅ | Weekly feed | Ran on its schedule on 30 November 2026 |
| ✅ | Revision bands | Match an independent recalculation from the raw files |
| ✅ | OECD rate limit | 60 downloads an hour, stated by the OECD. The daily run makes three |
| ❔ | CSO and ECB rate limits | Unverified. None is stated where we looked |
| ❔ | Why the ECB returns no older versions | Unverified |

</details>

## ⚙️ Run it locally

```bash
docker compose up --build
```

That builds the database from the data in this repository and serves the API at http://localhost:8000/docs. If port 8000 is taken, set `VINTAGE_PORT` first. The website lives in [web/](web/), and [docs/](docs/) has the design notes and source details.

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

The website, pointed at that API:

```bash
cd web
npm install
echo VITE_API_URL=http://127.0.0.1:8770 > .env.local
npm run dev
```

Tests: `uv run pytest`, `uv run ruff check .` and, in `web/`, `npm test`. Add `?motion=reduced` to the site's address to see it without animation.

To capture new data the way the daily workflow does, set `CONTACT` to a web address or email the sources can reach you at, then:

```bash
uv run dbt parse --project-dir dbt --profiles-dir dbt
uv run dagster asset materialize -f orchestration/definitions.py --select "raw_cso,raw_ecb,raw_oecd,capture/observations,capture/series,stg_cso,stg_ecb,stg_oecd,vintages,mart_asof,mart_release_diff,mart_revisions,mart_series_catalogue,capture_health"
```

</details>

## 📚 Sources

- ☘️ **Central Statistics Office, Ireland.** Source: CSO, https://data.cso.ie. The CSO states that statistical information on its website is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The licence of each individual table is unverified beyond that.
- 🇪🇺 **European Central Bank.** Source: ECB statistics. The Irish inflation series is compiled by Eurostat and fetched from the ECB Data Portal. Source: Eurostat.
- 🌍 **OECD.** OECD (2026), Main Economic Indicators: original release data and revisions database, https://data-explorer.oecd.org (accessed on 30 November 2026). The OECD's terms allow reuse for any purpose with this citation. Whether any series carries third party restrictions is unverified.
- 🏛️ **Internet Archive.** Copies of the CSO's own API answers, saved by the Wayback Machine. The figures in them are the CSO's.

Published values are never changed. This project picks the series, writes periods in one format and records when each value was seen. The two OECD growth series are worked out by this archive from the published levels. No source endorses this project. Full details are in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

No licence has been chosen for the code yet. Forecasting and backtests, which would read only what was known on the date they pretend to run, are possible next steps but not built ([docs/ROADMAP.md](docs/ROADMAP.md)).

---

<div align="center">

Made by **Abinash Prasana Selvanathan** · *a ⭐ is always welcome*

</div>
