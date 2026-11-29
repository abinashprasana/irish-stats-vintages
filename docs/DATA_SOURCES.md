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
| Access from GitHub Actions | Unverified |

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
| Access from GitHub Actions | Unverified |

Attribution: "Source: ECB statistics." and "Source: Eurostat."

Quirks:

* The `ICP` dataset was discontinued on 4 February 2026 and replaced by `HICP`.
* `includeHistory=true` returned no older value for any series tested, although the
  [API help](https://data.ecb.europa.eu/help/api/data) says it returns previous versions. Reason
  unverified.
* `Delete` rows carry `VALID_TO` and no value.
* `updatedAfter` returns only changed rows, and without `VALID_FROM`. The capture therefore fetches
  the whole series each time and compares hashes.
* The HICP series lists months from 1989 with no value before 1997.
* The ECB Real-Time Database is on the portal as dataflow `RTD`. On 29 November 2026 its 278 series
  covered the euro area (`S0`), the United States and Japan, with no Irish series, so it cannot
  supply Irish vintages.
* National accounts and labour flows are published under the `ESTAT` and `EUROSTAT` agencies, not
  `ECB`.

## Requests made

The daily run makes one CSO collection request, one request for each CSO table that changed and one
ECB request. Requests to one host are never made in parallel and are at least one second apart.
Server errors and 429 responses are retried twice with a longer wait.
