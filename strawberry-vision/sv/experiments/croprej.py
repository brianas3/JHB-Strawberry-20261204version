"""Crop-level rejectors for the multi-crop fallback (experiment 2026-10-25, follows sv/experiments/multicrop.py).

The fallback failed because crops of off-topic photos (reed galls) and empty background crops got confident,
"familiar enough" pest labels: the familiarity bank holds *whole* training photos, so genuine crops already score
lower and the crop threshold had to be lowered for everything. Two rejectors are tested:

* R1, crop familiarity bank: kNN similarity (k = 10) to crops of a seeded sample of 3,000 training photos, at the
  same crop scales. A crop is compared with crops, not with whole photos.
* R2, crop-correctness classifier: logistic regression on [crop features, log top-1 probability, entropy, whole-bank
  familiarity, crop-bank familiarity] predicting "the crop's pest label is the photo's true label". Trained on
  validation crops only, with 5-fold photo-grouped cross-validation; the rule search uses the out-of-fold scores,
  and test/unsupported photos get the model fitted on all validation crops. Test and unsupported photos are never
  used for fitting or selection.

    python -m sv croprej RUN     # needs `sv multicrop RUN collect-features` → croprej/selection.json + report_<date>.md

Same targets as sv.multicrop: on validation, accepted accuracy ≥ 95% overall and on rescued photos; then, once,
the unsupported-photo gate with tolerance 0 (neither confident labels nor confident pest labels may rise).
"""
from __future__ import annotations

import itertools
import json
from datetime import datetime

import numpy as np
import torch

from .. import knn
from ..common import ROOT, RUNS
from ..evaluate import TARGET_ACCEPTED_ACCURACY
from .multicrop import TIE, _crops_per_photo, _out_dir, decide, metrics, non_pest, ood_metrics

SETS = ("val", "test", "test_context", "ood_A_unsupported_pest_cyclamen_broad_mite", "ood_B_off_topic_reed_gall_mite",
        "ood_C_lookalike_non_target_caterpillars")
SCALE_SETS = ((0.5,), (0.6,), (0.7,), (0.6, 0.7), (0.5, 0.6, 0.7))
FOLDS = 5


def _load_feat(run: str, name: str) -> dict:
    z = np.load(_out_dir(run) / f"cache_feat_{name}.npz")
    d = {k: z[k] for k in z.files}
    d["start"] = np.concatenate([[0], np.cumsum(d["n"])[:-1]])
    d["photo"] = np.repeat(np.arange(len(d["n"])), d["n"])
    return d


def crop_bank_familiarity(feats: np.ndarray, bank: torch.Tensor) -> np.ndarray:
    return knn.scores(torch.from_numpy(feats.astype(np.float32)), bank)


def _design(d: dict, fam2: np.ndarray) -> np.ndarray:
    p = d["crop_p"].astype(np.float32)
    ent = -(p * np.log(np.clip(p, 1e-8, 1))).sum(1, keepdims=True)
    return np.hstack([d["crop_feat"].astype(np.float32), np.log(p.max(1, keepdims=True)), ent,
                      d["crop_fam"][:, None].astype(np.float32), fam2[:, None].astype(np.float32)])


def _fit_logistic(x: np.ndarray, y: np.ndarray, epochs: int = 300, wd: float = 1e-3):
    """Standardised features, L2-regularised logistic regression (full-batch LBFGS). Returns a scorer."""
    mu, sd = x.mean(0), x.std(0) + 1e-6
    xt = torch.from_numpy((x - mu) / sd)
    yt = torch.from_numpy(y.astype(np.float32))
    w = torch.zeros(x.shape[1], requires_grad=True)
    b = torch.zeros(1, requires_grad=True)
    opt = torch.optim.LBFGS([w, b], max_iter=epochs, line_search_fn="strong_wolfe")
    pos = float(yt.mean())
    weight = torch.where(yt > 0, 0.5 / max(pos, 1e-6), 0.5 / max(1 - pos, 1e-6))   # balanced classes

    def closure():
        opt.zero_grad()
        loss = (torch.nn.functional.binary_cross_entropy_with_logits(xt @ w + b, yt, weight=weight)
                + wd * (w ** 2).sum())
        loss.backward()
        return loss
    opt.step(closure)
    w_, b_ = w.detach().numpy(), float(b.detach())
    return lambda z: 1 / (1 + np.exp(-(((z - mu) / sd) @ w_ + b_)))


def _targets(d: dict, card: dict) -> tuple[np.ndarray, np.ndarray]:
    """(rows that could count: crops with a pest label, target: that label is the photo's true label)."""
    classes = card["classes"]
    skip = [classes.index(c) for c in non_pest(card) if c in classes]
    cl = d["crop_p"].argmax(1)
    true = np.array([classes.index(c) if c in classes else -2 for c in d["labels"]])[d["photo"]]
    return ~np.isin(cl, skip), cl == true


def run(cfg: dict, run_name: str) -> dict:
    card = json.loads((RUNS / run_name / "model_card.json").read_text())
    data = {n: _load_feat(run_name, n) for n in SETS if (_out_dir(run_name) / f"cache_feat_{n}.npz").exists()}
    train = _load_feat(run_name, "train_sample")
    bank = torch.from_numpy(train["crop_feat"].astype(np.float32))
    for d in data.values():
        d["fam2"] = crop_bank_familiarity(d["crop_feat"], bank)

    # R2: out-of-fold scores on validation (folds grouped by photo), final model on all validation crops.
    val = data["val"]
    cand, target = _targets(val, card)
    x = _design(val, val["fam2"])
    fold = np.random.default_rng(20261025).integers(0, FOLDS, len(val["n"]))[val["photo"]]
    oof = np.zeros(len(target))
    for k in range(FOLDS):
        tr = cand & (fold != k)
        oof[fold == k] = _fit_logistic(x[tr], target[tr])(x[fold == k])
    final = _fit_logistic(x[cand], target[cand])
    for n, d in data.items():
        d["r2"] = oof if n == "val" else final(_design(d, d["fam2"]))
    # Thresholds for R1 from correct validation crops: keep 99/95/90/80% of them.
    good = cand & target
    r1_thr = [round(float(np.percentile(val["fam2"][good], q)), 4) for q in (1, 5, 10, 20)]
    tau = card["threshold"]

    rows = []
    knn_thr = round((card.get("knn") or {}).get("threshold", 0.0), 4)
    for sc, cc, cf, k, (kind, thr) in itertools.product(
            SCALE_SETS, sorted({round(tau, 4), 0.5, 0.7, 0.9}), (0.0, 0.6, 0.65, knn_thr), (1, 2, 3),
            [("none", None)] + [("R1", t) for t in r1_thr] + [("R2", t) for t in (0.5, 0.7, 0.8, 0.9, 0.95)]):
        rule = {"scales": list(sc), "trigger_conf": None, "trigger_labels": [], "crop_conf": cc,
                "crop_familiarity": cf, "min_agree": k, "rejector": kind, "rejector_threshold": thr}
        ok = None if kind == "none" else (val["fam2"] >= thr if kind == "R1" else val["r2"] >= thr)
        m = metrics(val, decide(val, card, rule, ok), card)
        prec = m["rescued_correct"] / m["rescued"] if m["rescued"] else None
        rows.append({"rule": rule, "val": m, "rescued_precision": None if prec is None else round(prec, 4),
                     "crops_per_photo": _crops_per_photo(val, sc),
                     "meets_target": (m["accepted_accuracy"] or 0) >= TARGET_ACCEPTED_ACCURACY
                     and prec is not None and prec >= TARGET_ACCEPTED_ACCURACY})
    ok_rows = [r for r in rows if r["meets_target"]]
    best = None
    if ok_rows:
        top = max(r["val"]["accepted_correct_macro_recall"] for r in ok_rows)
        best = min([r for r in ok_rows if top - r["val"]["accepted_correct_macro_recall"] < TIE],
                   key=lambda r: (r["crops_per_photo"], -r["rule"]["min_agree"], -r["rule"]["crop_conf"]))
    many = [r for r in rows if r["val"]["rescued"] >= 20]
    precise = max(many, key=lambda r: (r["rescued_precision"], r["val"]["rescued"])) if many else None
    per_kind = {}
    for kind in ("none", "R1", "R2"):
        kr = [r for r in rows if r["rule"]["rejector"] == kind and r["val"]["rescued"] >= 20]
        per_kind[kind] = max(kr, key=lambda r: (r["rescued_precision"], r["val"]["rescued"])) if kr else None

    # Held-out evaluation of the selected rule and of the most precise rule per rejector, once.
    def evaluate(cand_row):
        if not cand_row:
            return None
        rule = cand_row["rule"]
        out = {"rule": rule, "val_rescued_precision": cand_row["rescued_precision"], "sets": {}}
        for n, d in data.items():
            ok = None if rule["rejector"] == "none" else (
                d["fam2"] >= rule["rejector_threshold"] if rule["rejector"] == "R1" else d["r2"] >= rule["rejector_threshold"])
            base, dec = decide(d, card, None), decide(d, card, rule, ok)
            f = ood_metrics if n.startswith("ood_") else metrics
            out["sets"][n] = {"before": f(d, base, card), "after": f(d, dec, card)}
        ood = [n for n in out["sets"] if n.startswith("ood_")]
        g = {f"{key}_{when}": round(sum(out["sets"][n][when][key] * out["sets"][n][when]["photos"] for n in ood))
             for key in ("confident_rate", "confident_pest_rate") for when in ("before", "after")}
        g["passes"] = g["confident_rate_after"] <= g["confident_rate_before"] and \
            g["confident_pest_rate_after"] <= g["confident_pest_rate_before"]
        out["ood_gate"] = g
        return out

    res = {"run": run_name, "created": datetime.now().isoformat(timespec="seconds"), "candidates": len(rows),
           "meeting_target": len(ok_rows), "r1_thresholds": r1_thr,
           "r2_oof_auc": _auc(oof[cand], target[cand]),
           "evaluated": {"selected": evaluate(best), "most_precise": evaluate(precise),
                         **{f"most_precise_{k}": evaluate(v) for k, v in per_kind.items()}}}
    d_out = RUNS / run_name / "croprej"
    d_out.mkdir(exist_ok=True)
    (d_out / "all_candidates_val.json").write_text(json.dumps(rows))
    stem = f"report_{datetime.now():%Y-%m-%d}"
    if (d_out / f"{stem}.json").exists():
        stem = f"report_{datetime.now():%Y-%m-%d_%H%M%S}"
    (d_out / f"{stem}.json").write_text(json.dumps(res, indent=2))
    (d_out / f"{stem}.md").write_text(_markdown(res))
    return {"report": str((d_out / f"{stem}.md").relative_to(ROOT)), "meeting_target": len(ok_rows),
            "r2_oof_auc": res["r2_oof_auc"],
            "gates": {k: (v or {}).get("ood_gate") for k, v in res["evaluated"].items()}}


def _auc(score: np.ndarray, y: np.ndarray) -> float | None:
    if y.all() or not y.any():
        return None
    order = np.argsort(score)
    ranks = np.empty(len(score))
    ranks[order] = np.arange(1, len(score) + 1)
    pos = y.sum()
    return round(float((ranks[y].sum() - pos * (pos + 1) / 2) / (pos * (len(y) - pos))), 4)


def _markdown(res: dict) -> str:
    lines = [f"# Crop-level rejectors for the multi-crop fallback — `{res['run']}`", "",
             f"{res['candidates']} rules searched on validation; **{res['meeting_target']}** met the target (accepted accuracy "
             f"≥ 95% overall and on rescued photos). R1 thresholds (keep 99/95/90/80% of correct val crops): "
             f"{res['r1_thresholds']}. R2 out-of-fold AUC on val crops: {res['r2_oof_auc']}.", ""]
    titles = {"selected": "Selected rule (would be applied)", "most_precise": "Most precise rule overall (≥ 20 val rescues)",
              "most_precise_none": "Most precise without a rejector", "most_precise_R1": "Most precise with R1 (crop bank)",
              "most_precise_R2": "Most precise with R2 (crop classifier)"}
    for key, r in res["evaluated"].items():
        lines += [f"## {titles.get(key, key)}", ""]
        if not r:
            lines += ["None.", ""]
            continue
        lines += [f"Rule: `{json.dumps(r['rule'])}`; rescued precision on val {r['val_rescued_precision']}.", "",
                  "| set | coverage before → after | accepted accuracy | accepted-correct macro recall | rescued (correct) |",
                  "|---|---|---|---|---|"]
        for n, v in r["sets"].items():
            if n.startswith("ood_"):
                continue
            b, a = v["before"], v["after"]
            lines.append(f"| {n} | {b['coverage']} → {a['coverage']} | {b['accepted_accuracy']} → {a['accepted_accuracy']} | "
                         f"{b['accepted_correct_macro_recall']} → {a['accepted_correct_macro_recall']} | "
                         f"{a['rescued']} ({a['rescued_correct']}) |")
        g = r["ood_gate"]
        lines += ["", f"Unsupported photos (A+B+C): confident {g['confident_rate_before']} → {g['confident_rate_after']}, "
                  f"confident pest label {g['confident_pest_rate_before']} → {g['confident_pest_rate_after']}: "
                  f"**{'PASS' if g['passes'] else 'FAIL'}**", ""]
    return "\n".join(lines) + "\n"
