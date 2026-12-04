"""Cross-block contract checks against the LIVE services (no imports from block code).

Run with the RAG venv (jsonschema, requests):
    strawberry-rag/.venv/bin/python integration/check_contracts.py [--out integration/reports/contracts_<ts>.md]
        [--wx-pace 2.0] [--api-pace 7.0] [--skip-risk] [--skip-analyze]

1. Weather: GET :8050/risk for every pest_group of the 21 UC IPM pests (GET /pests; 20 distinct groups, because
   Hoplia beetle and weevils share root_weevils_and_beetles; those two are also asked by `pest=`) x the 8 strawberry
   counties (GET /counties, strawberry_area), validated against strawberry-rag/contracts/risk_response.schema.json;
   the risk_status / level distribution is reported.
2. App: every sample photo in the app site's /demo/demo.json → POST :8040/app-api/analyze (the grower app's path:
   site → RAG API → vision → advice → weather), validated against contracts/analyze_response.schema.json; its `risk`
   part is compared with a direct weather call for the same county / pest_group / date.
Paced for the rate limits (weather 60/min, RAG API 10/min per client; the other services share 127.0.0.1) and
retries HTTP 429. Writes a Markdown report and exits 1 if any check fails.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import sys
import time
from pathlib import Path

import jsonschema
import requests

PROJECT = Path(__file__).resolve().parent.parent
CONTRACTS = PROJECT / "strawberry-rag" / "contracts"
WX = "http://127.0.0.1:8050"
SITE = "http://127.0.0.1:8040"
COMPARED = ("level", "risk_status", "reason", "rule_source", "pest_group", "date")


def schema(name: str) -> jsonschema.protocols.Validator:
    s = json.loads((CONTRACTS / name).read_text())
    cls = jsonschema.validators.validator_for(s)
    return cls(s)


class Paced:
    """GET/POST with a minimum interval between calls and patient retries on HTTP 429."""

    def __init__(self, pace: float):
        self.pace, self.last, self.retries_429 = pace, 0.0, 0

    def __call__(self, method: str, url: str, **kw) -> requests.Response:
        for attempt in range(6):
            wait = self.last + self.pace - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self.last = time.monotonic()
            r = requests.request(method, url, timeout=kw.pop("timeout", 180), **kw)
            if r.status_code != 429:
                return r
            self.retries_429 += 1
            try:
                delay = float(r.headers.get("Retry-After", ""))
            except ValueError:
                delay = 20.0 * (attempt + 1)
            time.sleep(min(max(delay, 5.0), 90.0))
        return r


def errors_of(validator, doc) -> list[str]:
    return [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message[:160]}"
            for e in validator.iter_errors(doc)]


def check_risk(wx: Paced, day: str) -> dict:
    v = schema("risk_response.schema.json")
    pests = requests.get(f"{WX}/pests", timeout=30).json()
    counties = [c["name"] for c in requests.get(f"{WX}/counties", timeout=30).json() if c.get("strawberry_area")]
    groups = sorted({p["pest_group"] for p in pests})
    shared = collections.Counter(p["pest_group"] for p in pests)
    by_pest = [p["pest"] for p in pests if shared[p["pest_group"]] > 1]
    calls = [("pest_group", g) for g in groups] + [("pest", p) for p in by_pest]
    out = {"pests": len(pests), "pest_groups": len(groups), "counties": counties, "date": day,
           "calls": 0, "http_errors": [], "schema_errors": [], "dist": collections.Counter(),
           "dist_by_group": collections.defaultdict(collections.Counter)}
    for county in counties:
        for param, value in calls:
            r = wx("GET", f"{WX}/risk", params={"county": county, param: value, "date": day})
            out["calls"] += 1
            if r.status_code != 200:
                out["http_errors"].append(f"{county} {param}={value}: HTTP {r.status_code} {r.text[:120]}")
                continue
            doc = r.json()
            errs = errors_of(v, doc)
            if errs:
                out["schema_errors"].append(f"{county} {param}={value}: {'; '.join(errs)}")
            key = doc.get("level") or doc.get("risk_status") or "?"
            status = doc.get("risk_status", "rated" if doc.get("level") else "?")
            if param == "pest_group":
                out["dist"][f"{status}:{key}" if status == "rated" else status] += 1
            out["dist_by_group"][f"{param}={value}"][key] += 1
    out["ok"] = not out["http_errors"] and not out["schema_errors"] and out["calls"] > 0
    return out


def check_analyze(api: Paced, wx: Paced, counties: list[str]) -> dict:
    v = schema("analyze_response.schema.json")
    demo = requests.get(f"{SITE}/demo/demo.json", timeout=30).json()
    photos = demo.get("photos", [])
    rows, ok = [], bool(photos)
    for i, p in enumerate(photos):
        county = counties[i % len(counties)] if counties else "Ventura"
        row = {"slug": p.get("slug"), "expect": p.get("expect"), "county": county}
        img = requests.get(f"{SITE}/{p['file'].lstrip('/')}", timeout=30)
        if img.status_code != 200:
            row.update(result="FAIL", note=f"photo HTTP {img.status_code}")
            rows.append(row); ok = False
            continue
        t = time.monotonic()
        r = api("POST", f"{SITE}/app-api/analyze", files={"photo": (Path(p["file"]).name, img.content, "image/jpeg")},
                data={"county": county})
        row["seconds"] = round(time.monotonic() - t, 1)
        if r.status_code != 200:
            row.update(result="FAIL", note=f"HTTP {r.status_code} {r.text[:120]}")
            rows.append(row); ok = False
            continue
        doc = r.json()
        errs = errors_of(v, doc)
        diag = doc.get("diagnosis") or {}
        risk = doc.get("risk")
        row.update(status=doc.get("status"), label=diag.get("label"), pest_group=diag.get("pest_group"),
                   risk_status=(risk or {}).get("status"), risk_level=(risk or {}).get("level"),
                   schema="ok" if not errs else "; ".join(errs))
        notes = []
        if errs:
            notes.append("schema")
        if p.get("expect") and doc.get("status") != p["expect"]:
            notes.append(f"status {doc.get('status')} ≠ demo expect {p['expect']} (informational)")
        # Risk comparison: same county / pest_group / date straight from the weather API.
        if risk and risk.get("status") == "ok" and diag.get("pest_group"):
            day = risk.get("date") or dt.date.today().isoformat()
            direct = wx("GET", f"{WX}/risk", params={"county": county, "pest_group": diag["pest_group"], "date": day})
            if direct.status_code != 200:
                notes.append(f"direct weather HTTP {direct.status_code}")
                row["risk_match"] = "n/a"
            else:
                d = direct.json()
                diff = [k for k in COMPARED if risk.get(k) != d.get(k)]
                row["risk_match"] = "yes" if not diff else "NO (" + ", ".join(
                    f"{k}: {risk.get(k)!r} vs {d.get(k)!r}" for k in diff) + ")"
                if diff:
                    notes.append("risk differs from direct weather call")
        elif risk and risk.get("status") != "ok":
            row["risk_match"] = f"risk {risk.get('status')}"
            notes.append(f"risk {risk.get('status')}: {risk.get('message', '')[:80]}")
        else:
            row["risk_match"] = "no risk part (no pest diagnosed)"
        hard = [n for n in notes if "informational" not in n]
        row["result"] = "FAIL" if hard else "pass"
        row["note"] = "; ".join(notes)
        ok = ok and not hard
        rows.append(row)
    return {"ok": ok, "photos": len(photos), "rows": rows}


def report(path: Path, risk: dict | None, ana: dict | None, retries: int, started: str) -> str:
    L = [f"# Contract checks {started}", "",
         "`integration/check_contracts.py` against the live services (weather :8050, app site :8040 → RAG :8010 → "
         "vision :8030). Contracts: `strawberry-rag/contracts/`.", ""]
    if risk:
        L += [f"## Weather GET /risk → risk_response.schema.json: {'PASS' if risk['ok'] else 'FAIL'}", "",
              f"- {risk['pests']} pests = {risk['pest_groups']} distinct pest_groups (+ the shared group's pests asked "
              f"by `pest=`) × {len(risk['counties'])} counties ({', '.join(risk['counties'])}), date {risk['date']}",
              f"- calls {risk['calls']}, HTTP errors {len(risk['http_errors'])}, schema errors "
              f"{len(risk['schema_errors'])}", "", "| risk_status (pest_group calls) | count |", "|---|---|"]
        L += [f"| {k} | {n} |" for k, n in sorted(risk["dist"].items())]
        L += ["", "| query | per-county outcome (8 counties) |", "|---|---|"]
        L += [f"| {g} | {', '.join(f'{k} {n}' for k, n in sorted(c.items()))} |"
              for g, c in sorted(risk["dist_by_group"].items())]
        L += [""] + [f"- HTTP error: {e}" for e in risk["http_errors"][:30]]
        L += [f"- schema error: {e}" for e in risk["schema_errors"][:30]]
        L.append("")
    if ana:
        L += [f"## App POST /app-api/analyze → analyze_response.schema.json: {'PASS' if ana['ok'] else 'FAIL'}", "",
              f"{ana['photos']} demo photos from {SITE}/demo/demo.json. `risk match` compares the analyze `risk` "
              f"({', '.join(COMPARED)}) with a direct weather call.", "",
              "| photo | county | expect | status | label | schema | risk | risk match | s | result | note |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in ana["rows"]:
            L.append("| " + " | ".join(str(r.get(k, "")) for k in (
                "slug", "county", "expect", "status", "label", "schema", "risk_level", "risk_match", "seconds",
                "result", "note")) + " |")
        L.append("")
    L.append(f"HTTP 429 retries: {retries}")
    text = "\n".join(L) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return text


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--wx-pace", type=float, default=2.0, help="seconds between weather calls (limit 60/min)")
    ap.add_argument("--api-pace", type=float, default=7.0, help="seconds between analyze calls (limit 10/min)")
    ap.add_argument("--skip-risk", action="store_true")
    ap.add_argument("--skip-analyze", action="store_true")
    a = ap.parse_args()
    started = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
    out = a.out or PROJECT / "integration" / "reports" / f"contracts_{started}.md"
    wx, api = Paced(a.wx_pace), Paced(a.api_pace)
    day = dt.date.today().isoformat()   # the RAG integration sends the server's date.today()
    risk = None if a.skip_risk else check_risk(wx, day)
    counties = (risk or {}).get("counties") or [
        c["name"] for c in requests.get(f"{WX}/counties", timeout=30).json() if c.get("strawberry_area")]
    ana = None if a.skip_analyze else check_analyze(api, wx, counties)
    report(out, risk, ana, wx.retries_429 + api.retries_429, started)
    ok = all(x["ok"] for x in (risk, ana) if x)
    summary = {"ok": ok, "report": str(out.relative_to(PROJECT)) if out.is_relative_to(PROJECT) else str(out)}
    if risk:
        summary["risk"] = {"ok": risk["ok"], "calls": risk["calls"], "dist": dict(risk["dist"])}
    if ana:
        summary["analyze"] = {"ok": ana["ok"], "photos": ana["photos"],
                              "fail": [r["slug"] for r in ana["rows"] if r["result"] != "pass"]}
    print(json.dumps(summary))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
