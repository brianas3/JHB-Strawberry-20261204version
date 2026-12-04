"""End-to-end acceptance run (docs/GOALS.md → acceptance scenarios): `python -m kb e2e`.

Calls the *running* API over HTTP (`POST /analyze`, `POST /ask`) with the scenarios in
`eval/e2e_scenarios.yaml`, checks each response, and writes `reports/e2e_<date>.{json,md}`.

* Photos are real test-split images of the vision block, listed by path in the scenario file.
* Scenarios that need a different risk service (unreachable, or the mock) run against a separate API
  instance that this runner starts on its own port and stops afterwards. The public API (:8010) is never
  pointed at `scripts/mock_partners.py`.
* Each result is `pass`, `fail` or `degraded`. Degraded means the checks passed, but the LLM was
  unavailable and the answer fell back to `sources_only`. The LLM provider and model of each answer
  are recorded.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

import requests
import yaml

from .config import Config
from .crawl import now_iso


def _api_key(cfg: Config) -> str:
    """KB_API_KEY from the environment or .env (parsed as KEY=value, never executed)."""
    if os.environ.get("KB_API_KEY"):
        return os.environ["KB_API_KEY"]
    env = cfg.root / ".env"
    for line in env.read_text(encoding="utf-8").splitlines() if env.exists() else []:
        if line.strip().startswith("KB_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    return ""


def _wait(url: str, timeout: float) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            if requests.get(url, timeout=5).ok:
                return True
        except requests.RequestException:
            pass
        time.sleep(2)
    return False


def _port_in_use(port: int) -> bool:
    import socket
    with socket.socket() as sock:
        return sock.connect_ex(("127.0.0.1", port)) == 0


class Instances:
    """Extra API instances (one per risk mode) and the mock partner service, started on demand."""

    def __init__(self, cfg: Config, spec: dict, spec_file: str = ""):
        self.cfg, self.spec, self.spec_file, self.procs, self.urls = cfg, spec, spec_file, [], {}

    def _start(self, args: list[str], env: dict, log_name: str):
        log = open(self.cfg.root / "logs" / log_name, "a")
        self.procs.append(subprocess.Popen(args, cwd=self.cfg.root, env=os.environ | env, stdout=log,
                                           stderr=subprocess.STDOUT))

    def api_for(self, mode: str | None) -> str:
        if not mode:
            return self.spec["api"]
        if mode in self.urls:
            return self.urls[mode]
        inst = self.spec["instances"][mode]
        uvicorn = str(self.cfg.root / ".venv" / "bin" / "uvicorn")
        if inst.get("needs_mock"):
            port = self.spec["mock_port"]
            if not _wait(f"http://127.0.0.1:{port}/docs", 1):
                self._start([uvicorn, "--app-dir", "scripts", "mock_partners:app", "--host", "127.0.0.1",
                             "--port", str(port)], {}, "e2e_mock.log")
                if not _wait(f"http://127.0.0.1:{port}/docs", 60):
                    raise RuntimeError("mock partner service did not start (logs/e2e_mock.log)")
        port = inst["port"]
        if _port_in_use(port):                 # never reuse whatever already listens there (it may be stale)
            raise RuntimeError(f"port {port} is already in use; pick a free port in {self.spec_file}")
        self._start([uvicorn, "kb.api:app", "--host", "127.0.0.1", "--port", str(port)],
                    {"KB_RISK_URL": inst["risk_url"]}, f"e2e_api_{port}.log")
        url = f"http://127.0.0.1:{port}"
        if not _wait(url + "/health", 240):
            raise RuntimeError(f"e2e API instance on :{port} did not start (logs/e2e_api_{port}.log)")
        self.urls[mode] = url
        return url

    def stop(self):
        for p in self.procs:
            p.terminate()
        for p in self.procs:
            try:
                p.wait(timeout=20)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()


def _photo(cfg: Config, sc: dict) -> tuple[str, bytes]:
    if sc.get("photo"):
        path = (cfg.root / sc["photo"]).resolve()
        data = path.read_bytes()
        return path.name, data[: sc["truncate_bytes"]] if sc.get("truncate_bytes") else data
    return sc["file_name"], sc["file_text"].encode()


def _call(cfg: Config, base: str, key: str, sc: dict) -> tuple[int, dict]:
    """One scenario request. The API allows KB_RATE_LIMIT (10) requests per minute per client, so on HTTP 429
    the runner waits a minute and retries (at most 3 times) instead of counting the scenario as failed."""
    headers = {"X-API-Key": key, "X-KB-Via": "eval"} if key else {}  # logged as eval traffic
    for attempt in range(4):
        if sc["call"] == "ask":
            r = requests.post(base + "/ask", json={"question": sc["question"]}, headers=headers, timeout=300)
        else:
            name, data = _photo(cfg, sc)
            r = requests.post(base + "/analyze", data={"county": sc.get("county", "")},
                              files={"photo": (name, data, "image/jpeg")}, headers=headers, timeout=300)
        if r.status_code != 429 or attempt == 3:
            break
        time.sleep(61)
    try:
        body = r.json()
    except ValueError:
        body = {"_raw": r.text[:500]}
    return r.status_code, body


def _advice(body: dict) -> dict:
    return body.get("advice") or (body if "steps" in body or "summary" in body else {})


def check(expect: dict, code: int, body: dict) -> list[str]:
    """Problems found (empty = all checks passed)."""
    problems = []
    adv = _advice(body)
    steps, sources = adv.get("steps") or [], adv.get("sources") or []
    msg = (body.get("message") or adv.get("message") or "").lower()
    allowed_codes = expect.get("http_status", [200])
    if code not in allowed_codes:
        problems.append(f"HTTP {code}, expected {allowed_codes}")
        return problems
    if code != 200:
        return problems
    want = expect.get("status")
    if want and body.get("status") not in ([want] if isinstance(want, str) else want):
        problems.append(f"status {body.get('status')!r}, expected {want!r}")
    if expect.get("message_starts") and not msg.startswith(expect["message_starts"].lower()):
        problems.append(f"message does not start with {expect['message_starts']!r}")
    for text in expect.get("message_contains", []):
        if text.lower() not in msg:
            problems.append(f"message lacks {text!r}")
    if expect.get("steps_cited"):
        ids = {s["id"] for s in sources}
        if not steps:
            problems.append("no advice steps")
        if any(not s.get("citations") or not set(s["citations"]) <= ids for s in steps):
            problems.append("a step has no valid citation")
        if any(urlsplit(s.get("url", "")).netloc != "ipm.ucanr.edu" for s in sources):
            problems.append("a source is not a UC IPM page")
    if expect.get("no_steps") and steps:
        problems.append(f"{len(steps)} advice steps given, expected none")
    if expect.get("expert") and not (body.get("talk_to_expert") or {}).get("recommended"):
        problems.append("talk_to_expert.recommended is not true")
    if "risk_status" in expect:
        status = (body.get("risk") or {}).get("status")
        if status not in expect["risk_status"]:
            problems.append(f"risk status {status!r}, expected one of {expect['risk_status']}")
    for k, v in (expect.get("risk_equals") or {}).items():
        if (body.get("risk") or {}).get(k) != v:
            problems.append(f"risk.{k} = {(body.get('risk') or {}).get(k)!r}, expected {v!r} unchanged")
    if expect.get("products_pending"):
        if adv.get("jh_products"):
            problems.append("JH products shown although the table is empty")
        if "pending jh review" not in (adv.get("jh_products_note") or "").lower():
            problems.append("no 'pending JH review' note")
    if expect.get("cited_pest_group_any"):
        cited = {c for s in steps for c in s.get("citations", [])}
        groups = {s.get("pest_group") for s in sources if s["id"] in cited}
        if not groups & set(expect["cited_pest_group_any"]):
            problems.append(f"cited pest groups {sorted(g for g in groups if g)}, expected any of "
                            f"{expect['cited_pest_group_any']}")
    return problems


def _excerpt(code: int, body: dict) -> dict:
    adv = _advice(body)
    llm = adv.get("llm") or {}
    cited = sorted({s.get("url", "") for s in adv.get("sources") or []
                    if s["id"] in {c for st in adv.get("steps") or [] for c in st.get("citations", [])}})
    return {"http_status": code, "status": body.get("status"), "message": (body.get("message") or "")[:400],
            "summary": (adv.get("summary") or "")[:300],
            "first_steps": [f"[{s['category']}] {s['text'][:160]} {s['citations']}" for s in (adv.get("steps") or [])[:2]],
            "n_steps": len(adv.get("steps") or []), "cited_urls": cited,
            "diagnosis": body.get("diagnosis"), "risk": body.get("risk"),
            "jh_products": adv.get("jh_products"), "jh_products_note": adv.get("jh_products_note"),
            "talk_to_expert": (body.get("talk_to_expert") or {}).get("recommended"),
            "llm_provider": llm.get("provider"), "llm_model": llm.get("model"), "cached": adv.get("cached"),
            "detail": body.get("detail") or body.get("_raw")}


def run_e2e(cfg: Config, scenarios: str = "eval/e2e_scenarios.yaml", only: list[str] | None = None) -> dict:
    spec = yaml.safe_load((cfg.root / scenarios).read_text(encoding="utf-8"))
    key = _api_key(cfg)
    inst = Instances(cfg, spec, scenarios)
    results = []
    try:
        for sc in spec["scenarios"]:
            if only and sc["id"] not in only:
                continue
            row = {"id": sc["id"], "title": sc["title"], "input": {k: sc[k] for k in
                   ("call", "photo", "photo_label", "photo_id", "question", "county", "risk") if k in sc}}
            t0 = time.time()
            try:
                base = inst.api_for(sc.get("risk"))
                code, body = _call(cfg, base, key, sc)
                problems = check(sc["expect"], code, body)
                row |= {"api": base, "seconds": round(time.time() - t0, 1), "problems": problems,
                        "response": _excerpt(code, body)}
                degraded = body.get("status") == "sources_only" or _advice(body).get("status") == "sources_only"
                row["result"] = "fail" if problems else "degraded" if degraded else "pass"
            except Exception as e:                       # a crash of the runner or the API is a finding, not hidden
                row |= {"result": "fail", "problems": [f"{type(e).__name__}: {e}"], "seconds": round(time.time() - t0, 1)}
            results.append(row)
    finally:
        inst.stop()
    summary = {"run_at": now_iso(), "scenario_file": scenarios, "api": spec["api"],
               "counts": {k: sum(r["result"] == k for r in results) for k in ("pass", "degraded", "fail")}}
    out_dir = cfg.path("reports_dir")
    # eval/demo_scenarios.yaml → reports/demo_<date>; the acceptance scenarios keep the e2e_ prefix.
    prefix = Path(scenarios).stem.removesuffix("_scenarios")
    stem = f"{prefix}_{datetime.now():%Y-%m-%d}"
    if (out_dir / f"{stem}.json").exists():                     # never overwrite an earlier report
        stem = f"{prefix}_{datetime.now():%Y-%m-%d_%H%M%S}"
    (out_dir / f"{stem}.json").write_text(json.dumps({"summary": summary, "results": results}, indent=2,
                                                     ensure_ascii=False), encoding="utf-8")
    (out_dir / f"{stem}.md").write_text(_markdown(summary, results), encoding="utf-8")
    return summary | {"report": f"reports/{stem}.md"}


def _markdown(summary: dict, results: list[dict]) -> str:
    c = summary["counts"]
    lines = ["# End-to-end acceptance run", "",
             f"Run {summary['run_at']} against `{summary['api']}` (scenarios `{summary['scenario_file']}`). "
             f"**{c['pass']} pass, {c['degraded']} degraded, {c['fail']} fail.** Degraded = the checks passed "
             "but the LLM was unavailable (sources only).", "",
             "| ID | Scenario | Result | Status | LLM | Seconds |", "|---|---|---|---|---|---|"]
    for r in results:
        resp = r.get("response") or {}
        llm = (f"{resp.get('llm_provider')}/{resp.get('llm_model')}" + (" (cached)" if resp.get("cached") else "")
               if resp.get("llm_provider") else "—")
        lines.append(f"| {r['id']} | {r['title']} | {r['result'].upper()} | {resp.get('status', '—')} | {llm} | "
                     f"{r.get('seconds', '')} |")
    for r in results:
        resp = r.get("response") or {}
        lines += ["", f"## {r['id']} · {r['title']}: {r['result'].upper()}", "",
                  f"Input: `{json.dumps(r['input'], ensure_ascii=False)}`"]
        if r.get("problems"):
            lines += ["", "Problems: " + "; ".join(r["problems"])]
        if resp:
            lines += ["", f"- HTTP {resp['http_status']}, status `{resp['status']}`",
                      f"- message: {resp['message']}" if resp["message"] else "- message: —"]
            if resp.get("diagnosis"):
                lines.append(f"- diagnosis: `{json.dumps(resp['diagnosis'])}`")
            if resp.get("summary"):
                lines.append(f"- summary: {resp['summary']}")
            lines += [f"- step: {s}" for s in resp.get("first_steps") or []]
            if resp.get("n_steps"):
                lines.append(f"- {resp['n_steps']} steps; cited: " + ", ".join(resp["cited_urls"]))
            if resp.get("risk") is not None:
                lines.append(f"- risk: `{json.dumps(resp['risk'])}`")
            if resp.get("jh_products_note") is not None:
                lines.append(f"- JH products: {resp['jh_products']} — {resp['jh_products_note']}")
            lines.append(f"- talk to expert: {resp['talk_to_expert']}")
            if resp.get("detail"):
                lines.append(f"- detail: {resp['detail']}")
    return "\n".join(lines) + "\n"
