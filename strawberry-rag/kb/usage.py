"""Usage summary for demos: what the advisor answered, with which provider, per day.

    python -m kb usage [--days 7]          # also served at GET /usage

Reads data/logs/requests.jsonl (every ask/advise) and data/logs/diagnoses.jsonl
(every /analyze). Requests are tagged with ``via`` (api, cli, eval); evaluation
runs are reported separately so they don't inflate real usage. Lines written
before the tag existed count as "untagged".
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .config import Config


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows


def summarize(cfg: Config, days: int = 7, providers: list[dict] | None = None, include_eval: bool = False) -> dict:
    """Real use only by default: eval runs (via=eval) are counted in *_by_source but left out of the
    per-day numbers and the diagnosis summary unless include_eval is set."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).date().isoformat()
    a = cfg.data["advisor"]
    requests_log = [r for r in _read(cfg.root / a["log_file"]) if (r.get("at") or "")[:10] >= since]
    diag_log = [r for r in _read(cfg.root / (cfg.data.get("integration") or {}).get(
        "diagnosis_log", "data/logs/diagnoses.jsonl")) if (r.get("at") or "")[:10] >= since]

    per_day: dict[str, dict] = defaultdict(lambda: {"requests": 0, "questions": 0, "diagnoses": 0,
                                                    "answered": 0, "saved_answers": 0, "providers": Counter()})
    via = Counter()
    statuses = Counter()
    for r in requests_log:
        tag = r.get("via") or "untagged"
        via[tag] += 1
        if tag == "eval" and not include_eval:
            continue
        d = per_day[r["at"][:10]]
        d["requests"] += 1
        d["questions" if r.get("type") == "question" else "diagnoses"] += 1
        d["answered"] += r.get("status") == "answered"
        d["saved_answers"] += bool(r.get("cached"))
        statuses[r.get("status")] += 1
        if r.get("llm") and not r.get("cached"):
            d["providers"][r["llm"].get("provider")] += 1

    diag_via = Counter(r.get("via") or "untagged" for r in diag_log)
    if not include_eval:
        diag_log = [r for r in diag_log if r.get("via") != "eval"]
    counties = Counter(r.get("county") or "(none)" for r in diag_log)
    pests = Counter(r.get("pest_group") or r.get("label") or "(none)" for r in diag_log)
    return {
        "since": since,
        "requests_by_source": dict(via),
        "diagnoses_by_source": dict(diag_via),
        "includes_eval": include_eval,
        "per_day": {day: {**v, "providers": dict(v["providers"])} for day, v in sorted(per_day.items())},
        "statuses": dict(statuses),
        "diagnoses": {"total": len(diag_log), "by_county": dict(counties.most_common(10)),
                      "by_pest": dict(pests.most_common(10)),
                      "expert_recommended": sum(1 for r in diag_log if r.get("expert_recommended"))},
        "providers_now": [{"name": p.get("name"), "model": p.get("model"),
                           "quota": {k: v for k, v in (p.get("quota") or {}).items() if not k.startswith("_")},
                           "cooldown_remaining_s": p.get("cooldown_remaining_s"),
                           "cooldown_reason": p.get("cooldown_reason"),
                           **{k: p[k] for k in ("tokens_today", "daily_token_limit") if k in p}}
                          for p in (providers or [])],
    }
