"""Answer-layer evaluation (workflow step 2.5) and human review sheets.

    python -m kb eval-answers --providers local-ollama,groq
    python -m kb review-advice --provider groq

eval-answers runs eval/answer_queries.yaml once per provider and measures:
* in-scope questions answered, with a cited source about the expected pest;
* out-of-scope questions correctly declined;
* steps kept vs dropped by the validator, latency.
It writes reports/answer_eval.{json,md} and reports/answer_review.csv. The CSV
has empty "reviewer_*" columns for a person (e.g. a JH mentor) to judge
faithfulness, which no automatic metric can replace.

review-advice generates the diagnosis advice for every label in labels.yaml
(filling the advice cache) and writes reports/advice_review.csv for agronomist
review.

answer-variance summarises repeated runs of the same eval (answers from a 7B
model at temperature 0.1 differ by a few items from run to run).
"""
from __future__ import annotations

import csv
import json
import logging
import statistics
import time
from datetime import datetime
from functools import partial

import yaml

from .advisor import Advisor
from .config import Config
from .crawl import now_iso
from .llm import LLMRouter

RETRYABLE = ("http_429", "http_402", "http_5", "unreachable", "cooling_down")
TOKENS_PER_QUESTION = 2500   # Groq gpt-oss: 1.7–2.6k tokens per question (usage.total_tokens, measured 2026-10-25)
log = logging.getLogger(__name__)


def _router_for(cfg: Config, provider: str) -> LLMRouter:
    """Router with a single provider; "name@model" swaps the model, e.g. "local-ollama@qwen2.5:14b"."""
    r = LLMRouter(cfg, only=[provider])
    if not r.providers:
        raise SystemExit(f"unknown provider {provider.partition('@')[0]!r}")
    return r


def _with_retry(fn, router: LLMRouter, tries: int = 5, wait: float = 30.0) -> dict:
    """Free tiers rate-limit bursts; wait and retry instead of scoring a 429 as a failure.

    Waits at least as long as the provider's cooldown (which honours Retry-After).
    """
    for i in range(tries):
        out = fn()
        attempts = out.get("attempts") or []
        if out.get("status") != "sources_only" or not any(
                str(a.get("result", "")).startswith(RETRYABLE) for a in attempts) or i == tries - 1:
            return out
        cooldown = max((s["cooldown_remaining_s"] for s in router.status()), default=0)
        time.sleep(max(cooldown, wait * (i + 1)))
        router._until.clear()
    return out


def _cited(r: dict) -> list[dict]:
    cited = {c for s in r.get("steps", []) for c in s["citations"]}
    return [s for s in r.get("sources", []) if s["id"] in cited]


def _name(base: str, tag: str) -> str:
    return f"{base}_{tag}" if tag else base


def _token_check(routers: dict[str, LLMRouter], questions: int, force: bool) -> dict:
    """Estimated tokens (questions × TOKENS_PER_QUESTION) per provider model with a ``daily_token_limit``,
    against what the router will still spend today (limit − used in the last 24 h − token_reserve).
    Warns above 80 % of it; refuses (SystemExit) above 100 % unless ``force``."""
    need: dict[str, int] = {}
    budgets: dict[str, dict] = {}
    for router in routers.values():
        b = router.token_budget(router.providers[0])
        if b:  # two providers on the same model share one budget
            need[b["key"]] = need.get(b["key"], 0) + questions * TOKENS_PER_QUESTION
            budgets[b["key"]] = b
    out = {}
    for key, estimate in need.items():
        b = budgets[key]
        remaining = 0 if b["blocked_s"] else max(0, b["limit"] - b["used"] - b["reserve"])
        out[key] = {"estimated_tokens": estimate, "remaining_tokens": remaining, "used_tokens": b["used"],
                    "daily_token_limit": b["limit"]}
        msg = (f"{key}: ~{estimate} tokens needed ({questions} questions × {TOKENS_PER_QUESTION}), {remaining} left "
               f"({b['used']}/{b['limit']} used in the last 24 h, reserve {b['reserve']})")
        if estimate > remaining and not force:
            raise SystemExit(f"token budget too small: {msg}. Run later, with fewer providers, or with --force.")
        if estimate > 0.8 * remaining:
            log.warning("token budget tight: %s", msg)
    return out


def evaluate_answers(cfg: Config, providers: list[str], pace: float = 2.0,
                     queries: str = "eval/answer_queries.yaml", tag: str = "", force: bool = False) -> dict:
    """``tag`` names the reports (e.g. "heldout" → reports/answer_eval_heldout.md).

    Before any call, providers with a ``daily_token_limit`` are checked against today's token
    budget (see ``_token_check``; ``force`` overrides), and their pause between questions is at
    least 60 × TOKENS_PER_QUESTION / ``tokens_per_minute`` (≈19 s for Groq's 8000 TPM)."""
    spec = yaml.safe_load((cfg.root / queries).read_text(encoding="utf-8"))
    routers = {prov: _router_for(cfg, prov) for prov in providers}
    budget = _token_check(routers, sum(len(spec[k]) for k in ("in_scope", "out_of_scope")), force)
    base = Advisor(cfg)
    results, summaries = [], {}
    for prov in providers:
        router = routers[prov]
        tpm = router.providers[0].get("tokens_per_minute")
        prov_pace = max(pace, 60 * TOKENS_PER_QUESTION / tpm) if tpm else pace
        adv = Advisor(cfg, router=router, embedder=base.embedder)
        adv.via = "eval"
        rows = []
        for kind in ("in_scope", "out_of_scope"):
            for item in spec[kind]:
                t0 = time.monotonic()
                r = _with_retry(partial(adv.ask, item["q"]), router)
                elapsed = round(time.monotonic() - t0, 1)
                cited = _cited(r)
                exp_p, exp_c = item.get("expect_pest_groups"), item.get("expect_category")
                row = {
                    "provider": prov, "kind": kind, "question": item["q"], "status": r["status"],
                    "expected_status": "answered" if kind == "in_scope" else "not_found",
                    "pest_ok": bool(exp_p) and any(s.get("pest_group") in exp_p for s in cited),
                    "category_ok": (exp_c in {s["category"] for s in r.get("steps", [])}
                                    | {s["category"] for s in cited}) if exp_c else None,
                    "steps_kept": len(r.get("steps", [])),
                    "steps_dropped": sum("step" in i for i in (r.get("validation") or {}).get("issues", [])),
                    "latency_s": (r.get("llm") or {}).get("latency_s"), "wall_s": elapsed,
                    "summary": r.get("summary") or r.get("message"),
                    "steps": r.get("steps", []), "cited": cited, "llm": r.get("llm"),
                    "attempts": r.get("attempts"),
                }
                row["correct_status"] = row["status"] == row["expected_status"]
                rows.append(row)
                time.sleep(prov_pace)
        results += rows
        summaries[prov] = _summary(rows, router.providers[0]["model"])

    out_dir = cfg.path("reports_dir")
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {"evaluated_at": now_iso(), "query_file": queries, "summary": summaries, "results": results}
    (out_dir / f"{_name('answer_eval', tag)}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False),
                                                               encoding="utf-8")
    (out_dir / f"{_name('answer_eval', tag)}.md").write_text(_markdown(report), encoding="utf-8")
    _review_csv(out_dir / f"{_name('answer_review', tag)}.csv", results)
    out = {"evaluated_at": report["evaluated_at"], "summary": summaries}
    if budget:
        out["token_budget_at_start"] = budget
    return out


def _summary(rows: list[dict], model: str) -> dict:
    ins = [r for r in rows if r["kind"] == "in_scope"]
    outs = [r for r in rows if r["kind"] == "out_of_scope"]
    answered = [r for r in ins if r["status"] == "answered"]
    cat_rows = [r for r in answered if r["category_ok"] is not None]
    lat = [r["latency_s"] for r in rows if r["latency_s"] is not None]
    kept = sum(r["steps_kept"] for r in answered)
    dropped = sum(r["steps_dropped"] for r in answered)
    return {
        "model": model,
        "in_scope_answered": f"{len(answered)}/{len(ins)}",
        "in_scope_right_pest_cited": f"{sum(r['pest_ok'] for r in answered)}/{len(ins)}",
        "in_scope_expected_category": f"{sum(bool(r['category_ok']) for r in cat_rows)}/{len(cat_rows)}",
        "out_of_scope_declined": f"{sum(r['status'] == 'not_found' for r in outs)}/{len(outs)}",
        "llm_unavailable": sum(r["status"] == "sources_only" for r in rows),
        "steps_kept": kept, "steps_dropped_by_validator": dropped,
        "drop_rate": round(dropped / (kept + dropped), 3) if kept + dropped else None,
        "latency_median_s": round(statistics.median(lat), 1) if lat else None,
        "latency_max_s": max(lat) if lat else None,
    }


def _markdown(report: dict) -> str:
    provs = list(report["summary"])
    keys = list(next(iter(report["summary"].values())))
    lines = ["# Answer-layer evaluation", "", f"Run {report['evaluated_at']} on `{report['query_file']}`.", "",
             "| metric | " + " | ".join(provs) + " |", "|---|" + "---|" * len(provs)]
    for k in keys:
        lines.append(f"| {k} | " + " | ".join(str(report["summary"][p][k]) for p in provs) + " |")
    lines += ["", "## Wrong or failed items", ""]
    for r in report["results"]:
        problems = []
        if not r["correct_status"]:
            problems.append(f"status {r['status']} (expected {r['expected_status']})")
        if r["kind"] == "in_scope" and r["status"] == "answered" and not r["pest_ok"]:
            problems.append("no cited source about the expected pest")
        if r["category_ok"] is False:
            problems.append("expected category missing")
        if problems:
            lines.append(f"- **{r['provider']}** — {r['question']}: {'; '.join(problems)}")
    return "\n".join(lines) + "\n"


def _review_csv(path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["provider", "question", "status", "summary", "steps (category: text [citations])",
                    "cited sources", "reviewer_faithful (Y/N)", "reviewer_useful (1-5)", "reviewer_notes"])
        for r in rows:
            w.writerow([r["provider"], r["question"], r["status"], r["summary"],
                        "\n".join(f"{s['category']}: {s['text']} {s['citations']}" for s in r["steps"]),
                        "\n".join(f"{s['id']} {s['url']} — {s['section']}" for s in r["cited"]), "", "", ""])


def review_advice(cfg: Config, provider: str | None = None, refresh: bool = False, pace: float = 0.0,
                  judge: str | None = None) -> dict:
    """Generate advice for every label (fills the cache) and export it for human review."""
    router = _router_for(cfg, provider) if provider else LLMRouter(cfg)
    adv = Advisor(cfg, router=router, judge_router=_router_for(cfg, judge) if judge else None)
    adv.via = "eval"
    rows, counts = [], {}
    for label, entry in adv.labels.items():
        if entry.get("healthy"):
            continue
        r = _with_retry(partial(adv.advise, label, 1.0, use_cache=not refresh), router)
        counts[r["status"]] = counts.get(r["status"], 0) + 1
        if not r.get("cached"):
            time.sleep(pace)  # stay under free-tier tokens-per-minute limits
        rows.append([label, entry.get("pest_group"), r["status"], (r.get("llm") or {}).get("model", ""),
                     r.get("summary") or r.get("message"),
                     "\n".join(f"{s['category']}: {s['text']} {s['citations']}" for s in r.get("steps", [])),
                     r.get("confirm_in_field", ""),
                     "\n".join(f"{s['id']} {s['url']} — {s['section']}" for s in r.get("sources", [])),
                     "", "", ""])
    # advice_review.csv is the latest sheet; a dated copy keeps earlier ones (reviewers may have filled them in).
    out = cfg.path("reports_dir")
    path, dated = out / "advice_review.csv", out / f"advice_review_{datetime.now():%Y-%m-%d_%H%M}.csv"
    for p in (path, dated):
        with open(p, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["label", "pest_group", "status", "model", "summary", "steps", "confirm_in_field", "sources",
                        "reviewer_approved (Y/N)", "reviewer_name", "reviewer_notes"])
            w.writerows(rows)
    return {"labels": len(rows), "statuses": counts, "review_sheet": str(path), "dated_copy": str(dated)}


def judge_answers(cfg: Config, judge: str, tag: str = "") -> dict:
    """Run the claim checker over every answered item in reports/answer_eval.json and report
    the share of supported / partial / unsupported steps per provider. The judge is an LLM
    too (and may favour its own family), so treat this as a screening metric, not ground truth."""
    report_path = cfg.path("reports_dir") / f"{_name('answer_eval', tag)}.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    text_by_key = _section_texts(cfg)
    adv = Advisor(cfg, router=_router_for(cfg, judge), judge_router=_router_for(cfg, judge))
    adv.via = "eval"
    per: dict[str, dict] = {}
    for row in report["results"]:
        if row["status"] != "answered" or not row["steps"]:
            continue
        sources = _row_sources(row, text_by_key)
        answer = {"summary": "", "confirm_in_field": "", "steps": row["steps"]}
        judged, info = adv._judge(answer, sources)
        row["claims"] = info
        # Per-step verdicts with the judge's reason, so "partial" steps can be analysed later.
        row["judged_steps"] = [{k: st.get(k) for k in ("category", "text", "citations", "support", "support_note")
                                if st.get(k) is not None} for st in judged.get("steps", [])]
        stats = per.setdefault(row["provider"], {"answers": 0, "supported": 0, "partial": 0,
                                                 "unsupported": 0, "unverified": 0})
        stats["answers"] += 1
        for k, n in (info.get("verdicts") or {"unverified": len(row["steps"])}).items():
            stats[k if k in stats else "unverified"] += n
    for stats in per.values():
        total = stats["supported"] + stats["partial"] + stats["unsupported"]
        stats["supported_rate"] = round(stats["supported"] / total, 3) if total else None
        stats["unsupported_rate"] = round(stats["unsupported"] / total, 3) if total else None
    report["claims_judge"] = {"judge": judge, "judged_at": now_iso(), "per_provider": per}
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    md = cfg.path("reports_dir") / f"{_name('answer_eval', tag)}.md"
    lines = ["", f"## Claim check (judge: `{judge}`, {report['claims_judge']['judged_at']})", "",
             "| provider | answers | steps supported | partial | unsupported | supported rate |", "|---|---|---|---|---|---|"]
    for prov, st in per.items():
        lines.append(f"| {prov} | {st['answers']} | {st['supported']} | {st['partial']} | {st['unsupported']} | "
                     f"{st['supported_rate']} |")
    lines.append("")
    lines.append("Partial steps (what the judge says the source does not cover):")
    for row in report["results"]:
        for st in row.get("judged_steps") or []:
            if st.get("support") == "partial":
                lines.append(f"- **{row['question'][:70]}** — {st['text'][:160]} _(judge: {st.get('support_note', '')})_")
    lines.append("")
    lines.append("Unsupported steps:")
    for row in report["results"]:
        for d in (row.get("claims") or {}).get("dropped", []):
            lines.append(f"- **{row['provider']}** — {d['text']} _(judge: {d['reason']})_")
    md.write_text(md.read_text(encoding="utf-8") + "\n".join(lines) + "\n", encoding="utf-8")
    return report["claims_judge"]


def _section_texts(cfg: Config) -> dict:
    """(url, section) → chunk bodies: the full cited text the judge (and the repair pass) sees."""
    from .chunk import load_chunks

    text_by_key: dict = {}
    for c in load_chunks(cfg):
        m = c["metadata"]
        text_by_key.setdefault((m["source_url"], m["section_path"]), []).append(c["body"])
    return text_by_key


def _row_sources(row: dict, text_by_key: dict) -> list[dict]:
    return [{"id": s["id"], "text": "\n\n".join(text_by_key.get((s["url"], s["section"]), []))} for s in row["cited"]]


def repair_answers(cfg: Config, base_tag: str, tag: str, mode: str,
                   writer: str = "local-ollama@qwen2.5:7b") -> dict:
    """PLAN #9 experiment (options a/b): one repair pass (``Advisor.repair_steps``, mode rewrite|selfcheck) over a
    judged answer-eval report, written as a new report ``answer_eval_<tag>`` to be judged again with judge-answers.
    Rows whose claim check did not run are copied unchanged; a row left without steps becomes sources_only."""
    reports = cfg.path("reports_dir")
    base = json.loads((reports / f"{_name('answer_eval', base_tag)}.json").read_text(encoding="utf-8"))
    if "claims_judge" not in base:
        raise SystemExit(f"answer_eval_{base_tag} has not been judged: run judge-answers --tag {base_tag} first")
    out_path = reports / f"{_name('answer_eval', tag)}.json"
    if out_path.exists() or tag == base_tag:
        raise SystemExit(f"{out_path.name} exists: reports are never overwritten, choose a new --tag")
    text_by_key = _section_texts(cfg)
    router = _router_for(cfg, writer)
    adv = Advisor(cfg, router=router, judge_router=router)
    adv.via = "eval"
    totals = {"answers": 0, "flagged": 0, "rewritten": 0, "same_text": 0, "dropped": 0, "kept_original": 0,
              "unavailable": 0, "lost_answer": 0}
    results = []
    for old in base["results"]:
        row = {k: v for k, v in old.items() if k not in ("claims", "judged_steps")}
        claims = old.get("claims") or {}
        if row["status"] == "answered" and row["steps"] and claims.get("status") == "checked":
            sources = _row_sources(row, text_by_key)
            steps = Advisor.verdict_steps(row["steps"], old.get("judged_steps") or [], claims.get("dropped") or [])
            t0 = time.monotonic()
            new, info = adv.repair_steps(steps, sources, mode)
            info["wall_s"] = round(time.monotonic() - t0, 1)
            totals["answers"] += 1
            totals["unavailable"] += info["status"] == "unavailable"
            for k in ("flagged", "rewritten", "same_text", "dropped", "kept_original"):
                totals[k] += info[k]
            used = {c for st in new for c in st["citations"]}
            row |= {"steps": new, "steps_kept": len(new), "repair": info,
                    "cited": [s for s in row["cited"] if s["id"] in used]}
            if not new:
                totals["lost_answer"] += 1
                row["status"] = "sources_only"
                row["correct_status"] = row["status"] == row["expected_status"]
        results.append(row)
    summaries = {prov: _summary([r for r in results if r["provider"] == prov], s["model"])
                 for prov, s in base["summary"].items()}
    report = {"evaluated_at": now_iso(), "query_file": base.get("query_file"),
              "repair": {"base_tag": base_tag, "mode": mode, "writer": writer} | totals,
              "summary": summaries, "results": results}
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    md = _markdown(report) + (f"\nRepair pass `{mode}` (writer `{writer}`) over `answer_eval_{base_tag}`: "
                              + ", ".join(f"{k} {v}" for k, v in totals.items()) + ".\n")
    (reports / f"{_name('answer_eval', tag)}.md").write_text(md, encoding="utf-8")
    return report["repair"] | {"summary": summaries}


VARIANCE_METRICS = ["in_scope_answered", "in_scope_right_pest_cited", "in_scope_expected_category",
                    "out_of_scope_declined", "steps_kept", "latency_median_s"]
JUDGE_METRICS = ["supported_rate", "partial", "unsupported"]


def _value(v):
    """'19/20' → 19 (the denominator is reported separately)."""
    return int(str(v).split("/")[0]) if isinstance(v, str) and "/" in v else v


def answer_variance(cfg: Config, tags: list[str], name: str) -> dict:
    """Mean and range of each metric over repeated answer-eval runs (reports/answer_eval_<tag>.json)."""
    runs = [json.loads((cfg.path("reports_dir") / f"{_name('answer_eval', t)}.json").read_text(encoding="utf-8"))
            for t in tags]
    out: dict[str, dict] = {}
    for prov in runs[0]["summary"]:
        rows = {}
        for m in VARIANCE_METRICS + JUDGE_METRICS:
            src = [(r.get("claims_judge") or {}).get("per_provider", {}).get(prov, {}) if m in JUDGE_METRICS
                   else r["summary"].get(prov, {}) for r in runs]
            vals = [_value(x.get(m)) for x in src]
            if any(v is None for v in vals):
                continue
            denom = str(src[0].get(m)).split("/")[1] if "/" in str(src[0].get(m)) else None
            rows[m] = {"runs": vals, "mean": round(statistics.mean(vals), 3), "min": min(vals), "max": max(vals),
                       "of": int(denom) if denom else None}
        out[prov] = rows
    report = {"name": name, "tags": tags, "query_file": runs[0]["query_file"], "made_at": now_iso(),
              "evaluated_at": [r["evaluated_at"] for r in runs], "per_provider": out}
    base = cfg.path("reports_dir") / f"answer_eval_variance_{name}"
    base.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [f"# Answer eval over {len(runs)} runs — {name}", "",
             f"Queries `{report['query_file']}`; runs {', '.join(f'`{t}`' for t in tags)}. "
             "Same settings each run; differences are model sampling noise.", ""]
    for prov, rows in out.items():
        lines += [f"## {prov}", "", "| metric | " + " | ".join(f"run {i + 1}" for i in range(len(runs)))
                  + " | mean | range |", "|---|" + "---|" * (len(runs) + 2)]
        for m, r in rows.items():
            of = f" / {r['of']}" if r["of"] else ""
            lines.append(f"| {m}{of} | " + " | ".join(str(v) for v in r["runs"])
                         + f" | {r['mean']} | {r['min']}–{r['max']} |")
        lines.append("")
    base.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")
    return report
