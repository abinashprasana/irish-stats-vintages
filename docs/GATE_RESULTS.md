# Gate results

Run on 2026-11-29 19:09 UTC from a local machine with httpx.

Access from GitHub Actions is **unverified** until this runs there.

## CSO PxStat

* Filter date used: 2026-11-15
* Tables updated since then: 405
* Largest `updated` value: 2026-11-27T11:00:00Z
* Fields on a collection item: dimension, extension, href, id, label, link, role, updated
* Monthly or quarterly tables in the list: 188

Table fetched: `HPM06`, Residential Property Price Index

* Time dimension: `TLIST(M1)` with 261 periods
* First period: `200501`. Last period: `202609`
* `updated` in the dataset: 2026-11-18T11:00:00.000Z
* `updated` for this table in the collection: 2026-11-18T11:00:00Z
* `extension.reasons`: ["Planned Routine Revision"]
* `extension.copyright`: {"name": "Central Statistics Office, Ireland", "code": "CSO", "href": "https://www.cso.ie/"}
* Top level keys: class, dimension, extension, href, id, label, link, note, role, size, updated, value, version
* `version` field: 2.0 (the format, not a vintage)
* `extension` keys: analytical, archive, contact, copyright, elimination, exceptional, experimental, language, matrix, official, product, reasons, reservation, subject
* Dimensions: `STATISTIC` (4), `TLIST(M1)` (261), `C02803V03373` (20)
* Rate limits: unverified. Licence of this table: unverified beyond the field above

## ECB Data Portal

* Dataflow `HICP` ECB: Indices of Consumer Prices
* Dataflow `ICP` ECB: Indices of Consumer prices
* Dataflow `MNA` ESTAT: National accounts, Main aggregates (Eurostat ESA2010 TP, table 1)
* Dataflow `LFSI` EUROSTAT: Labour Force Survey

### Irish headline HICP, new flow

Flow `HICP`, key `M.IE.N.000000.4D0.ANR`

* Rows: 454, series: 1, distinct periods: 454
* Last period: 2026-10
* VALID_FROM runs from 2026-01-28T10:00:09Z to 2026-11-18T12:50:43Z
* Delete rows: 1, of which carry a value: 0
* Rows holding a value that was later replaced: 0
* Series and period pairs with two or more different values: 0
* Series with at least one such period: 0
* Columns: KEY, FREQ, REF_AREA, ADJUSTMENT, ICP_ITEM, DATA_PROVIDER, ICP_SUFFIX, TIME_PERIOD, OBS_VALUE, EMBARGO_TIME, COMMENT_OBS, PRE_BREAK_VALUE, CONF_STATUS, OBS_STATUS, TRANSFORMATION, COMMENT_TS, TIME_PER_COLLECT, ADJU_DETAIL, UPDATE_STATUS, TIME_FORMAT, BREAKS, COMPILING_ORG, DATA_COMP, DISS_ORG, DOM_SER_IDS, UNIT_INDEX_BASE, COVERAGE, DECIMALS, SOURCE_AGENCY, TITLE, TITLE_COMPL, UNIT, UNIT_MULT, COMMENT_DSET, ACTION, VALID_FROM, VALID_TO

### Irish headline HICP, old flow (control)

Flow `ICP`, key `M.IE.N.000000.4.ANR`

* Rows: 517, series: 1, distinct periods: 444
* Last period: 2025-12
* VALID_FROM runs from 2013-10-16T09:00:14Z to 2026-01-07T10:00:01Z
* Delete rows: 157, of which carry a value: 0
* Rows holding a value that was later replaced: 0
* Series and period pairs with two or more different values: 0
* Series with at least one such period: 0
* Columns: KEY, FREQ, REF_AREA, ADJUSTMENT, ICP_ITEM, STS_INSTITUTION, ICP_SUFFIX, TIME_PERIOD, OBS_VALUE, OBS_STATUS, OBS_CONF, OBS_PRE_BREAK, OBS_COM, TIME_FORMAT, BREAKS, COLLECTION, COMPILING_ORG, DATA_COMP, DISS_ORG, DOM_SER_IDS, PUBL_ECB, PUBL_MU, PUBL_PUBLIC, UNIT_INDEX_BASE, COMPILATION, COVERAGE, DECIMALS, SOURCE_AGENCY, TITLE, TITLE_COMPL, UNIT, UNIT_MULT, ACTION, VALID_FROM, VALID_TO

### Irish series in MNA

Flow `MNA`, key `Q..IE.....B1GQ......`

* Rows: 1950, series: 16, distinct periods: 127
* Last period: 2026-Q3
* VALID_FROM runs from 2023-06-12T11:52:31Z to 2026-11-19T09:01:15Z
* Delete rows: 0, of which carry a value: 0
* Rows holding a value that was later replaced: 0
* Series and period pairs with two or more different values: 0
* Series with at least one such period: 0
* Columns: KEY, FREQ, ADJUSTMENT, REF_AREA, COUNTERPART_AREA, REF_SECTOR, COUNTERPART_SECTOR, ACCOUNTING_ENTRY, STO, INSTR_ASSET, ACTIVITY, EXPENDITURE, UNIT_MEASURE, PRICES, TRANSFORMATION, TIME_PERIOD, OBS_VALUE, OBS_STATUS, CONF_STATUS, PRE_BREAK_VALUE, COMMENT_OBS, EMBARGO_DATE, TIME_FORMAT, COMMENT_TS, COMPILING_ORG, CURRENCY, DATA_COMP, DECIMALS, DISS_ORG, LAST_UPDATE, REF_PERIOD_DETAIL, REF_YEAR_PRICE, REPYEAREND, REPYEARSTART, TABLE_IDENTIFIER, TIME_PER_COLLECT, TITLE, TITLE_COMPL, UNIT_MULT, COMMENT_DSET, ACTION, VALID_FROM, VALID_TO

### Irish series in LFSI

Flow `LFSI`, key `M.IE.....`

* Rows: 18936, series: 36, distinct periods: 526
* Last period: 2026-10
* VALID_FROM runs from 2026-01-23T18:39:29Z to 2026-11-06T10:00:00Z
* Delete rows: 0, of which carry a value: 0
* Rows holding a value that was later replaced: 0
* Series and period pairs with two or more different values: 0
* Series with at least one such period: 0
* Columns: KEY, FREQ, REF_AREA, ADJUSTMENT, LFS_INDICATOR, LFS_BREAKDOWN, AGE_BREAKDOWN, GENDER, TIME_PERIOD, OBS_VALUE, OBS_STATUS, OBS_CONF, OBS_PRE_BREAK, OBS_COM, TIME_FORMAT, COLLECTION, UNIT_INDEX_BASE, COMPILATION, COVERAGE, DECIMALS, SOURCE_AGENCY, SOURCE_PUB, TITLE, TITLE_COMPL, UNIT, UNIT_MULT, ACTION, VALID_FROM, VALID_TO

### Control, euro area, BSI

Flow `BSI`, key `M.U2.Y.V.M30.X.1.U2.2300.Z01.E`

* Rows: 562, series: 1, distinct periods: 562
* Last period: 2026-10
* VALID_FROM runs from 2018-11-28T09:00:00Z to 2026-11-26T09:00:00Z
* Delete rows: 0, of which carry a value: 0
* Rows holding a value that was later replaced: 0
* Series and period pairs with two or more different values: 0
* Series with at least one such period: 0
* Columns: KEY, FREQ, REF_AREA, ADJUSTMENT, BS_REP_SECTOR, BS_ITEM, MATURITY_ORIG, DATA_TYPE, COUNT_AREA, BS_COUNT_SECTOR, CURRENCY_TRANS, BS_SUFFIX, TIME_PERIOD, OBS_VALUE, OBS_STATUS, OBS_CONF, OBS_PRE_BREAK, OBS_COM, TIME_FORMAT, BREAKS, COLLECTION, COMPILING_ORG, DISS_ORG, DOM_SER_IDS, PUBL_ECB, PUBL_MU, PUBL_PUBLIC, UNIT_INDEX_BASE, COMPILATION, DECIMALS, NAT_TITLE, SOURCE_AGENCY, TITLE, TITLE_COMPL, UNIT, UNIT_MULT, ACTION, VALID_FROM, VALID_TO

### Control, euro area, ICP

Flow `ICP`, key `M.U2.N.000000.4.ANR`

* Rows: 568, series: 1, distinct periods: 420
* Last period: 2025-12
* VALID_FROM runs from 2015-11-04T17:21:26Z to 2026-01-19T10:05:23Z
* Delete rows: 220, of which carry a value: 0
* Rows holding a value that was later replaced: 0
* Series and period pairs with two or more different values: 0
* Series with at least one such period: 0
* Columns: KEY, FREQ, REF_AREA, ADJUSTMENT, ICP_ITEM, STS_INSTITUTION, ICP_SUFFIX, TIME_PERIOD, OBS_VALUE, OBS_STATUS, OBS_CONF, OBS_PRE_BREAK, OBS_COM, TIME_FORMAT, BREAKS, COLLECTION, COMPILING_ORG, DATA_COMP, DISS_ORG, DOM_SER_IDS, PUBL_ECB, PUBL_MU, PUBL_PUBLIC, UNIT_INDEX_BASE, COMPILATION, COVERAGE, DECIMALS, SOURCE_AGENCY, TITLE, TITLE_COMPL, UNIT, UNIT_MULT, ACTION, VALID_FROM, VALID_TO

### updatedAfter

* Series: `HICP/M.IE.N.000000.4D0.ANR`, updatedAfter=2026-10-15T00:00:00+00:00
* Rows without the parameter: 453
* Rows with it: 2
* Periods returned with it: 2026-09, 2026-10
* Whether deleted observations are returned: unverified

## Verdict

An Irish ECB series with two different published values for one period was **not found**.

Irish requests answered: 4, series in them: 54, replaced values held: 0.

Euro area controls answered: 2, with two or more values for a period: 0.

No request to `includeHistory=true` returned an older value, Irish or not. The reason is **unverified**. Do not plan on the ECB supplying past values.

## Request log

| Status | Bytes | Seconds | URL |
|---|---|---|---|
| 200 | 6759711 | 0.75 | https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadCollection/2026-11-15 |
| 200 | 111035 | 0.09 | https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/HPM06/JSON-stat/2.0/en |
| 200 | 147432 | 0.72 | https://data-api.ecb.europa.eu/service/dataflow |
| 200 | 152372 | 0.22 | https://data-api.ecb.europa.eu/service/data/HICP/M.IE.N.000000.4D0.ANR?includeHistory=true&format=csvdata |
| 200 | 120249 | 0.48 | https://data-api.ecb.europa.eu/service/data/ICP/M.IE.N.000000.4.ANR?includeHistory=true&format=csvdata |
| 200 | 37645 | 0.27 | https://data-api.ecb.europa.eu/service/dataflow/ESTAT/MNA?references=datastructure |
| 200 | 1219564 | 0.86 | https://data-api.ecb.europa.eu/service/data/MNA/Q..IE.....B1GQ......?includeHistory=true&format=csvdata |
| 200 | 21704 | 0.25 | https://data-api.ecb.europa.eu/service/dataflow/EUROSTAT/LFSI?references=datastructure |
| 200 | 5675555 | 2.64 | https://data-api.ecb.europa.eu/service/data/LFSI/M.IE.....?includeHistory=true&format=csvdata |
| 200 | 308531 | 1.73 | https://data-api.ecb.europa.eu/service/data/BSI/M.U2.Y.V.M30.X.1.U2.2300.Z01.E?includeHistory=true&format=csvdata |
| 200 | 132626 | 1.62 | https://data-api.ecb.europa.eu/service/data/ICP/M.U2.N.000000.4.ANR?includeHistory=true&format=csvdata |
| 200 | 138642 | 1.05 | https://data-api.ecb.europa.eu/service/data/HICP/M.IE.N.000000.4D0.ANR?format=csvdata |
| 200 | 1006 | 1.11 | https://data-api.ecb.europa.eu/service/data/HICP/M.IE.N.000000.4D0.ANR?format=csvdata&updatedAfter=2026-10-15T00%3A00%3A00%2B00%3A00 |

Requests: 13. Bytes: 14826072.
