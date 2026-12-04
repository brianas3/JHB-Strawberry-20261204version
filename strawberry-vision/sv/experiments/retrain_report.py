"""Side-by-side report of a no-promote retrain experiment (`sv retrain --no-promote`).

    python -m sv retrain-report RUN [--date YYYY-MM-DD]

Reads only what the evaluation code already wrote, so both models' numbers come from the same code:
* challenger: runs/RUN/{report.json, predictions_*.csv, ood_report.json, model_card.json}
  (`sv evaluate`, τ chosen on validation by the existing rule);
* champion:   runs/RUN/champion_reeval/ (the gate's re-evaluation of production on the same current splits, with
  its τ, temperature and familiarity threshold re-chosen on validation by the same rule);
* JH clean set: reports/jh_field_eval_<date>_<RUN>.json and ..._champion_reeval.json (`sv jh-eval --run … --tag …`);
* the gate's decision: runs/retrain_log.jsonl.
Writes reports/retrain_exp_<date>.{md,json}. Validation decides; test, test_context, JH and unsupported sets are
reported only.
"""
from __future__ import annotations

import json
import os
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np

from ..common import DATA, MANIFEST, ROOT, RUNS, read_csv, write_text_atomic

PRIORITY = ("strawberry_spider_mite", "strawberry_lygus_damage", "strawberry_aphids")
REPORTS = ROOT / "reports"


def _split_metrics(run_dir: Path, split: str, pests: set[str]) -> dict:
    rows = read_csv(run_dir / f"predictions_{split}.csv")
    y = np.array([r["label"] for r in rows])
    p = np.array([r["predicted"] for r in rows])
    acc = np.array([r["outcome"] == "accepted" for r in rows])
    ok = acc & (p == y)
    labels = sorted(set(y))
    out = {"images": len(rows),
           "top1_accuracy": round(float(np.mean(p == y)), 4),
           "top1_macro_recall": round(float(np.mean([np.mean(p[y == c] == c) for c in labels])), 4),
           "gated_macro_recall": round(float(np.mean([np.mean(ok[y == c]) for c in labels])), 4),
           "coverage": round(float(acc.mean()), 4),
           "accuracy_of_answered": round(float(ok.sum() / max(acc.sum(), 1)), 4),
           "wrong_advice": int((acc & np.isin(p, list(pests)) & (p != y)).sum())}
    out["wrong_advice_rate"] = round(out["wrong_advice"] / max(len(rows), 1), 4)
    for c in PRIORITY:
        m = y == c
        out[c] = {"n": int(m.sum()), "top1_recall": round(float(np.mean(p[m] == c)), 4) if m.any() else None,
                  "gated_recall": round(float(np.mean(ok[m])), 4) if m.any() else None}
    return out


def _ood(run_dir: Path) -> dict:
    sets = json.loads((run_dir / "ood_report.json").read_text())["sets"]
    return {k: {"photos": v["photos"], "confident": v["confidently_assigned"],
                "confident_labels": v["confident_predictions"]} for k, v in sets.items()} | {
        "total_confident_rate": round(sum(v["confidently_assigned"] for v in sets.values())
                                      / max(sum(v["photos"] for v in sets.values()), 1), 4)}


def _jh(path: Path) -> dict | None:
    if not path.exists():
        return None
    r = json.loads(path.read_text())
    pl = r["per_label"]
    out = {"scored": r["scored"], "wrong_advice": len(r["wrong_advice_photos"]),
           "pest_organism_recall": pl["pest_organism/ALL"]["recall"],
           "disease_rejection_rate": pl["disease"]["rejection_rate"],
           "disease_healthy": pl["disease"]["accepted_labels"].get("strawberry_healthy", 0),
           "stress_pest_advice": pl["stress"]["pest_advice"],
           "stress_healthy": pl["stress"]["accepted_labels"].get("strawberry_healthy", 0)}
    for c in PRIORITY:
        m = pl.get(f"pest_organism/{c}", {})
        out[c] = {"n": m.get("n"), "recall": m.get("recall")}
    return out


def _licences(classes: list[str]) -> dict:
    rows = [r for r in read_csv(MANIFEST) if r["split"] == "train" and r["label"] in classes]
    lic = Counter(r["license"] for r in rows)
    # Photos added by the 2026-10-31 weekly collection have no 1024 px copy (the champion was trained on the 1024 px
    # copies of every iNaturalist photo it saw), which identifies the train photos the champion never saw.
    new = [r for r in rows if r["source"] == "inaturalist"
           and not (DATA / "raw" / "inat_large" / Path(r["path"]).name).exists()]
    nlic = Counter(r["license"] for r in new)
    return {"train_images": len(rows), "by_licence": dict(lic.most_common()),
            "cc_by_nc_share": round(lic["cc-by-nc"] / len(rows), 4),
            "commercial_ok_share": round(sum(r["commercial_ok"] == "true" for r in rows) / len(rows), 4),
            "new_since_champion": len(new), "new_by_licence": dict(nlic.most_common()),
            "new_cc_by_nc_share": round(nlic["cc-by-nc"] / len(new), 4) if new else None}


def retrain_report(run: str, day: str | None = None) -> dict:
    from ..jh_eval import pest_labels
    day = day or date.today().isoformat()
    pests = pest_labels()
    ch_dir, cp_dir = RUNS / run, RUNS / run / "champion_reeval"
    conf = json.loads((ch_dir / "config.json").read_text())
    hist = [json.loads(x) for x in (ch_dir / "history.jsonl").read_text().splitlines() if x.strip()]
    log = [json.loads(x) for x in (RUNS / "retrain_log.jsonl").read_text().splitlines() if x.strip()]
    gate = next((e for e in reversed(log) if e.get("run") == run), None)
    models = {}
    for name, d in (("challenger", ch_dir), ("champion", cp_dir)):
        card = json.loads((d / "model_card.json").read_text())
        rep = json.loads((d / "report.json").read_text())
        models[name] = {
            "dir": str(d.relative_to(ROOT)), "run": card["run"],
            "temperature": card["temperature"], "threshold": card["threshold"],
            "familiarity_threshold": (card.get("knn") or {}).get("threshold"),
            "blur": [card.get("blur_threshold"), card.get("blur_hard_threshold")],
            "val_macro_recall": rep["val"]["macro_recall"],
            "splits": {s: _split_metrics(d, s, pests) for s in ("val", "test", "test_context")},
            "test_context_visible": (rep.get("test_context_visible") or {}).get("accuracy"),
            "ood": _ood(d),
            "jh": _jh(REPORTS / f"jh_field_eval_{day}_{run if name == 'challenger' else 'champion_reeval'}.json")}
    report = {"date": day, "run": run, "recipe": {k: conf.get(k) for k in ("model", "image_size", "resize",
                                                                           "crop_scale_min", "photo_size", "aux",
                                                                           "settings", "seed")},
              "training": {"epochs": len(hist), "minutes": round(sum(h["seconds"] for h in hist) / 60, 1),
                           "best_epoch": max(hist, key=lambda h: h["val_macro_recall"])["epoch"],
                           "history": hist, "train_counts": conf["train_counts"]},
              "licences": _licences(conf["classes"]),
              "gate": {k: gate.get(k) for k in ("at", "promoted", "dry_run", "would_promote", "reason", "checks",
                                                "challenger_shared", "production_shared")} if gate else None,
              "models": models,
              "production_link": os.readlink(RUNS / "production")}
    REPORTS.mkdir(exist_ok=True)
    base = REPORTS / f"retrain_exp_{day}"
    # The owner-facing recommendation is a judgement, written by hand in <base>_notes.md and appended verbatim.
    notes = base.with_name(base.name + "_notes.md")
    report["notes_file"] = str(notes.relative_to(ROOT)) if notes.exists() else None
    write_text_atomic(base.with_suffix(".json"), json.dumps(report, indent=1, default=str))
    write_text_atomic(base.with_suffix(".md"), _markdown(report) + ("\n" + notes.read_text() if notes.exists() else ""))
    return {"report": str(base.with_suffix(".md").relative_to(ROOT)), "gate": report["gate"]}


def _f(v) -> str:
    return "–" if v is None else f"{v:.3f}" if isinstance(v, float) else str(v)


def _markdown(r: dict) -> str:
    ch, cp = r["models"]["challenger"], r["models"]["champion"]
    g, lic, tr = r["gate"] or {}, r["licences"], r["training"]
    L = [f"# Retrain experiment {r['date']}: `{r['run']}` vs the champion", "",
         "Numbers only (the interpretation is in the overnight report and README). Both columns come from the same "
         "evaluation code on the same current splits: the challenger's `sv evaluate`, and the gate's re-evaluation of "
         f"production kept in `{cp['dir']}`. Validation decides; everything else is reported only. "
         f"Production link: `runs/production → {r['production_link']}` (not promoted).", "",
         f"Gate (`sv retrain --no-promote`): checks {g.get('checks')}, would promote: **{g.get('would_promote')}**, "
         f"promoted: {g.get('promoted')}. Reason: {g.get('reason')}.", "",
         f"Training: {tr['epochs']} epochs, {tr['minutes']} min, best epoch {tr['best_epoch']} "
         f"(recipe {r['recipe']['model']}, {r['recipe']['image_size']} px, {r['recipe']['photo_size']} photos, "
         f"seed {r['recipe']['seed']}).",
         f"Training set: {lic['train_images']} images; CC-BY-NC {lic['cc_by_nc_share']:.1%}, commercial-ok "
         f"{lic['commercial_ok_share']:.1%}; licences {lic['by_licence']}. New since the champion: "
         f"{lic['new_since_champion']} ({lic['new_by_licence']}; CC-BY-NC {_f(lic['new_cc_by_nc_share'])}).", "",
         "| | challenger | champion (re-evaluated) |", "|---|---|---|",
         f"| run | `{ch['run']}` | `{cp['run']}` |",
         f"| τ / T / familiarity (chosen on val) | {ch['threshold']} / {ch['temperature']} / "
         f"{ch['familiarity_threshold']} | {cp['threshold']} / {cp['temperature']} / {cp['familiarity_threshold']} |",
         f"| **val macro recall (decides)** | **{_f(ch['val_macro_recall'])}** | **{_f(cp['val_macro_recall'])}** |"]
    for s in ("val", "test", "test_context"):
        a, b = ch["splits"][s], cp["splits"][s]
        L += [f"| {s}: images | {a['images']} | {b['images']} |",
              f"| {s}: top-1 accuracy / macro recall | {_f(a['top1_accuracy'])} / {_f(a['top1_macro_recall'])} | "
              f"{_f(b['top1_accuracy'])} / {_f(b['top1_macro_recall'])} |",
              f"| {s}: answered / accuracy of answered | {_f(a['coverage'])} / {_f(a['accuracy_of_answered'])} | "
              f"{_f(b['coverage'])} / {_f(b['accuracy_of_answered'])} |",
              f"| {s}: gated macro recall | {_f(a['gated_macro_recall'])} | {_f(b['gated_macro_recall'])} |",
              f"| {s}: wrong advice (rate) | {a['wrong_advice']} ({_f(a['wrong_advice_rate'])}) | "
              f"{b['wrong_advice']} ({_f(b['wrong_advice_rate'])}) |"]
        for c in PRIORITY:
            L.append(f"| {s}: {c.removeprefix('strawberry_')} gated recall (top-1), n={a[c]['n']} | "
                     f"{_f(a[c]['gated_recall'])} ({_f(a[c]['top1_recall'])}) | "
                     f"{_f(b[c]['gated_recall'])} ({_f(b[c]['top1_recall'])}) |")
    L.append(f"| test_context, pest visible: accuracy | {_f(ch['test_context_visible'])} | "
             f"{_f(cp['test_context_visible'])} |")
    for k in ch["ood"]:
        if k == "total_confident_rate":
            L.append(f"| unsupported sets: confident share | {_f(ch['ood'][k])} | {_f(cp['ood'][k])} |")
        else:
            L.append(f"| unsupported {k}: confident / photos | {ch['ood'][k]['confident']} / {ch['ood'][k]['photos']} "
                     f"({ch['ood'][k]['confident_labels']}) | {cp['ood'][k]['confident']} / {cp['ood'][k]['photos']} "
                     f"({cp['ood'][k]['confident_labels']}) |")
    if ch["jh"] and cp["jh"]:
        a, b = ch["jh"], cp["jh"]
        L += [f"| JH clean set: pest-organism recall (n=40) | {_f(a['pest_organism_recall'])} | "
              f"{_f(b['pest_organism_recall'])} |"]
        for c in PRIORITY:
            L.append(f"| JH: {c.removeprefix('strawberry_')} recall, n={a[c]['n']} (n<10) | {_f(a[c]['recall'])} | "
                     f"{_f(b[c]['recall'])} |")
        L += [f"| JH: wrong advice (of {a['scored']}) | {a['wrong_advice']} | {b['wrong_advice']} |",
              f"| JH: diseases → not_invertebrate/expert (healthy) | {_f(a['disease_rejection_rate'])} "
              f"({a['disease_healthy']}) | {_f(b['disease_rejection_rate'])} ({b['disease_healthy']}) |",
              f"| JH: stress → pest advice (healthy) | {a['stress_pest_advice']} ({a['stress_healthy']}) | "
              f"{b['stress_pest_advice']} ({b['stress_healthy']}) |"]
    L += ["", "Validation macro recall per epoch: " + ", ".join(f"{h['epoch']}: {h['val_macro_recall']}"
                                                                for h in tr["history"]) + "."]
    return "\n".join(L) + "\n"
