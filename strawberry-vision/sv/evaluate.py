"""Evaluate a trained run; choose temperature, abstention threshold and blur threshold on validation only.

    python -m sv evaluate <run>     → runs/<run>/report.{json,md}, confusion_test.csv, predictions_*.csv,
                                      model_card.json (everything inference needs)
    python -m sv compare <run> <run> …
    python -m sv promote <run>      → runs/production points at <run>

Choices made on the validation split, never on test:
* temperature T minimising validation NLL, so confidences are better calibrated (ECE reported before/after);
* threshold τ on the calibrated top-1 probability: the lowest τ whose accepted validation predictions
  are ≥ TARGET_ACCEPTED_ACCURACY correct. That maximises coverage at that accuracy. (A class-balanced variant,
  `choose_threshold(..., balanced=True)`, was tried and not adopted: it lowered τ.) Below τ the
  prediction is flagged `abstain` (→ expert). 0.95, not 0.90: at 0.90 the first model already met the
  target with no threshold at all (validation accuracy 0.908), so it would never abstain, and a wrong
  pest means wrong spray advice;
* blur thresholds: `blur_threshold` = the BLUR_PERCENTILE of training-image sharpness ("softer than 99.5% of what
  the model was trained on"); `blur_hard_threshold` = the 99th percentile of validation photos blurred with radius 3.
  Below the hard one → image_ok = false; in between ("soft") → kept only if the model is confident.
The test split (and test_context) is only read here, once the run is finished.

Live-equivalent (PLAN #14, 2026-11-10): every photo is decoded and gated exactly as the /vision service does it
(sv.photo: decode → photo gate → model input), the familiarity bank is the stored fp16 one, and the card's rounded
temperature, τ, blur and familiarity thresholds are the ones applied. Each prediction file holds the live outcome
(accepted / abstained / rejected) and the familiarity; `tests/test_production.py` checks that the service gives the
same label, confidence, familiarity and outcome. Test scores are also split by label status (research-grade vs
needs-ID) and shown without photos whose photographer also has training photos (PLAN #13).

`evaluate_run(cfg, run, out_dir=…)` writes every output (card, bank, report, predictions) to another folder, so
the live run can be re-evaluated without changing it (sv.retrain). Card, bank and report are written atomically.
"""
from __future__ import annotations

import json
import os
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
import torch

from . import knn, photo
from .common import DATA, MANIFEST, ROOT, RUNS, read_csv, write_csv, write_text_atomic
from .data import eval_transform, load_rgb, recipe_of, source_path, to_device
from .models import build, pick_device
from .photo import MIN_SIDE, blur_score

TARGET_ACCEPTED_ACCURACY = 0.95
BLUR_PERCENTILE = 0.5
BLUR_SAMPLE = 1500


def softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def nll(logits, y, t):
    p = softmax(logits / t)
    return float(-np.mean(np.log(p[np.arange(len(y)), y] + 1e-12)))


def fit_temperature(logits: np.ndarray, y: np.ndarray) -> float:
    grid = np.exp(np.linspace(np.log(0.3), np.log(5.0), 200))
    return float(grid[int(np.argmin([nll(logits, y, t) for t in grid]))])


def ece(probs: np.ndarray, y: np.ndarray, bins: int = 15) -> float:
    conf, pred = probs.max(1), probs.argmax(1)
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            total += m.mean() * abs(np.mean(pred[m] == y[m]) - conf[m].mean())
    return float(total)


def choose_threshold(probs: np.ndarray, y: np.ndarray, target: float, balanced: bool = False) -> dict:
    """Lowest τ whose accepted validation predictions are ≥ target correct.

    balanced=True weighs every true class the same (each image counts 1/n_class). Tried 2026-10-24 to stop τ from
    falling when one class grows, and NOT adopted: on the stored validation predictions it lowered τ further
    (production 0.769 → 0.738, whitefly challenger 0.696 → 0.681), so more unsupported photos would pass.
    """
    conf, correct = probs.max(1), probs.argmax(1) == y
    counts = np.bincount(y, minlength=probs.shape[1]).astype(float)
    w = 1.0 / counts[y] if balanced else np.ones(len(y))
    order = np.argsort(-conf)
    cum_acc = np.cumsum((w * correct)[order]) / np.cumsum(w[order])
    ok = np.nonzero(cum_acc >= target)[0]
    if len(ok) == 0:
        return {"threshold": 1.0, "val_coverage": 0.0, "val_accepted_accuracy": None, "target_reached": False,
                "rule": "class_balanced" if balanced else "plain"}
    k = ok.max()                       # largest accepted set that still meets the target
    tau = float(conf[order][k])
    keep = conf >= tau
    return {"threshold": round(tau, 4), "val_coverage": round(float(np.mean(keep)), 4),
            "val_accepted_accuracy": round(float(correct[keep].mean()), 4),
            "val_balanced_accepted_accuracy": round(float((w * correct)[keep].sum() / w[keep].sum()), 4),
            "target_reached": True, "rule": "class_balanced" if balanced else "plain"}


def per_class(y: np.ndarray, pred: np.ndarray, classes: list[str]) -> dict:
    out = {}
    for i, c in enumerate(classes):
        support = int(np.sum(y == i))
        tp = int(np.sum((pred == i) & (y == i)))
        npred = int(np.sum(pred == i))
        rec = tp / support if support else None
        prec = tp / npred if npred else None
        f1 = 2 * prec * rec / (prec + rec) if prec and rec else (0.0 if support else None)
        out[c] = {"support": support, "recall": None if rec is None else round(rec, 4),
                  "precision": None if prec is None else round(prec, 4), "f1": None if f1 is None else round(f1, 4)}
    return out


def group_of(classes: list[str], groups: dict) -> np.ndarray:
    """Index of each class's look-alike group (classes outside any group are their own group)."""
    names = {c: g for g, members in groups.items() if not g.startswith("_") for c in members}
    keys = sorted({names.get(c, c) for c in classes})
    return np.array([keys.index(names.get(c, c)) for c in classes])


def split_metrics(probs: np.ndarray, y: np.ndarray, classes: list[str], tau: float, groups: dict | None = None,
                  keep: np.ndarray | None = None) -> dict:
    """keep = photos that pass the familiarity gate (None = no gate); accepted = confident and kept."""
    if len(y) == 0:
        return {"images": 0}
    pred = probs.argmax(1)
    conf = probs.max(1)
    top3 = np.argsort(-probs, 1)[:, :3]
    pc = per_class(y, pred, classes)
    recalls = [v["recall"] for v in pc.values() if v["recall"] is not None]
    acc_mask = (conf >= tau) & (keep if keep is not None else True)
    return {"images": int(len(y)), "accuracy": round(float(np.mean(pred == y)), 4),
            "macro_recall": round(float(np.mean(recalls)), 4), "classes_present": len(recalls),
            "top3_accuracy": round(float(np.mean([y[i] in top3[i] for i in range(len(y))])), 4),
            "ece": round(ece(probs, y), 4),
            "coverage_at_threshold": round(float(acc_mask.mean()), 4),
            "accepted_accuracy": round(float(np.mean(pred[acc_mask] == y[acc_mask])), 4) if acc_mask.any() else None,
            **({"group_accuracy": round(float(np.mean(group_of(classes, groups)[pred]
                                                       == group_of(classes, groups)[y])), 4)} if groups else {}),
            "per_class": pc}


def _load(run_dir):
    conf = json.loads((run_dir / "config.json").read_text())
    model = build(conf["model"], len(conf["classes"]), pretrained=False,
                  aux={k: len(v) for k, v in (conf.get("aux") or {}).items()})
    model.load_state_dict(torch.load(run_dir / "model.pt", map_location="cpu", weights_only=True))
    return conf, model


def _visible_ids() -> set:
    path = DATA / "review" / "context_visibility.csv"
    return {r["image_id"] for r in read_csv(path) if r["pest_visible"] == "yes"} if path.exists() else set()


def derive(run: str, test_size: int) -> str:
    """A candidate that reuses RUN's weights with another evaluation/inference size (E4). Selected like any run."""
    src = RUNS / run
    dst = RUNS / f"{run}_t{test_size}"
    dst.mkdir(exist_ok=False)
    conf = json.loads((src / "config.json").read_text())
    conf.update(test_size=test_size, derived_from=run)
    (dst / "config.json").write_text(json.dumps(conf, indent=2))
    (dst / "model.pt").symlink_to((src / "model.pt").resolve())
    return dst.name


class _LivePhotos(torch.utils.data.Dataset):
    """Photos exactly as the live service sees them: file bytes → photo.decode → (photo-gate stats, model input).
    Item = (uint8 input, class index, [width, height, blur score]); an undecodable file gets size 0 (→ rejected)."""

    def __init__(self, rows: list[dict], classes: list[str], recipe: dict, gate_stats: bool = True):
        self.paths = [source_path(r, recipe["photo_size"]) for r in rows]
        self.y = [classes.index(r["label"]) for r in rows]
        self.side = recipe["test_size"]
        self.tf = eval_transform(self.side, recipe["resize"])
        self.gate_stats = gate_stats

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, i):
        try:
            img = photo.decode(Path(self.paths[i]).read_bytes())
        except photo.PhotoError:
            return np.zeros((self.side, self.side, 3), np.uint8), self.y[i], np.zeros(3)
        blur = blur_score(img) if self.gate_stats and min(img.size) >= MIN_SIDE else 0.0
        return photo.model_input(img, self.side, self.tf), self.y[i], np.array([*img.size, blur], dtype=np.float64)


def _collate(batch):
    x, y, s = zip(*batch)
    return np.stack(x), np.asarray(y, dtype=np.int64), np.stack(s)


@torch.no_grad()
def _infer(model, rows, classes, recipe, device, gate_stats=True):
    """(logits, labels, L2-normalised features or None, gate stats) with the live service's arithmetic: fp32, logits
    averaged with the horizontal flip, features of the unflipped photo (sv.predict.Predictor)."""
    from .knn import split_model
    ds = _LivePhotos(rows, classes, recipe, gate_stats)
    if not len(ds):
        return np.zeros((0, len(classes))), np.zeros(0, int), None, np.zeros((0, 3))
    dl = torch.utils.data.DataLoader(ds, batch_size=128, shuffle=False, num_workers=10 if len(ds) > 256 else 0,
                                     collate_fn=_collate)
    parts = split_model(model)
    model.eval()
    logits, ys, feats, stats = [], [], [], []
    for x, y, s in dl:
        x = to_device(x, device, getattr(model, "norm", None))
        if parts:
            feat, head = parts
            f = feat(x)
            out = (head(f) + model(torch.flip(x, dims=[3]))) / 2
            feats.append(torch.nn.functional.normalize(f.float(), dim=1).cpu())
        else:
            out = (model(x) + model(torch.flip(x, dims=[3]))) / 2
        logits.append(out.float().cpu())
        ys.append(y)
        stats.append(s)
    return (torch.cat(logits).numpy(), np.concatenate(ys), torch.cat(feats) if feats else None,
            np.concatenate(stats))


def _subset_metrics(probs, y, classes, tau, groups, accepted, mask) -> dict:
    m = split_metrics(probs[mask], y[mask], classes, tau, groups, accepted[mask])
    m.pop("per_class", None)
    return m


def _atomic_torch_save(obj, path: Path) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    torch.save(obj, tmp)
    tmp.replace(path)


def _calibrate_blur(conf: dict, by_split: dict) -> tuple[float, float]:
    """(soft, hard) blur thresholds from a seeded sample of training and validation photos."""
    rng = np.random.default_rng(conf["seed"])
    train_rows = by_split["train"]
    sample = [train_rows[i] for i in rng.choice(len(train_rows), min(BLUR_SAMPLE, len(train_rows)), replace=False)]
    # The photo gate is calibrated on the collected (medium) photos whatever the model reads: the radius-3 blur
    # reference was set at that size, and on 1024 px photos (downscaled to 512 for scoring) it is too mild, which
    # raised the hard limit and rejected 1.3% of valid test photos (found 2026-10-25).
    src = lambda r: ROOT / r["path"]   # noqa: E731
    blur = np.array([blur_score(load_rgb(src(r), side=10_000)) for r in sample])   # as at inference
    blur_thr = round(float(np.percentile(blur, BLUR_PERCENTILE)), 2)
    # Hard limit: sharper than 99% of validation photos blurred with a radius-3 Gaussian is still "too blurry".
    # Between the hard limit and blur_thr a photo is "soft": kept only if the model is confident (sv.photo).
    from PIL import ImageFilter
    vrows = by_split["val"]
    vsample = [vrows[i] for i in rng.choice(len(vrows), min(400, len(vrows)), replace=False)]
    blurred = np.array([blur_score(load_rgb(src(r), side=10_000).filter(ImageFilter.GaussianBlur(3)))
                        for r in vsample])
    blur_hard = round(float(min(np.percentile(blurred, 99), blur_thr)), 2)
    return blur_thr, blur_hard


def evaluate_run(cfg: dict, run: str, out_dir: str | os.PathLike | None = None, device=None,
                 as_deployed: bool = False) -> dict:
    """Evaluate RUN (its config.json + model.pt) and write card, bank, report and predictions to out_dir
    (default: the run's own folder).

    as_deployed=True measures what the live service does with RUN as it is deployed: nothing is re-chosen. The run's
    own model card (temperature, τ, blur and familiarity thresholds) and stored familiarity bank are applied to the
    exact val/test/test_context photos of its published evaluation (its predictions_*.csv), so later manifest
    changes (new photos, a rebuilt train split) cannot move the numbers. Needs out_dir."""
    # Full fp32 (no TF32) so GPU evaluation matches CPU inference, which the /vision service uses.
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    run_dir = RUNS / run
    out = Path(out_dir) if out_dir else run_dir
    out.mkdir(parents=True, exist_ok=True)
    conf, model = _load(run_dir)
    classes, size = conf["classes"], conf["image_size"]
    recipe = recipe_of(conf)
    device = torch.device(device) if device else pick_device()
    model = model.to(device).to(memory_format=torch.channels_last)
    rows = read_csv(MANIFEST)
    if conf.get("commercial_only"):
        rows = [r for r in rows if r["commercial_ok"] == "true"]
    by_split = defaultdict(list)
    unsupported = Counter()
    for r in rows:
        if r["label"] in classes:
            by_split[r["split"]].append(r)
        elif r["split"] in ("test", "test_context"):
            unsupported[r["label"]] += 1
    train_groups = {r["group_id"] for r in rows if r["split"] == "train"}
    groups = cfg.get("groups")
    deployed, missing = None, {}
    if as_deployed:
        if out == run_dir:
            raise ValueError("as_deployed needs out_dir: the run's own reports are the reference")
        deployed = json.loads((run_dir / "model_card.json").read_text())
        for name in ("val", "test", "test_context"):
            ids = {r["image_id"] for r in read_csv(run_dir / f"predictions_{name}.csv")}
            by_split[name] = [r for r in by_split[name] if r["image_id"] in ids]
            missing[name] = len(ids) - len(by_split[name])           # photos no longer in the manifest

    val_logits, val_y, val_f, val_stats = _infer(model, by_split["val"], classes, recipe, device)
    # Familiarity gate (sv.knn): bank = training photos' features, stored and used in fp16 as the live service
    # does; the threshold keeps KNN_KEEP of validation.
    knn_info, bank, fam = None, None, {}
    if val_f is not None and deployed:
        bank = torch.load(run_dir / "knn_bank.pt", map_location="cpu", weights_only=True)    # the live bank
        _atomic_torch_save(bank, out / "knn_bank.pt")
        bank = bank.float().to(device)
        fam["val"] = knn.scores(val_f, bank)
        knn_info = deployed["knn"]
    elif val_f is not None:
        _, _, bank, _ = _infer(model, by_split["train"], classes, recipe, device, gate_stats=False)
        bank = bank.half()
        _atomic_torch_save(bank, out / "knn_bank.pt")
        bank = bank.float().to(device)
        fam["val"] = knn.scores(val_f, bank)
        knn_info = {"k": knn.KNN_K, "keep": knn.KNN_KEEP, "threshold": round(knn.threshold(fam["val"]), 4)}
    if deployed:
        t, tau = deployed["temperature"], deployed["threshold"]
        val_probs = softmax(val_logits / t)
        keep = val_probs.max(1) >= tau
        thr = {"threshold": tau, "from_deployed_card": True, "val_coverage": round(float(keep.mean()), 4),
               "val_accepted_accuracy": round(float((val_probs.argmax(1) == val_y)[keep].mean()), 4)}
    else:
        t = round(fit_temperature(val_logits, val_y), 4)             # the card's value, as the service applies it
        val_probs = softmax(val_logits / t)
        thr = choose_threshold(val_probs, val_y, TARGET_ACCEPTED_ACCURACY)
        tau = thr["threshold"]

    if deployed:
        blur_thr, blur_hard = deployed["blur_threshold"], deployed.get("blur_hard_threshold", deployed["blur_threshold"])
    else:
        blur_thr, blur_hard = _calibrate_blur(conf, by_split)
    gate_card = {"min_side": MIN_SIDE, "blur_threshold": blur_thr, "blur_hard_threshold": blur_hard}

    def live(probs, stats, fam_):
        """The service's answer per photo (sv.photo.outcome) and the share of each kind."""
        conf_ = probs.max(1)
        res = []
        for k in range(len(probs)):
            w, h, b = stats[k]
            reason, soft = photo.gate_from_stats((int(w), int(h)), b, gate_card)
            res.append(photo.outcome(reason, soft, float(conf_[k]), tau,
                                     None if fam_ is None else float(fam_[k]),
                                     knn_info["threshold"] if knn_info else None))
        return np.array(res)

    report = {"run": run, "model": conf["model"], "evaluated": datetime.now().isoformat(), "classes": classes,
              "live_equivalent": True, "as_deployed": as_deployed, "photos_no_longer_in_manifest": missing,
              "temperature": t, "threshold": thr,
              "target_accepted_accuracy": TARGET_ACCEPTED_ACCURACY, "blur_threshold": blur_thr,
              "blur_hard_threshold": blur_hard,
              "knn": knn_info, "test_labels_not_in_model": dict(unsupported)}
    splits = {"val": (val_logits, val_y, val_f, val_stats)}
    for name in ("test", "test_context"):
        splits[name] = _infer(model, by_split[name], classes, recipe, device)
    for name, (logits, y, f, stats) in splits.items():
        probs = softmax(logits / t)
        if knn_info and f is not None and name not in fam:
            fam[name] = knn.scores(f, bank)
        outcome = live(probs, stats, fam.get(name))
        accepted = outcome == "accepted"
        m = split_metrics(probs, y, classes, tau, groups, accepted)
        if name == "val":
            m["ece_before_calibration"] = round(ece(softmax(logits), y), 4)
        report[name] = m
        if not len(y):
            continue
        pred, conf_ = probs.argmax(1), probs.max(1)
        if name in fam:
            m["familiar_share"] = round(float(np.mean(fam[name] >= knn_info["threshold"])), 4)
        # What the live service answers, per photo kind (the photo gate includes "soft and not confident/familiar").
        correct = pred == y
        m["live"] = {k: round(float(np.mean(outcome == k)), 4) for k in ("accepted", "abstained", "rejected")} | {
            "accepted_accuracy": round(float(correct[accepted].mean()), 4) if accepted.any() else None,
            "accepted_and_correct_macro_recall": round(float(np.mean(
                [np.mean(accepted[y == i] & correct[y == i]) for i in range(len(classes)) if (y == i).any()])), 4)}
        m["photo_gate_rejection_rate"] = m["live"]["rejected"]
        split_rows = by_split[name]
        if name != "val":
            # Label certainty (PLAN #13): research-grade = iNaturalist community agreement; needs_id = the
            # photographer's ID (+ our visual review for test_context); dataset = the Kaggle disease set.
            status = np.array([r["label_status"] for r in split_rows])
            m["by_label_status"] = {s: _subset_metrics(probs, y, classes, tau, groups, accepted, status == s)
                                    for s in sorted(set(status))}
            # Photographer overlap: held-out photos whose group (observer) also has training photos. Splits never
            # move, so they are reported and a score without them is shown.
            overlap = np.array([r["group_id"] in train_groups for r in split_rows])
            m["observer_overlap"] = {"images": int(overlap.sum()),
                                     "image_ids": [r["image_id"] for r, o in zip(split_rows, overlap) if o][:50]}
            if overlap.any():
                m["without_observer_overlap"] = _subset_metrics(probs, y, classes, tau, groups, accepted, ~overlap)
        if name == "test_context":
            # Only photos where the reviewer could see the pest itself (data/review/context_visibility.csv).
            vis = _visible_ids()
            mask = np.array([r["image_id"] in vis for r in split_rows])
            if mask.any():
                report["test_context_visible"] = split_metrics(probs[mask], y[mask], classes, tau, groups,
                                                               accepted[mask]) | {"images": int(mask.sum())}
        if name == "test":
            stages, tiers, sources = defaultdict(list), defaultdict(list), defaultdict(list)
            for r, ok in zip(split_rows, correct):
                stages[r.get("life_stage") or "unknown"].append(ok)
                tiers[r["taxon_tier"]].append(ok)
                sources[r["source"]].append(ok)
            m["accuracy_by_life_stage"] = {k: {"images": len(v), "accuracy": round(float(np.mean(v)), 4)}
                                           for k, v in sorted(stages.items())}
            m["accuracy_by_taxon_tier"] = {k: round(float(np.mean(v)), 4) for k, v in tiers.items()}
            m["accuracy_by_source"] = {k: {"images": len(v), "accuracy": round(float(np.mean(v)), 4)}
                                       for k, v in sources.items()}
            cm = np.zeros((len(classes), len(classes)), int)
            for a, b in zip(y, pred):
                cm[a, b] += 1
            write_csv(out / "confusion_test.csv",
                      [{"true\\pred": c, **{classes[j]: int(cm[i, j]) for j in range(len(classes))}}
                       for i, c in enumerate(classes)], ["true\\pred"] + classes)
        fams = fam.get(name)
        write_csv(out / f"predictions_{name}.csv",
                  [{"image_id": r["image_id"], "label": r["label"], "predicted": classes[p],
                    "confidence": round(float(c), 4),
                    "familiarity": "" if fams is None else round(float(fams[k]), 4), "outcome": o,
                    "label_status": r["label_status"], "taxon": r["taxon"], "taxon_tier": r["taxon_tier"],
                    "source": r["source"]}
                   for k, (r, p, c, o) in enumerate(zip(split_rows, pred, conf_, outcome))],
                  ["image_id", "label", "predicted", "confidence", "familiarity", "outcome", "label_status",
                   "taxon", "taxon_tier", "source"])
    write_text_atomic(out / "report.json", json.dumps(report, indent=2))
    write_text_atomic(out / "report.md", _markdown(report))
    card = {"run": run, "model": conf["model"], "classes": classes, "image_size": size, **recipe,
            "aux": conf.get("aux") or {},
            "healthy_label": "strawberry_healthy", "out_of_scope_label": cfg["kaggle_afzaal"]["label"],
            "other_label": "strawberry_other_invertebrate",
            "groups": {g: [c for c in m if c in classes] for g, m in (groups or {}).items()
                       if not g.startswith("_")},
            "temperature": t, "threshold": tau, "knn": knn_info,
            "blur_threshold": blur_thr, "blur_hard_threshold": blur_hard,
            "min_side": MIN_SIDE,
            "test_macro_recall": report["test"].get("macro_recall"), "created": report["evaluated"]}
    write_text_atomic(out / "model_card.json", json.dumps(card, indent=2))     # last: the card makes the rest live
    return {k: report[k] for k in ("run", "temperature", "threshold", "blur_threshold")} | {
        "val_macro_recall": report["val"]["macro_recall"], "test_macro_recall": report["test"].get("macro_recall"),
        "test_accuracy": report["test"].get("accuracy"),
        "test_context_accuracy": report["test_context"].get("accuracy"),
        "test_context_visible_accuracy": (report.get("test_context_visible") or {}).get("accuracy")}


def _markdown(r: dict) -> str:
    lines = [f"# Evaluation — `{r['run']}` ({r['model']})", "",
             f"Evaluated {r['evaluated']}. Calibration and thresholds were chosen on **validation** only."
             + (" Live-equivalent: photos decoded and gated as the /vision service does, fp16 familiarity bank, "
                "the card's rounded values." if r.get("live_equivalent") else ""), "",
             f"- Temperature: {r['temperature']} (val ECE {r['val']['ece_before_calibration']} → {r['val']['ece']})",
             f"- Abstention threshold τ = {r['threshold']['threshold']}: validation coverage "
             f"{r['threshold']['val_coverage']}, accepted accuracy {r['threshold']['val_accepted_accuracy']} "
             f"(target {r['target_accepted_accuracy']})",
             f"- Blur thresholds (Laplacian variance): soft below {r['blur_threshold']}, rejected below "
             f"{r.get('blur_hard_threshold')}",
             f"- Familiarity gate: {r.get('knn')}", "",
             "| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |",
             "|---|---|---|---|---|---|---|---|---|"]
    for s in ("val", "test", "test_context", "test_context_visible"):
        m = r.get(s) or {}
        if m.get("images"):
            lines.append(f"| {s} | {m['images']} | {m['accuracy']} | {m['macro_recall']} | {m['top3_accuracy']} | "
                         f"{m.get('group_accuracy')} | {m['ece']} | {m['coverage_at_threshold']} | {m['accepted_accuracy']} |")
    lines += ["", "Coverage at τ = the share the live service answers with a label (photo gate passed, confidence ≥ τ, "
                  "familiar).", "", "## What the live service answers", "",
              "| split | accepted | abstained (→ expert) | rejected (retake) | accuracy of accepted | accepted-and-correct macro recall |",
              "|---|---|---|---|---|---|"]
    for s in ("val", "test", "test_context"):
        lv = (r.get(s) or {}).get("live")
        if lv:
            lines.append(f"| {s} | {lv['accepted']} | {lv['abstained']} | {lv['rejected']} | {lv['accepted_accuracy']} | "
                         f"{lv['accepted_and_correct_macro_recall']} |")
    for s in ("test", "test_context"):
        m = r[s]
        if not m.get("by_label_status"):
            continue
        lines += ["", f"## {s} by label certainty and photographer overlap", "",
                  "| subset | images | accuracy | macro recall | coverage at τ | accuracy of accepted |", "|---|---|---|---|---|---|"]
        rows = [(f"label_status = {k}", v) for k, v in m["by_label_status"].items()]
        if m.get("without_observer_overlap"):
            rows.append((f"without the {m['observer_overlap']['images']} photos whose photographer has training photos",
                         m["without_observer_overlap"]))
        for k, v in rows:
            lines.append(f"| {k} | {v['images']} | {v.get('accuracy')} | {v.get('macro_recall')} | "
                         f"{v.get('coverage_at_threshold')} | {v.get('accepted_accuracy')} |")
    for s in ("test", "test_context"):
        m = r[s]
        if not m.get("images"):
            continue
        lines += ["", f"## Per class — {s}", "", "| class | support | recall | precision | F1 |", "|---|---|---|---|---|"]
        for c, v in m["per_class"].items():
            if v["support"] or s == "test":
                lines.append(f"| {c} | {v['support']} | {v['recall']} | {v['precision']} | {v['f1']} |")
    gate = {s: r[s].get("photo_gate_rejection_rate") for s in ("test", "test_context") if r[s].get("images")}
    lines += ["", f"Photo gate (too small / too blurry / soft and not confident or not familiar) rejects these shares "
                  f"of valid held-out photos: {gate}"]
    if r["test"].get("accuracy_by_taxon_tier"):
        lines += ["", f"Test accuracy by taxon tier: {r['test']['accuracy_by_taxon_tier']}"]
    if r["test"].get("accuracy_by_life_stage"):
        lines += ["", f"Test accuracy by life stage (iNaturalist annotation): {r['test']['accuracy_by_life_stage']}"]
    if r.get("test_context_visible"):
        lines += ["", "`test_context_visible` = test_context photos where the reviewer could see the pest itself "
                      "(data/review/context_visibility.csv)."]
    if r["test"].get("accuracy_by_source"):
        lines += ["", f"Test accuracy by source: {r['test']['accuracy_by_source']}"]
    if r["test_labels_not_in_model"]:
        lines += ["", f"Test images whose label the model does not have (too few training images): "
                      f"{r['test_labels_not_in_model']}"]
    return "\n".join(lines) + "\n"


def compare(runs: list[str]) -> list[dict]:
    out = []
    for run in runs:
        r = json.loads((RUNS / run / "report.json").read_text())
        out.append({"run": run, "model": r["model"], "val_macro_recall": r["val"]["macro_recall"],
                    "test_macro_recall": r["test"].get("macro_recall"), "test_accuracy": r["test"].get("accuracy"),
                    "test_coverage_at_threshold": r["test"].get("coverage_at_threshold"),
                    "test_accepted_accuracy": r["test"].get("accepted_accuracy"),
                    "test_context_accuracy": r["test_context"].get("accuracy"),
                    "test_context_macro_recall": r["test_context"].get("macro_recall"),
                    "test_context_visible_accuracy": (r.get("test_context_visible") or {}).get("accuracy")})
    return out


def promote(run: str) -> dict:
    target = RUNS / run
    if not (target / "model_card.json").exists():
        raise FileNotFoundError("evaluate the run before promoting it")
    link = RUNS / "production"
    tmp = RUNS / ".production.tmp"
    if tmp.is_symlink() or tmp.exists():
        tmp.unlink()
    os.symlink(run, tmp)
    os.replace(tmp, link)
    return {"production": run}
