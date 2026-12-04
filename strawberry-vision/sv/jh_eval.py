"""The live model on JH Biotech's Dropbox photos (data/jh_dropbox/manifest.csv, docs/JH_PHOTOS.md).

    python -m sv jh-eval [--run RUN] [--device cpu] [--check-live http://127.0.0.1:8030/vision]

Uses the evaluation's live-equivalent path (sv.evaluate._infer: file bytes → photo.decode → photo gate stats → model
input, fp32, flip-averaged logits, unflipped features) with the run's model card exactly as deployed: temperature,
τ, blur thresholds, familiarity bank and threshold. Nothing is re-chosen, nothing is written into the run.

Only the JH rows marked `held_out_clean = yes` are scored (no near-duplicate of a vision image, not a product label,
diagram or unrelated photo); the others are counted. Outcomes per photo, as the service answers:
    accepted  → the label is shown (advice for an in-scope pest label);
    abstained → "ask an expert" (confidence < τ or unfamiliar);
    rejected  → "retake the photo" (too small, too blurry, or soft and not confident/familiar).

A threshold analysis (τ × familiarity gate) shows what spider-mite recall ≥ 0.85 would cost in wrong advice on the JH
set and on validation (the newest as-deployed predictions_val.csv + the photo gate recomputed from the files); the one
candidate it suggests is also measured once on test_context and on the `sv ood` unsupported sets. Analysis only: the
card is never changed here.

Writes reports/jh_field_eval_<date>.json, .md and _predictions.csv.
"""
from __future__ import annotations

import json
import urllib.request
import uuid
from collections import Counter
from datetime import date, datetime
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch
import yaml

from . import knn, photo
from .common import DATA, MANIFEST, ROOT, RUNS, read_csv, write_csv, write_text_atomic
from .data import source_path
from .evaluate import _infer, softmax
from .predict import Predictor

JH_MANIFEST = DATA / "jh_dropbox" / "manifest.csv"
REPORTS = ROOT / "reports"
RAG_LABELS = ROOT.parent / "strawberry-rag" / "labels.yaml"
PRIORITY = ("strawberry_spider_mite", "strawberry_lygus_damage", "strawberry_aphids")
TARGET_RECALL = 0.85
SMALL_N = 10            # below this many photos a rate is reported but flagged as not meaningful
PEST_SUBSETS = ("pest_organism", "pest_damage_only")
NO_PEST_SUBSETS = ("unsupported_pest", "disease", "nematode", "stress")
TAUS = (0.0, 0.05, 0.10, 0.15, None, 0.25, 0.30, 0.40, 0.50)      # None = the card's τ
KNN_FACTORS = (None, 0.68, 0.66, 0.64, 0.62, 0.60, 0.55, "off")      # None = the card's familiarity threshold


def pest_labels() -> set[str]:
    """Labels that give pest advice: in labels.yaml with a pest_group and not out of scope (read, not imported)."""
    labels = yaml.safe_load(RAG_LABELS.read_text())["labels"]
    return {k for k, v in labels.items() if v and v.get("pest_group") and not v.get("out_of_scope")}


def _outcomes(stats, conf, fam, tau, knn_thr, card, pred_labels=None, exempt=()) -> np.ndarray:
    """photo.outcome per photo; `exempt` = top-1 labels for which the familiarity gate is skipped (analysis only)."""
    out = []
    for k in range(len(conf)):
        w, h, b = stats[k]
        reason, soft = photo.gate_from_stats((int(w), int(h)), b, card)
        thr = None if knn_thr is None or (pred_labels is not None and pred_labels[k] in exempt) else knn_thr
        out.append(photo.outcome(reason, soft, float(conf[k]), tau, None if fam is None else float(fam[k]), thr))
    return np.array(out)


def _rate(x: int, n: int) -> float | None:
    return round(x / n, 4) if n else None


def group_metrics(mask, target, outcome, pred, pests) -> dict:
    """Rates for the photos in `mask`. target = the expected pest label, or None when no pest advice is expected."""
    n = int(mask.sum())
    acc = mask & (outcome == "accepted")
    m = {"n": n, "small_n": n < SMALL_N,
         "accepted": int(acc.sum()), "expert": int((mask & (outcome == "abstained")).sum()),
         "retake": int((mask & (outcome == "rejected")).sum())}
    pest_adv = acc & np.isin(pred, list(pests))
    m |= {"coverage": _rate(m["accepted"], n), "referral_rate": _rate(m["expert"] + m["retake"], n),
          "expert_rate": _rate(m["expert"], n), "retake_rate": _rate(m["retake"], n)}
    if target:
        correct = acc & (pred == target)
        m |= {"correct": int(correct.sum()),
              "accuracy_labelled": _rate(int(correct.sum()), m["accepted"]),
              "recall": _rate(int(correct.sum()), n),
              "wrong_advice": int((pest_adv & (pred != target)).sum()),
              "wrong_advice_rate": _rate(int((pest_adv & (pred != target)).sum()), n)}
    else:
        rejected_ok = (acc & (pred == "strawberry_not_invertebrate")) | (mask & (outcome != "accepted"))
        m |= {"rejection_rate": _rate(int(rejected_ok.sum()), n),
              "pest_advice": int(pest_adv.sum()), "pest_advice_rate": _rate(int(pest_adv.sum()), n),
              "accepted_labels": dict(Counter(pred[acc]).most_common())}
    return m


def _answer(outcome: str, pred: str) -> str:
    return pred if outcome == "accepted" else {"abstained": "expert", "rejected": "retake"}[outcome]


def _gate_stats(path: str) -> list[float]:
    """[width, height, blur] as sv.evaluate._LivePhotos computes them (no model needed)."""
    try:
        img = photo.decode(Path(path).read_bytes())
    except photo.PhotoError:
        return [0.0, 0.0, 0.0]
    blur = photo.blur_score(img) if min(img.size) >= photo.MIN_SIDE else 0.0
    return [float(img.size[0]), float(img.size[1]), blur]


def _split_predictions(run_dir: Path, split: str) -> Path:
    """Predictions with familiarity: the newest as-deployed re-evaluation (`sv evaluate RUN --out DIR
    --as-deployed`), else the run's own file (older runs have no familiarity column)."""
    for p in sorted(run_dir.glob(f"reeval_as_deployed_*/predictions_{split}.csv"), reverse=True) + \
            [run_dir / f"predictions_{split}.csv"]:
        rows = read_csv(p)
        if rows and rows[0].get("familiarity"):
            return p
    raise FileNotFoundError(f"no predictions_{split}.csv with familiarity under {run_dir}: run `sv evaluate "
                            f"{run_dir.name} --out {run_dir}/reeval_as_deployed_<date> --as-deployed` first")


def _val_set(run_dir: Path, card: dict, classes: list[str], split: str = "val") -> dict:
    """A split's predictions as deployed + the photo gate stats recomputed from the same files."""
    src = _split_predictions(run_dir, split)
    preds = read_csv(src)
    man = {r["image_id"]: r for r in read_csv(MANIFEST)}
    rows = [r for r in preds if r["image_id"] in man]
    paths = [str(source_path(man[r["image_id"]], card.get("photo_size", "medium"))) for r in rows]
    with Pool(16) as pool:
        stats = np.array(pool.map(_gate_stats, paths, chunksize=32))
    return {"y": np.array([r["label"] for r in rows]), "pred": np.array([r["predicted"] for r in rows]),
            "conf": np.array([float(r["confidence"]) for r in rows]),
            "fam": np.array([float(r["familiarity"]) for r in rows]),
            "stats": stats, "published_outcome": np.array([r["outcome"] for r in rows]),
            "missing": len(preds) - len(rows), "source": str(src.relative_to(ROOT))}


def _sweep(jh: dict, val: dict, card: dict, pests: set[str]) -> list[dict]:
    rows = []
    for tau in TAUS:
        t = card["threshold"] if tau is None else tau
        for kf in KNN_FACTORS:
            variants = [("card" if kf is None else f"{kf}", card["knn"]["threshold"] if kf is None else
                         (None if kf == "off" else kf), ())]
            if kf is None:
                variants.append(("off for spider-mite top-1", card["knn"]["threshold"], ("strawberry_spider_mite",)))
            for name, thr, exempt in variants:
                r = {"tau": t, "familiarity_gate": name, "familiarity_threshold": thr,
                     "is_live_setting": tau is None and kf is None and not exempt}
                o = _outcomes(jh["stats"], jh["conf"], jh["fam"], t, thr, card, jh["pred"], exempt)
                acc = o == "accepted"
                for lab in PRIORITY:
                    m = (jh["subset"] == "pest_organism") & (jh["target"] == lab)
                    r[f"jh_recall_{lab}"] = _rate(int((m & acc & (jh["pred"] == lab)).sum()), int(m.sum()))
                core = (jh["core"] == "yes") & (jh["target"] == "strawberry_spider_mite")
                r["jh_recall_spider_mite_core_stage"] = _rate(int((core & acc & (jh["pred"] == jh["target"])).sum()),
                                                             int(core.sum()))
                po = jh["subset"] == "pest_organism"
                r["jh_pest_organism_recall"] = _rate(int((po & acc & (jh["pred"] == jh["target"])).sum()),
                                                     int(po.sum()))
                wrong = acc & np.isin(jh["pred"], list(pests)) & (jh["pred"] != jh["target"])
                r["jh_wrong_advice"] = int(wrong.sum())
                r["jh_wrong_advice_rate"] = _rate(int(wrong.sum()), len(o))
                vo = _outcomes(val["stats"], val["conf"], val["fam"], t, thr, card, val["pred"], exempt)
                vacc = vo == "accepted"
                vcorrect = vacc & (val["pred"] == val["y"])
                for lab in PRIORITY:
                    m = val["y"] == lab
                    r[f"val_recall_{lab}"] = _rate(int((m & vcorrect).sum()), int(m.sum()))
                r["val_macro_recall"] = round(float(np.mean([np.mean(vcorrect[val["y"] == c])
                                                             for c in sorted(set(val["y"]))])), 4)
                r["val_coverage"] = round(float(vacc.mean()), 4)
                r["val_accepted_accuracy"] = _rate(int(vcorrect.sum()), int(vacc.sum()))
                vwrong = vacc & np.isin(val["pred"], list(pests)) & (val["pred"] != val["y"])
                r["val_wrong_advice"] = int(vwrong.sum())
                r["val_wrong_advice_rate"] = round(float(vwrong.mean()), 4)
                rows.append(r)
    return rows


def _post(url: str, path: Path) -> dict:
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + path.read_bytes() + \
        f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def _check_live(url: str, rows: list[dict], pred, conf, outcome) -> dict:
    """POST every scored photo to the running service and compare its answer with ours."""
    diffs = []
    for k, r in enumerate(rows):
        live = _post(url, ROOT / r["path"])
        if outcome[k] == "rejected":
            same = live["image_ok"] is False
        elif outcome[k] == "abstained":
            same = live["image_ok"] and live["abstain"] and live["label"] == pred[k] \
                and abs(live["confidence"] - conf[k]) <= 0.002
        else:
            same = live["image_ok"] and not live["abstain"] and live["label"] == pred[k] \
                and abs(live["confidence"] - conf[k]) <= 0.002
        if not same:
            diffs.append({"path": r["path"], "ours": [outcome[k], pred[k], round(float(conf[k]), 4)],
                          "live": [live.get("image_ok"), live.get("abstain"), live.get("label"),
                                   live.get("confidence")]})
    return {"url": url, "photos": len(rows), "different": len(diffs), "differences": diffs[:20]}


def jh_eval(run: str | None = None, device: str = "cpu", check_live: str | None = None,
            day: str | None = None, tag: str = "") -> dict:
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    day = day or date.today().isoformat()
    pr = Predictor(run, device=device)
    card, classes = pr.card, pr.classes
    run_dir = (RUNS / (run or "production")).resolve()
    pests = pest_labels()
    all_rows = read_csv(JH_MANIFEST)
    rows = [r for r in all_rows if r["held_out_clean"] == "yes"]
    excluded = Counter(r["test_subset"] for r in all_rows if r["held_out_clean"] != "yes")

    # Live-equivalent inference. _infer needs a class index per row; the JH truth is kept separately.
    logits, _, feats, stats = _infer(pr.model, [r | {"label": classes[0]} for r in rows], classes, pr.recipe,
                                     pr.device)
    probs = softmax(logits / card["temperature"])
    order = np.argsort(-probs, 1)
    pred = np.array([classes[i] for i in order[:, 0]])
    conf = probs.max(1)
    fam = knn.scores(feats, pr.bank.to(pr.device)) if pr.bank is not None and feats is not None else None
    knn_thr = card["knn"]["threshold"] if card.get("knn") else None
    outcome = _outcomes(stats, conf, fam, card["threshold"], knn_thr, card)
    gate = [photo.gate_from_stats((int(w), int(h)), b, card) for w, h, b in stats]

    subset = np.array([r["test_subset"] for r in rows])
    target = np.array([r["mapped_label"] if r["test_subset"] in PEST_SUBSETS else "" for r in rows])
    jh = {"stats": stats, "conf": conf, "fam": fam, "pred": pred, "subset": subset, "target": target,
          "core": np.array([r["core_stage"] for r in rows])}

    # Per JH label (pests: organism visible and damage only separately) and per no-pest subset.
    per_label = {}
    for s in PEST_SUBSETS:
        for lab in sorted(set(target[subset == s])):
            per_label[f"{s}/{lab}"] = group_metrics((subset == s) & (target == lab), lab, outcome, pred, pests)
        m = subset == s
        per_label[f"{s}/ALL"] = {"n": int(m.sum()),
                                 "recall": _rate(int((m & (outcome == "accepted") & (pred == target)).sum()),
                                                 int(m.sum())),
                                 "coverage": _rate(int((m & (outcome == "accepted")).sum()), int(m.sum())),
                                 "wrong_advice": int((m & (outcome == "accepted") & np.isin(pred, list(pests))
                                                      & (pred != target)).sum())}
    core = (subset == "pest_organism") & (jh["core"] == "yes")
    for lab in sorted(set(target[core])):
        per_label[f"pest_organism_core_stage/{lab}"] = group_metrics(core & (target == lab), lab, outcome, pred, pests)
    for s in NO_PEST_SUBSETS:
        per_label[s] = group_metrics(subset == s, None, outcome, pred, pests)

    # Confusion: JH truth → system answer (a label only when accepted, else expert / retake).
    confusion = {}
    for k, r in enumerate(rows):
        key = f"{r['mapped_label']} [{'damage only' if subset[k] == 'pest_damage_only' else 'organism'}]" \
            if subset[k] in PEST_SUBSETS else subset[k]
        confusion.setdefault(key, Counter())[_answer(outcome[k], pred[k])] += 1
    confusion_top1 = {}
    for k, r in enumerate(rows):
        key = r["mapped_label"] if subset[k] in PEST_SUBSETS else subset[k]
        confusion_top1.setdefault(key, Counter())[pred[k]] += 1

    preds_rows = []
    for k, r in enumerate(rows):
        reason, soft = gate[k]
        preds_rows.append({
            "path": r["path"], "jh_subfolder": r["jh_subfolder"], "test_subset": subset[k],
            "content_type": r["content_type"], "life_stage": r["life_stage"], "core_stage": r["core_stage"],
            "mapped_label": r["mapped_label"], "predicted": pred[k], "confidence": round(float(conf[k]), 4),
            "second": classes[order[k, 1]], "second_confidence": round(float(probs[k, order[k, 1]]), 4),
            "familiarity": "" if fam is None else round(float(fam[k]), 4),
            "familiar": "" if fam is None else bool(fam[k] >= knn_thr),
            "width": int(stats[k][0]), "height": int(stats[k][1]), "blur": round(float(stats[k][2]), 2),
            "photo_gate": reason or ("soft" if soft else "ok"), "outcome": outcome[k],
            "answer": _answer(outcome[k], pred[k]),
            "correct": bool(subset[k] in PEST_SUBSETS and outcome[k] == "accepted" and pred[k] == target[k]),
            "wrong_advice": bool(outcome[k] == "accepted" and pred[k] in pests and pred[k] != target[k])})

    # Failures of the priority classes; when there are fewer than 3, the closest calls among the correct answers
    # (smallest familiarity margin, then confidence margin) fill the list, marked as near misses.
    failures = {}
    for lab in PRIORITY:
        mine = [p for p in preds_rows if p["mapped_label"] == lab and p["test_subset"] in PEST_SUBSETS]
        cand = [p | {"kind": "failure"} for p in mine if not p["correct"]]
        cand.sort(key=lambda p: (p["test_subset"] != "pest_organism", -p["confidence"]))
        near = [p | {"kind": "near miss (correct)"} for p in mine if p["correct"]]
        near.sort(key=lambda p: (float(p["familiarity"] or 1) - (knn_thr or 0), p["confidence"]))
        failures[lab] = {"failures": len(cand), "examples": (cand + near)[:3]}

    val = _val_set(run_dir, card, classes)
    val_live = _outcomes(val["stats"], val["conf"], val["fam"], card["threshold"], knn_thr, card)
    sweep = _sweep(jh, val, card, pests)
    # The one candidate the sweep suggests on validation (no familiarity gate when the top-1 is spider mite), measured
    # once on test_context after that choice, next to the live setting. Reported, never used to choose.
    tc = _val_set(run_dir, card, classes, "test_context")
    tc_check = {"source": tc["source"], "photos": len(tc["y"])}
    for name, exempt in (("live", ()), ("off for spider-mite top-1", ("strawberry_spider_mite",))):
        o = _outcomes(tc["stats"], tc["conf"], tc["fam"], card["threshold"], knn_thr, card, tc["pred"], exempt)
        ok = (o == "accepted") & (tc["pred"] == tc["y"])
        wrong = (o == "accepted") & np.isin(tc["pred"], list(pests)) & (tc["pred"] != tc["y"])
        tc_check[name] = {f"recall_{lab}": _rate(int((ok & (tc["y"] == lab)).sum()), int((tc["y"] == lab).sum()))
                          for lab in PRIORITY} | {
            f"n_{lab}": int((tc["y"] == lab).sum()) for lab in PRIORITY} | {
            "wrong_advice": int(wrong.sum()), "coverage": round(float(np.mean(o == "accepted")), 4),
            "matches_published_outcomes": int((o == tc["published_outcome"]).sum()) if not exempt else None}

    report = {
        "evaluated": datetime.now().isoformat(timespec="seconds"), "run": card["run"], "device": str(pr.device),
        "card": {k: card.get(k) for k in ("temperature", "threshold", "knn", "blur_threshold",
                                          "blur_hard_threshold", "min_side")},
        "jh_manifest": str(JH_MANIFEST.relative_to(ROOT)), "jh_rows": len(all_rows), "scored": len(rows),
        "excluded": dict(excluded), "pest_labels": sorted(pests), "target_recall": TARGET_RECALL,
        "small_n": SMALL_N, "outcomes": dict(Counter(outcome)), "per_label": per_label,
        "confusion": {k: dict(v) for k, v in confusion.items()},
        "confusion_top1_ignoring_gates": {k: dict(v) for k, v in confusion_top1.items()},
        "familiar_share": None if fam is None else round(float(np.mean(fam >= knn_thr)), 4),
        "familiar_share_by_subset": {} if fam is None else {
            s: round(float(np.mean(fam[subset == s] >= knn_thr)), 4) for s in sorted(set(subset))},
        "failures": failures,
        "wrong_advice_photos": [{k: p[k] for k in ("path", "test_subset", "mapped_label", "predicted", "confidence",
                                                   "familiarity")} for p in preds_rows if p["wrong_advice"]],
        "validation": {"source": val["source"], "photos": len(val["y"]), "missing_from_manifest": val["missing"],
                       "live_outcome_matches_published": int((val_live == val["published_outcome"]).sum())},
        "threshold_sweep": sweep,
        "test_context_check": tc_check,
        "unsupported_photos_check": _unsupported_check(pr),
    }
    if check_live:
        report["live_service_check"] = _check_live(check_live, rows, pred, conf, outcome)
    REPORTS.mkdir(exist_ok=True)
    base = REPORTS / f"jh_field_eval_{day}{'_' + tag if tag else ''}"
    write_csv(base.with_name(base.name + "_predictions.csv"), preds_rows, list(preds_rows[0]))
    write_text_atomic(base.with_suffix(".json"), json.dumps(report, indent=1, default=str))
    write_text_atomic(base.with_suffix(".md"), _markdown(report, day))
    return {"report": str(base.with_suffix(".md").relative_to(ROOT)), "scored": len(rows),
            "outcomes": report["outcomes"],
            "recall": {lab: per_label.get(f"pest_organism/{lab}", {}).get("recall") for lab in PRIORITY},
            "live_service_check": (report.get("live_service_check") or {}).get("different")}


def _fmt(v) -> str:
    return "–" if v is None else f"{v:.2f}" if isinstance(v, float) else str(v)


def _markdown(r: dict, day: str) -> str:
    """Numbers only; the interpretation is written in docs/JH_PHOTOS.md and the overnight report."""
    c = r["card"]
    L = [f"# JH field-photo evaluation, {day}", "",
         f"Run `{r['run']}` (live card: T {c['temperature']}, τ {c['threshold']}, familiarity threshold "
         f"{(c['knn'] or {}).get('threshold')}, blur soft/hard {c['blur_threshold']}/{c['blur_hard_threshold']}), "
         f"device {r['device']}, live-equivalent path. Reproduce: `.venv/bin/python -m sv jh-eval --check-live "
         f"http://127.0.0.1:8030/vision`.", "",
         f"Scored {r['scored']} of {r['jh_rows']} JH images (`held_out_clean = yes` in `{r['jh_manifest']}`). "
         f"Left out: " + ", ".join(f"{k} {v}" for k, v in sorted(r["excluded"].items())) + ".",
         f"Outcomes: " + ", ".join(f"{k} {v}" for k, v in sorted(r["outcomes"].items())) +
         f". Familiar (≥ familiarity threshold): {_fmt(r['familiar_share'])} overall; by subset "
         + ", ".join(f"{k} {_fmt(v)}" for k, v in r["familiar_share_by_subset"].items()) + ".", ""]
    if "live_service_check" in r:
        lc = r["live_service_check"]
        L += [f"Live service check: {lc['photos']} photos POSTed to `{lc['url']}`, {lc['different']} answers differ.",
              ""]
    L += [f"n < {r['small_n']}: the rate is shown but means little (one photo moves it by ≥ 0.1).", "",
          "## Pests, per JH label", "",
          "| Subset / label | n | labelled | expert | retake | coverage | accuracy of labelled | recall | "
          "wrong advice | referral |", "|---|---|---|---|---|---|---|---|---|---|"]
    for k, m in r["per_label"].items():
        if k.startswith(PEST_SUBSETS + ("pest_organism_core_stage",)) and not k.endswith("/ALL"):
            flag = " (n<10)" if m["small_n"] else ""
            L.append(f"| {k} | {m['n']}{flag} | {m['accepted']} | {m['expert']} | {m['retake']} | "
                     f"{_fmt(m['coverage'])} | {_fmt(m['accuracy_labelled'])} | {_fmt(m['recall'])} | "
                     f"{m['wrong_advice']} ({_fmt(m['wrong_advice_rate'])}) | {_fmt(m['referral_rate'])} |")
    for s in PEST_SUBSETS:
        a = r["per_label"][f"{s}/ALL"]
        L.append(f"| **{s} all** | {a['n']} | | | | {_fmt(a['coverage'])} | | {_fmt(a['recall'])} | "
                 f"{a['wrong_advice']} | |")
    L += ["", f"Target: recall ≥ {r['target_recall']} for spider mite, lygus, aphids.", "",
          "## No pest advice expected", "",
          "| Subset | n | rejection rate (not_invertebrate / expert / retake) | pest advice | labels given |",
          "|---|---|---|---|---|"]
    for s in NO_PEST_SUBSETS:
        m = r["per_label"][s]
        flag = " (n<10)" if m["small_n"] else ""
        L.append(f"| {s} | {m['n']}{flag} | {_fmt(m['rejection_rate'])} | {m['pest_advice']} "
                 f"({_fmt(m['pest_advice_rate'])}) | "
                 + ", ".join(f"{k} {v}" for k, v in m["accepted_labels"].items()) + f"; expert {m['expert']}, "
                 f"retake {m['retake']} |")
    cols = sorted({a for v in r["confusion"].values() for a in v}, key=lambda a: (a in ("expert", "retake"), a))
    L += ["", "## Confusion (JH truth → system answer)", "",
          "| JH truth | " + " | ".join(a.removeprefix("strawberry_") for a in cols) + " |",
          "|---" * (len(cols) + 1) + "|"]
    for k, v in r["confusion"].items():
        L.append(f"| {k.removeprefix('strawberry_')} | " + " | ".join(str(v.get(a, "")) for a in cols) + " |")
    L += ["", "## Wrong advice (a wrong in-scope pest label shown)", ""]
    L += [f"- `{w['path']}` ({w['test_subset']}, JH {w['mapped_label']}) → {w['predicted']} "
          f"{w['confidence']}, familiarity {w['familiarity']}" for w in r["wrong_advice_photos"]] or ["- none"]
    L += ["", "## Failure examples (priority classes)", "",
          "| JH label | kind | image | subset | predicted (top-1) | confidence | familiarity | photo gate | answer |",
          "|---|---|---|---|---|---|---|---|---|"]
    for lab, f in r["failures"].items():
        for e in f["examples"]:
            L.append(f"| {lab.removeprefix('strawberry_')} | {e['kind']} | `{e['path']}` | {e['test_subset']} | "
                     f"{e['predicted'].removeprefix('strawberry_')} | {e['confidence']} | {e['familiarity']} | "
                     f"{e['photo_gate']} | {e['answer']} |")
        L.append(f"| {lab.removeprefix('strawberry_')}: {f['failures']} failure(s) in total | | | | | | | | |")
    L += ["", "## Threshold analysis (not applied)", "",
          "Recall = labelled and correct / n. Wrong advice = labelled with a wrong in-scope pest label. JH: the "
          f"{r['scored']} scored photos; validation: {r['validation']['photos']} photos "
          f"(`{r['validation']['source']}`, photo gate recomputed from the files; the live setting reproduces "
          f"{r['validation']['live_outcome_matches_published']} of its outcomes).", "",
          "| τ | familiarity gate | JH spider mite (n=5) | JH lygus | JH aphids | JH all pests | JH wrong advice | "
          "val spider mite | val lygus | val aphids | val macro | val coverage | val wrong advice |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    tau_live = r["card"]["threshold"]
    for s in r["threshold_sweep"]:
        # Markdown: every gate setting at the live τ, and every τ for the live gate and for no gate (all in JSON).
        if not (s["tau"] == tau_live or s["familiarity_gate"] in ("card", "off")):
            continue
        live = " **(live)**" if s["is_live_setting"] else ""
        L.append(f"| {s['tau']:.4g}{live} | {s['familiarity_gate']} | "
                 f"{_fmt(s['jh_recall_strawberry_spider_mite'])} | {_fmt(s['jh_recall_strawberry_lygus_damage'])} | "
                 f"{_fmt(s['jh_recall_strawberry_aphids'])} | {_fmt(s['jh_pest_organism_recall'])} | "
                 f"{s['jh_wrong_advice']} | {_fmt(s['val_recall_strawberry_spider_mite'])} | "
                 f"{_fmt(s['val_recall_strawberry_lygus_damage'])} | {_fmt(s['val_recall_strawberry_aphids'])} | "
                 f"{_fmt(s['val_macro_recall'])} | {_fmt(s['val_coverage'])} | "
                 f"{s['val_wrong_advice']} ({_fmt(s['val_wrong_advice_rate'])}) |")
    tc = r["test_context_check"]
    L += ["", "## The validation candidate on test_context (measured once, not used to choose)", "",
          f"`{tc['source']}`, {tc['photos']} photos; spider mite n={tc['live']['n_strawberry_spider_mite']}, "
          f"lygus n={tc['live']['n_strawberry_lygus_damage']}, aphids n={tc['live']['n_strawberry_aphids']}.", "",
          "| setting | spider mite recall | lygus recall | aphids recall | coverage | wrong advice |",
          "|---|---|---|---|---|---|"]
    for name in ("live", "off for spider-mite top-1"):
        s = tc[name]
        L.append(f"| {name} | {_fmt(s['recall_strawberry_spider_mite'])} | {_fmt(s['recall_strawberry_lygus_damage'])}"
                 f" | {_fmt(s['recall_strawberry_aphids'])} | {_fmt(s['coverage'])} | {s['wrong_advice']} |")
    L.append(f"\nThe live setting reproduces {tc['live']['matches_published_outcomes']} of {tc['photos']} published "
             "test_context outcomes.")
    u = r["unsupported_photos_check"]
    L += ["", "## The candidate on the unsupported-photo sets (`sv ood`, the gate's veto criterion)", "",
          "Photos that the live service abstains on as *unfamiliar* although their top-1 is spider mite at ≥ τ: "
          "the exemption would show them a spider-mite label.", "",
          "| set | photos | live: confident labels | extra spider-mite labels with the exemption |",
          "|---|---|---|---|"]
    for name, s in u.items():
        L.append(f"| {name} | {s['photos']} | {s['live_confident']} | {s['extra_spider_mite_labels']} |")
    return "\n".join(L) + "\n"


def _unsupported_check(pr: Predictor) -> dict:
    """sv.ood's unsupported sets through the live Predictor: how many more confident labels the spider-mite
    familiarity exemption would give (each would be spider-mite advice for a photo that is not a spider mite)."""
    from .common import load_config
    from .ood import _sets
    out = {}
    for name, paths in _sets(load_config()).items():
        res = [pr.predict_path(ROOT / p) for p in paths if (ROOT / p).exists()]
        ok = [x for x in res if x["image_ok"]]
        out[name] = {"photos": len(res), "live_confident": sum(not x["abstain"] for x in ok),
                     "extra_spider_mite_labels": sum(x["abstain"] and x.get("unfamiliar") and
                                                     x["label"] == "strawberry_spider_mite" and
                                                     x["confidence"] >= pr.card["threshold"] for x in ok)}
    return out
