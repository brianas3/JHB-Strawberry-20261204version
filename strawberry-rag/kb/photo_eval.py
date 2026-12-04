"""End-to-end photo evaluation: every photo of a CSV (image_id, path, label) through the running API's POST /analyze.

    python -m kb photo-eval --api http://127.0.0.1:8015 --sets eval/photo_sets/test_context.csv[,…] --tag new

What the grower finally gets is scored per photo, from the true label (labels.yaml; "unsupported:…" = a pest the
system does not cover):
- correct:      right pest → advice for that pest group; healthy photo → "healthy"; out-of-scope label (disease,
                beneficial, whitefly) → expert referral as out of scope; unsupported pest → referral, no advice;
- referred:     no advice, sent to an expert or asked for a new photo (safe, but not the ideal answer);
- missed:       told "no supported pest recognised" (healthy) although a pest or disease is in the photo;
- wrong_advice: advice for a pest group that is not in the photo (the harmful case).
Writes reports/photo_eval_<tag>_<date>.{json,md}; an earlier report is never overwritten.
"""
from __future__ import annotations

import csv
import json
import time
from collections import Counter, defaultdict
from datetime import datetime

import requests
import yaml

from .config import Config
from .crawl import now_iso
from .e2e import _api_key

OUTCOMES = ("correct", "referred", "missed", "wrong_advice")
ADVICE = ("answered", "sources_only")


def outcome(entry: dict | None, label: str, status: str | None, group: str | None) -> str:
    """entry = labels.yaml entry of the true label (None for unsupported pests)."""
    if status in ADVICE:
        return "correct" if entry and entry.get("pest_group") and group == entry["pest_group"] else "wrong_advice"
    if status == "healthy":
        return "correct" if entry and entry.get("healthy") else "missed"
    if status == "unknown_label" and (entry is None or entry.get("out_of_scope")):
        return "correct"
    return "referred"


def _post(base: str, key: str, path: str, data: bytes) -> tuple[int, dict]:
    for attempt in range(4):
        r = requests.post(base + "/analyze", files={"photo": (path.rsplit("/", 1)[-1], data, "image/jpeg")},
                          headers={"X-API-Key": key, "X-KB-Via": "eval"} if key else {}, timeout=300)
        if r.status_code != 429 or attempt == 3:
            break
        time.sleep(61)
    try:
        return r.status_code, r.json()
    except ValueError:
        return r.status_code, {}


def run_photo_eval(cfg: Config, api: str, sets: list[str], tag: str) -> dict:
    labels = yaml.safe_load((cfg.root / cfg.data["advisor"]["labels_file"]).read_text(encoding="utf-8"))["labels"]
    key = _api_key(cfg)
    results = []
    for set_path in sets:
        name = set_path.rsplit("/", 1)[-1].removesuffix(".csv")
        for row in csv.DictReader(open(cfg.root / set_path, encoding="utf-8")):
            t0 = time.time()
            code, body = _post(api, key, row["path"], (cfg.root / row["path"]).read_bytes())
            diag = body.get("diagnosis") or {}
            entry = None if row["label"].startswith("unsupported:") else labels.get(row["label"])
            results.append({"set": name, "image_id": row["image_id"], "label": row["label"],
                            "life_stage": row.get("life_stage", ""), "http": code, "status": body.get("status"),
                            "predicted": diag.get("label"), "pest_group": diag.get("pest_group"),
                            "confidence": diag.get("confidence"), "unfamiliar": bool(diag.get("unfamiliar")),
                            "outcome": outcome(entry, row["label"], body.get("status"), diag.get("pest_group")),
                            "seconds": round(time.time() - t0, 2)})
    summary = {"run_at": now_iso(), "api": api, "tag": tag, "sets": {}}
    for name in dict.fromkeys(r["set"] for r in results):
        rs = [r for r in results if r["set"] == name]
        per_label = defaultdict(Counter)
        for r in rs:
            per_label[r["label"]][r["outcome"]] += 1
        summary["sets"][name] = {
            "photos": len(rs), "outcomes": {o: sum(r["outcome"] == o for r in rs) for o in OUTCOMES},
            "statuses": dict(Counter(r["status"] for r in rs)),
            "per_label": {k: dict(v) for k, v in sorted(per_label.items())},
            "median_seconds": sorted(r["seconds"] for r in rs)[len(rs) // 2] if rs else None}
    out = cfg.path("reports_dir")
    stem = f"photo_eval_{tag}_{datetime.now():%Y-%m-%d}"
    if (out / f"{stem}.json").exists():
        stem = f"photo_eval_{tag}_{datetime.now():%Y-%m-%d_%H%M%S}"
    (out / f"{stem}.json").write_text(json.dumps({"summary": summary, "results": results}, indent=2), encoding="utf-8")
    (out / f"{stem}.md").write_text(_markdown(summary), encoding="utf-8")
    return summary | {"report": f"reports/{stem}.md"}


def _markdown(s: dict) -> str:
    lines = ["# End-to-end photo evaluation", "", f"Run {s['run_at']} against `{s['api']}` (tag `{s['tag']}`): photo → "
             "vision service → /analyze → what the grower gets.", "",
             "| Set | Photos | Correct | Referred (no advice) | Missed (said healthy) | Wrong advice |", "|---|---|---|---|---|---|"]
    for name, v in s["sets"].items():
        n, o = v["photos"], v["outcomes"]
        lines.append(f"| {name} | {n} | " + " | ".join(f"{o[k]} ({o[k] / n:.0%})" for k in OUTCOMES) + " |")
    for name, v in s["sets"].items():
        lines += ["", f"## {name}", "", "| True label | " + " | ".join(OUTCOMES) + " |", "|---|---|---|---|---|"]
        for lab, c in v["per_label"].items():
            lines.append(f"| {lab} | " + " | ".join(str(c.get(k, 0)) for k in OUTCOMES) + " |")
    return "\n".join(lines) + "\n"
