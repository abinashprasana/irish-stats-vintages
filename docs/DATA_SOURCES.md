# Data sources

Facts here were checked on 29 November 2026 unless marked unverified.

## CSO PxStat

| | |
|---|---|
| Publisher | Central Statistics Office, Ireland |
| Changed tables | `https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadCollection/{date}` |
| One table | `https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{matrix}/JSON-stat/2.0/en` |
| Key needed | No |
| Format | JSON-stat 2.0 |
| Licence | The [CSO copyright policy](https://www.cso.ie/en/aboutus/whoweare/copyrightpolicy/) states CC BY 4.0 for statistical information on its website. Licence of each table: unverified |
| Rate limits | Unverified. None met at one request per second |
| Access from GitHub Actions | Verified: the daily capture ran there on 30 November and 1 December 2026 |

Tables captured: `CPM20`, `HPM09`, `MUM01`, `NAQ03`, `NAQ05`, `TSM01`, `RSM08`.

Quirks:

* The collection writes times as `...:00Z` and a table writes `...:00.000Z`. They are compared as
  times, not as text.
* The `version` field in a table is the JSON-stat format version, not a data version.
* A table holds many series. `config/series.yaml` names one code for each dimension.
* The collection for two weeks of updates is about 7 MB, and for 90 days about 11 MB.
* In the unfiltered collection, `href` links pointed at a development host (reported in the project
  brief, not rechecked). Data addresses are built from the table code instead.
* `extension.reasons` can say why a table changed, for example "Planned Routine Revision". It is
  kept in the raw response and not yet used.
* `CPM01` was last updated 2026-01-15 with data to December 2025 and was absent from the tables
  updated in the 90 days to 29 November 2026. The reason and its replacement are unverified.

## ECB Data Portal

| | |
|---|---|
| Publisher | European Central Bank. The series captured is compiled by Eurostat |
| Series | `https://data-api.ecb.europa.eu/service/data/{flow}/{key}?includeHistory=true&format=csvdata` |
| Key needed | No |
| Series captured | `HICP.M.IE.N.000000.4D0.ANR` |
| Reuse | The [ESCB reuse policy](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html) allows free reuse if the source is quoted and the statistics are not modified. It does not cover third party data without the originator's permission |
| Third party data | The [Eurostat copyright notice](https://ec.europa.eu/eurostat/help/copyright-notice) authorises reuse of its statistical data if the source is acknowledged and changes are stated |
| Rate limits | Unverified. The API help page states none |
| Access from GitHub Actions | Verified: the daily capture ran there on 30 November and 1 December 2026 |

Attribution: "Source: ECB statistics." and "Source: Eurostat."

Quirks:

* The `ICP` dataset was discontinued on 4 February 2026 and replaced by `HICP`.
* `includeHistory=true` returned no older value for any series tested, although the
  [API help](https://data.ecb.europa.eu/help/api/data) says it returns previous versions. Reason
  unverified.
* `Delete` rows carry `VALID_TO` and no value.
* From about 10 December 2026, `includeHistory=true` no longer adds `ACTION`, `VALID_FROM` or
  `VALID_TO`, in CSV, SDMX-ML or JSON. The only date left is the response's own, the time of the
  request. ECB values captured since then are dated when they were fetched. Checked on
  14 and 26 December 2026.
* `updatedAfter` returns only changed rows, and without `VALID_FROM`. The capture therefore fetches
  the whole series each time and compares hashes.
* The HICP series lists months from 1989 with no value before 1997.
* The ECB Real-Time Database is on the portal as dataflow `RTD`. On 29 November 2026 its 278 series
  covered the euro area (`S0`), the United States and Japan, with no Irish series, so it cannot
  supply Irish vintages.
* National accounts and labour flows are published under the `ESTAT` and `EUROSTAT` agencies, not
  `ECB`.

## OECD revisions database

| | |
|---|---|
| Publisher | OECD. The figures are the OECD's republication of national data |
| Dataflow | `OECD.SDD.STES,DSD_STES_REVISIONS@DF_STES_REVISIONS,4.0` (Main Economic Indicators original release data and revisions database) |
| Series | `https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES_REVISIONS@DF_STES_REVISIONS,4.0/{key}.?startPeriod=2015-01&format=csvfile` |
| Key needed | No |
| Series captured | `IRL.M.UNEMP.PT_LF._T`, `IRL.Q.B1GQ_Q.XDC._T`, `IRL.M.TOVM.IX.G47` |
| Key order | REF_AREA, FREQ, MEASURE, UNIT_MEASURE, ACTIVITY, EDITION. A key with fewer than six positions is refused with 403 |
| Licence | The [OECD terms](https://www.oecd.org/en/about/terms-conditions.html) allow reuse for any purpose with a citation. Third-party restrictions on these series: unverified |
| Rate limit | 60 downloads an hour, stated in the [OECD API guidance](https://www.oecd.org/en/data/insights/data-explainers/2024/11/Api-best-practices-and-recommendations.html) |
| Access from GitHub Actions | Verified: the daily capture ran there on 30 November and 1 December 2026 |

Attribution: OECD (2026), Main Economic Indicators: original release data and revisions database,
https://data-explorer.oecd.org (accessed on 30 November 2026).

Quirks, checked on 30 November 2026:

* `EDITION` is a month such as `202611`. The day of release is not given, so a value is dated at the
  end of its edition's month.
* Each edition is a full snapshot, so every response repeats all older editions. Ingestion keeps a
  version only when its value differs from the last one stored for that period.
* Values carry float noise, for example `4.09999999999999`. They are rounded to the `DECIMALS`
  column before comparing.
* The newest edition can be missing from an answer and return days later. Retail trade edition
  `202612` was served on 13 December 2026, missing on the 14th, back on the 18th, missing on the
  19th and back on the 22nd, with the same values each time. Reason unverified.
* Irish consumer prices are not in the database for Ireland.
* Rebases: retail trade and industrial production were rescaled in the October 2018 edition, every
  period by the same ratio (0.903 and 0.63). GDP volume levels shift each summer when the CSO
  re-references its chain-linked figures. This is why those series are compared as growth.
* The unemployment rate here can differ from the CSO's own monthly figure. On 30 November 2026 the
  OECD gave 5.0% for September 2026 and the CSO 4.8%.

## Internet Archive copies of CSO tables

The CSO's public API serves only the live version of a table. Its documented method for reading
an earlier release, `ReadPreDataset`, needs Windows sign-in. A `release` number passed to the
public `ReadDataset` is ignored: on 30 November 2026 releases 1 to 999999 all returned the live
table.

The Internet Archive's Wayback Machine has saved some answers of the CSO API. Each saved copy is
the table as published then, with the CSO's own `updated` time inside it.

| | |
|---|---|
| Index | `https://web.archive.org/cdx/search/cdx?url=ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{matrix}/JSON-stat/*&output=json&filter=statuscode:200&collapse=digest` |
| One copy | `https://web.archive.org/web/{timestamp}id_/{original address}` |
| Loaded by | `python -m vintage.backfill`, run once by hand, two seconds between requests |
| Origin label | `web_archive` |

Copies loaded on 30 November 2026, one per CSO release:

| Table | Copies | Earliest release |
|---|---|---|
| `TSM01` goods exports | 11, all JSON-stat 1.0 | 16 November 2020 |
| `RSM08` retail sales | 5 | 28 January 2025 |
| `HPM09` property prices | 2 | 15 December 2021 |
| `NAQ03` GDP, `NAQ05` domestic demand | 1 each | 6 March 2025 |
| `MUM01` unemployment | 1, the same release as the first capture | 4 November 2026 |
| `CPM20` consumer prices | none | |

Quirks:

* Copies before 2025 are JSON-stat 1.0, which keeps `id`, `size` and `role` inside `dimension`
  and calls the unit label `base`. The parser reads both versions.
* Older retail copies label the unit "Base 2021=100" where today it reads "Base Year 2021=100".
  The values match on overlapping months (June 2024: 112.0 then, 111.7 now), so
  `config/series.yaml` names the older wording as an alias.
* GDP and domestic demand levels are re-referenced each year. Between the March 2025 copy and
  today all 120 shared quarters rose by 2.3% to 15%, so no level revisions are given for them.
* Which tables have copies is down to what the Internet Archive happened to save.

## Requests made

The daily run makes one CSO collection request, one request for each CSO table that changed
or was last fetched a week ago, one
ECB request and three OECD requests. Requests to one host are never made in parallel and are at least one second apart.
Server errors and 429 responses are retried twice with a longer wait.
