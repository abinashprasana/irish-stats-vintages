"""Stage 0 gate: check that the CSO and ECB sources behave as the brief expects.

Writes docs/GATE_RESULTS.md. Responses are saved under data/gate/ so each claim in
the report can be checked against what the server sent. At most one request per
second, never in parallel.
"""

import csv
import io
import json
import os
import sys
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "gate"
REPORT = ROOT / "docs" / "GATE_RESULTS.md"

CSO = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API"
ECB = "https://data-api.ecb.europa.eu/service"
# ElementTree does not fetch external entities, so the ECB XML needs no extra parser.
NS = {"s": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure"}

# Seen on the ECB Data Portal pages. This script is what confirms them.
HICP_KEY = ("HICP", "M.IE.N.000000.4D0.ANR")
OLD_ICP_KEY = ("ICP", "M.IE.N.000000.4.ANR")
# Euro area series, only to tell "Irish data was not revised" apart from "no old values returned".
CONTROLS = {
    "BSI": "M.U2.Y.V.M30.X.1.U2.2300.Z01.E",
    "ICP": "M.U2.N.000000.4.ANR",
}
# Flows to search for revisions, with the dimensions to fix. Everything else is a wildcard,
# so no series key is guessed. The flow ids are checked against the ECB dataflow list.
WIDE_FLOWS = {
    "MNA": {"FREQ": "Q", "REF_AREA": "IE", "STO": "B1GQ"},
    "LFSI": {"FREQ": "M", "REF_AREA": "IE"},
}


class Client:
    """Sequential GET with pacing, a small retry and a log of every request."""

    def __init__(self, min_gap: float = 1.0, **kwargs):
        contact = os.environ.get("CONTACT")
        agent = "vintage-archive/0.1" + (f" (+{contact})" if contact else "")
        self.http = httpx.Client(
            headers={"User-Agent": agent}, timeout=180, follow_redirects=True, **kwargs
        )
        self.min_gap = min_gap
        self.last = float("-inf")
        self.log: list[dict] = []
        self.failed = False

    def get(self, url: str, name: str, params: dict | None = None) -> bytes | None:
        """Return the body of a 200 response, saved to data/gate/{name}. Otherwise None."""
        for attempt in range(3):
            time.sleep(max(0.0, self.last + self.min_gap * (1 + 4 * attempt) - time.monotonic()))
            self.last = time.monotonic()
            try:
                response = self.http.get(url, params=params)
                status, body = response.status_code, response.content
                shown = str(response.request.url)
            except httpx.HTTPError as error:
                status, body, shown = type(error).__name__, b"", url
            self.log.append(
                {
                    "url": shown,
                    "status": status,
                    "bytes": len(body),
                    "seconds": round(time.monotonic() - self.last, 2),
                }
            )
            print(status, len(body), shown, flush=True)
            if status == 200:
                OUT.mkdir(parents=True, exist_ok=True)
                (OUT / name).write_bytes(body)
                return body
            if not (isinstance(status, str) or status == 429 or status >= 500):
                break
        # 404 is how SDMX says "no data", which is an answer and not a block.
        self.failed |= status != 404
        return None


def version_summary(text: str) -> dict:
    """Count periods that carry two or more different values across ECB versions."""
    rows = list(csv.DictReader(io.StringIO(text)))
    values: dict[tuple, dict[Decimal, str]] = defaultdict(dict)
    for row in rows:
        try:
            value = Decimal(row.get("OBS_VALUE") or "")
        except InvalidOperation:
            continue
        if value.is_finite():
            values[row["KEY"], row["TIME_PERIOD"]].setdefault(value, row.get("VALID_FROM", ""))
    revised = {k: v for k, v in values.items() if len(v) > 1}
    stamps = sorted(r["VALID_FROM"] for r in rows if r.get("VALID_FROM"))
    return {
        "rows": len(rows),
        "columns": list(rows[0]) if rows else [],
        "series": len({r["KEY"] for r in rows}),
        "periods": len({r["TIME_PERIOD"] for r in rows}),
        "last_period": max((r["TIME_PERIOD"] for r in rows), default=None),
        "delete_rows": sum(r.get("ACTION") == "Delete" for r in rows),
        "deletes_with_value": sum(
            r.get("ACTION") == "Delete" and bool(r.get("OBS_VALUE")) for r in rows
        ),
        "superseded_values": sum(bool(r.get("VALID_TO") and r.get("OBS_VALUE")) for r in rows),
        "earliest_valid_from": stamps[0] if stamps else None,
        "latest_valid_from": stamps[-1] if stamps else None,
        "revised_periods": len(revised),
        "revised_series": sorted({key for key, _ in revised}),
        "example": max(revised.items(), key=lambda item: item[0][1], default=None),
    }


def time_dimension(item: dict) -> str | None:
    """Return the id of the time dimension of a JSON-stat object, if it says which it is."""
    declared = (item.get("role") or {}).get("time")
    if declared:
        return declared[0]
    return next((d for d in item.get("id", []) if d.startswith("TLIST")), None)


def codes(dataset: dict, dimension: str) -> list[str]:
    index = dataset["dimension"][dimension]["category"]["index"]
    return index if isinstance(index, list) else sorted(index, key=index.get)


def check_cso(client: Client, out: list[str]) -> None:
    since = (datetime.now(UTC) - timedelta(days=14)).date().isoformat()
    out += ["## CSO PxStat", ""]
    body = client.get(f"{CSO}.ReadCollection/{since}", "cso_collection.json")
    if body is None:
        out += [
            "**Blocked or failed.** See the request log. Everything about CSO is unverified.",
            "",
        ]
        return
    items = json.loads(body)["link"]["item"]
    updated = [i["updated"] for i in items if i.get("updated")]
    out += [
        f"* Filter date used: {since}",
        f"* Tables updated since then: {len(items)}",
        f"* Largest `updated` value: {max(updated, default='unverified')}",
        f"* Fields on a collection item: {', '.join(sorted(items[0])) if items else 'none'}",
    ]

    monthly = [i for i in items if (time_dimension(i) or "").endswith(("(M1)", "(Q1)"))]
    words = ("consumer price", "unemployment", "retail sales", "price index")
    ranked = sorted(
        monthly,
        key=lambda i: (
            not any(w in i.get("label", "").lower() for w in words),
            i["extension"]["matrix"],
        ),
    )
    out.append(f"* Monthly or quarterly tables in the list: {len(monthly)}")
    if not ranked:
        out += ["* No table could be picked automatically. Dataset check unverified.", ""]
        return
    matrix = ranked[0]["extension"]["matrix"]
    body = client.get(f"{CSO}.ReadDataset/{matrix}/JSON-stat/2.0/en", f"cso_{matrix}.json")
    if body is None:
        out += [f"* Dataset `{matrix}` failed. Unverified.", ""]
        return
    data = json.loads(body)
    dim = time_dimension(data)
    periods = codes(data, dim)
    out += [
        "",
        f"Table fetched: `{matrix}`, {data.get('label', 'no label')}",
        "",
        f"* Time dimension: `{dim}` with {len(periods)} periods",
        f"* First period: `{periods[0]}`. Last period: `{periods[-1]}`",
        f"* `updated` in the dataset: {data.get('updated', 'not present')}",
        f"* `updated` for this table in the collection: {ranked[0].get('updated')}",
        f"* `extension.reasons`: {json.dumps(data.get('extension', {}).get('reasons'))}",
        f"* `extension.copyright`: {json.dumps(data.get('extension', {}).get('copyright'))}",
        f"* Top level keys: {', '.join(sorted(data))}",
        f"* `version` field: {data.get('version', 'not present')} (the format, not a vintage)",
        f"* `extension` keys: {', '.join(sorted(data.get('extension', {})))}",
        "* Dimensions: "
        + ", ".join(f"`{d}` ({n})" for d, n in zip(data["id"], data["size"], strict=True)),
        "* Rate limits: unverified. Licence of this table: unverified beyond the field above",
        "",
    ]


def dataflows(client: Client) -> dict[str, tuple[str, str]]:
    """Map each dataflow id to its agency and name, across all agencies."""
    body = client.get(f"{ECB}/dataflow", "ecb_dataflows.xml")
    if body is None:
        return {}
    return {
        flow.get("id"): (
            flow.get("agencyID"),
            " ".join(t.text or "" for t in flow if t.tag.endswith("}Name")),
        )
        for flow in ET.fromstring(body).iterfind(".//s:Dataflow", NS)
    }


def wide_key(client: Client, agency: str, flow: str, fixed: dict[str, str]) -> str | None:
    """Build a series key from the flow's own structure, wildcarding unfixed dimensions."""
    body = client.get(
        f"{ECB}/dataflow/{agency}/{flow}", f"ecb_dsd_{flow}.xml", {"references": "datastructure"}
    )
    if body is None:
        return None
    found = ET.fromstring(body).findall(".//s:DimensionList/s:Dimension", NS)
    ids = [d.get("id") for d in sorted(found, key=lambda d: int(d.get("position")))]
    if not set(fixed) <= set(ids):
        return None
    return ".".join(fixed.get(i, "") for i in ids)


def history(
    client: Client, flow: str, key: str, title: str, out: list[str], name: str = ""
) -> dict | None:
    body = client.get(
        f"{ECB}/data/{flow}/{key}",
        name or f"ecb_{flow}_history.csv",
        {"includeHistory": "true", "format": "csvdata"},
    )
    out += [f"### {title}", "", f"Flow `{flow}`, key `{key}`", ""]
    if body is None:
        out += ["* Request failed. Unverified.", ""]
        return None
    s = version_summary(body.decode("utf-8-sig"))
    out += [
        f"* Rows: {s['rows']}, series: {s['series']}, distinct periods: {s['periods']}",
        f"* Last period: {s['last_period']}",
        f"* VALID_FROM runs from {s['earliest_valid_from']} to {s['latest_valid_from']}",
        f"* Delete rows: {s['delete_rows']}, of which carry a value: {s['deletes_with_value']}",
        f"* Rows holding a value that was later replaced: {s['superseded_values']}",
        f"* Series and period pairs with two or more different values: {s['revised_periods']}",
        f"* Series with at least one such period: {len(s['revised_series'])}",
    ]
    out += [f"    * `{k}`" for k in s["revised_series"][:10]]
    if s["example"]:
        (series, period), values = s["example"]
        shown = ", ".join(f"{v} (valid from {when})" for v, when in values.items())
        out.append(f"* Example: `{series}`, period {period}: {shown}")
    out += [f"* Columns: {', '.join(s['columns'])}", ""]
    return s


def row_count(body: bytes) -> int:
    return len(list(csv.DictReader(io.StringIO(body.decode("utf-8-sig")))))


def periods_in(body: bytes) -> str:
    rows = csv.DictReader(io.StringIO(body.decode("utf-8-sig")))
    return ", ".join(sorted(r["TIME_PERIOD"] for r in rows)[:12])


def check_updated_after(client: Client, flow: str, key: str, out: list[str]) -> None:
    url = f"{ECB}/data/{flow}/{key}"
    since = (datetime.now(UTC) - timedelta(days=45)).strftime("%Y-%m-%dT00:00:00+00:00")
    full = client.get(url, "ecb_full.csv", {"format": "csvdata"})
    part = client.get(url, "ecb_updated_after.csv", {"format": "csvdata", "updatedAfter": since})
    status = client.log[-1]["status"]
    out += [
        "### updatedAfter",
        "",
        f"* Series: `{flow}/{key}`, updatedAfter={since}",
        f"* Rows without the parameter: {row_count(full) if full is not None else 'unverified'}",
        f"* Rows with it: {row_count(part) if part is not None else f'none, status {status}'}",
        f"* Periods returned with it: {periods_in(part) if part is not None else 'none'}",
        "* Whether deleted observations are returned: unverified",
        "",
    ]


def check_ecb(client: Client, out: list[str]) -> None:
    out += ["## ECB Data Portal", ""]
    flows = dataflows(client)
    for flow in ["HICP", "ICP", *WIDE_FLOWS]:
        agency, name = flows.get(flow, ("", "not found in the list, unverified"))
        out.append(f"* Dataflow `{flow}` {agency}: {name}")
    out.append("")

    results = [
        history(client, *HICP_KEY, "Irish headline HICP, new flow", out),
        history(client, *OLD_ICP_KEY, "Irish headline HICP, old flow (control)", out),
    ]
    for flow, fixed in WIDE_FLOWS.items():
        key = wide_key(client, flows[flow][0], flow, fixed) if flow in flows else None
        if key is None:
            out += [
                f"### {flow}",
                "",
                "* Could not build a key from the structure. Unverified.",
                "",
            ]
            continue
        results.append(history(client, flow, key, f"Irish series in {flow}", out))
    controls = [
        history(client, flow, key, f"Control, euro area, {flow}", out, f"ecb_control_{flow}.csv")
        for flow, key in CONTROLS.items()
    ]
    check_updated_after(client, *HICP_KEY, out)

    multi = [r for r in results if r and r["revised_periods"]]
    out += [
        "## Verdict",
        "",
        "An Irish ECB series with two different published values for one period was "
        + ("**found**." if multi else "**not found**."),
        "",
    ]
    answered = [r for r in results if r]
    out += [
        (
            f"Irish requests answered: {len(answered)}, "
            f"series in them: {sum(r['series'] for r in answered)}, "
            f"replaced values held: {sum(r['superseded_values'] for r in answered)}."
        ),
        "",
    ]
    held = [r for r in controls if r]
    out += [
        (
            f"Euro area controls answered: {len(held)}, with two or more values for a period: "
            f"{sum(bool(r['revised_periods']) for r in held)}."
        ),
        "",
    ]
    if not multi and not any(r["revised_periods"] for r in held):
        out += [
            (
                "No request to `includeHistory=true` returned an older value, Irish or not. "
                "The reason is **unverified**. Do not plan on the ECB supplying past values."
            ),
            "",
        ]


def main() -> int:
    client = Client()
    out: list[str] = []
    check_cso(client, out)
    check_ecb(client, out)

    where = "GitHub Actions" if os.environ.get("GITHUB_ACTIONS") else "a local machine"
    header = [
        "# Gate results",
        "",
        f"Run on {datetime.now(UTC):%Y-%m-%d %H:%M} UTC from {where} with httpx.",
        "",
    ]
    if where != "GitHub Actions":
        header += ["Access from GitHub Actions is **unverified** until this runs there.", ""]
    log = [
        "## Request log",
        "",
        "| Status | Bytes | Seconds | URL |",
        "|---|---|---|---|",
        *(f"| {r['status']} | {r['bytes']} | {r['seconds']} | {r['url']} |" for r in client.log),
        "",
        f"Requests: {len(client.log)}. Bytes: {sum(r['bytes'] for r in client.log)}.",
        "",
    ]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(header + out + log), encoding="utf-8")
    print(f"wrote {REPORT}")
    return int(client.failed)


if __name__ == "__main__":
    sys.exit(main())
