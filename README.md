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

It covers 11 Irish series, from consumer prices and unemployment to GDP, exports and retail sales. New versions are captured every day.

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
- 👁️ **This archive's own daily capture** since 29 November 2026, for everything from the CSO and the European Central Bank.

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

Once a day, GitHub Actions asks each source what changed and saves the raw answers. A new row is added only when a value differs from the last one held, and nothing is ever overwritten. dbt then builds the database the API reads. Each daily commit rebuilds the API on Render, so the website always shows the latest versions. The rules for dating a value are in [docs/DESIGN.md](docs/DESIGN.md).

## 🔌 API

| Request | Answer |
|:--|:--|
| `GET /series` | Every series and how far back its record goes |
| `GET /series/{id}/asof?date=2020-06-30` | What was known at the end of that day |
| `GET /series/{id}/vintages?period=2026-09` | Every version of one period |
| `GET /series/{id}/revisions` | How first releases compare with today's values |
| `GET /feed/changes?since=2026-11-23` | What the sources published since that date |

`/health`, `/summary` and `/series/{id}/history` also exist. The full list is in the [API docs](https://vintage-api-fv9r.onrender.com/docs).

## ⚠️ Limits

- Consumer prices, CSO unemployment and Irish inflation have no archived copies, so their history only starts on 29 November 2026. A revision can't be seen until the source publishes one after that.
- The Internet Archive copies have gaps between them, so for those tables some first releases are unknown.
- The OECD gives only the month of each edition, so its values are dated at the end of that month. They may look known slightly later than they were, never earlier.
- A revision band needs 8 periods whose first release is on record. That number is a judgement call, not a statistical rule.
- GDP and domestic demand levels are re-referenced every year, which moves every quarter at once, so no revisions are given for them.

## ⚙️ Run it locally

```bash
docker compose up --build
```

That builds the database from the data in this repository and serves the API at http://localhost:8000/docs. The website lives in [web/](web/), and [docs/](docs/) has the design notes and source details.

## 📚 Sources

- ☘️ **Central Statistics Office, Ireland**, https://data.cso.ie, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- 🇪🇺 **European Central Bank.** Source: ECB statistics. The Irish inflation series is compiled by Eurostat. Source: Eurostat.
- 🌍 **OECD** (2026), Main Economic Indicators: original release data and revisions database, https://data-explorer.oecd.org.
- 🏛️ **Internet Archive**, for saved copies of the CSO's own answers.

Published values are never changed. The two OECD growth series are worked out by this archive from the published levels. No source endorses this project, and the licence terms are detailed in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md). No licence has been chosen for the code yet.

---

<div align="center">

Made by **Abinash Prasana Selvanathan** · *a ⭐ is always welcome*

</div>
