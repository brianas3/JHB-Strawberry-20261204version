"""Multi-crop fallback (experiment, 2026-10-25): look again at parts of a photo the model was unsure about.

The model sees the whole photo shrunk to 224 px, so a 15 px aphid on a full leaf becomes 2–3 px. When the
whole-photo result is unsure (abstained, unfamiliar, or "healthy"/"not an invertebrate" with low confidence),
square crops of several sizes are classified too. A crop *counts* when it is familiar (kNN gate), confident
and names a pest class; the fallback answers only when at least `min_agree` overlapping crops name the same
pest and no counted crop names another. Otherwise the whole-photo result stands. Photos the model is already
sure about never reach this code, so they cannot change.

Training used RandomResizedCrop down to 35% of the area, so crops of roughly 35–100% of the short side's
square are inside what the model has seen; smaller crops are tested but expected to be less reliable.

    python -m sv multicrop RUN collect        # every photo + every crop through the model once (GPU) → cache
    python -m sv multicrop RUN select         # rule search on validation only → selection.json
    python -m sv multicrop RUN report         # the chosen rule on test, test_context and unsupported photos, once
    python -m sv multicrop RUN apply          # copy the rule into the run's model card (the predictor uses it)

The rule is chosen on validation only: highest accepted-and-correct macro recall, with accepted accuracy ≥ 95%
overall and on the rescued photos; differences under 0.003 are ties and the cheaper rule (fewer crops) wins.
It is applied only if, on unsupported photos, neither the confident rate nor the rate of confident pest labels
rises (the retrain gate's rule, tolerance 0).
"""
from __future__ import annotations

import itertools
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from .. import knn, photo
from ..common import MANIFEST, OTHER_LABEL, ROOT, RUNS, read_csv, write_text_atomic
from ..data import eval_transform, recipe_of, source_path, to_device
from ..evaluate import TARGET_ACCEPTED_ACCURACY, softmax
from ..photo import load_rgb_from

SCALES = (0.4, 0.5, 0.6, 0.7)
TIE = 0.003


def crop_boxes(w: int, h: int, frac: float) -> list[tuple[int, int, int, int]]:
    """Square crops with side frac × short side, overlapping by half a crop, covering the whole photo."""
    s = max(1, round(frac * min(w, h)))

    def starts(length):
        n = math.ceil((length - s) / (s / 2)) + 1 if length > s else 1
        return sorted({round(v) for v in np.linspace(0, length - s, n)})
    return [(x, y, x + s, y + s) for y in starts(h) for x in starts(w)]


def crop_inputs(img: Image.Image, scales, tf, side: int):
    """uint8 model inputs of every crop (N×H×W×3), boxes as fractions of the photo, and each crop's scale."""
    w, h = img.size
    arrays, boxes, sc = [], [], []
    for f in scales:
        for b in crop_boxes(w, h, f):
            arrays.append(np.asarray(tf(load_rgb_from(img.crop(b), side)), dtype=np.uint8))
            boxes.append((b[0] / w, b[1] / h, b[2] / w, b[3] / h))
            sc.append(f)
    return np.stack(arrays), np.array(boxes, dtype=np.float32), np.array(sc, dtype=np.float32)


@torch.no_grad()
def score(model, parts, x: torch.Tensor, temperature: float, bank: torch.Tensor | None):
    """Calibrated probabilities (image + flip, as at inference) and familiarity of each row of x."""
    if parts:
        feat, head = parts
        f = feat(x)
        logits = (head(f) + model(torch.flip(x, dims=[3]))) / 2
        fam = knn.scores(torch.nn.functional.normalize(f.float(), dim=1).cpu(), bank) if bank is not None else None
    else:
        logits, fam = (model(x) + model(torch.flip(x, dims=[3]))) / 2, None
    return softmax(logits.float().cpu().numpy() / temperature), fam


def non_pest(card: dict) -> set[str]:
    return {card.get("healthy_label", "strawberry_healthy"),
            card.get("out_of_scope_label", "strawberry_not_invertebrate"), card.get("other_label", OTHER_LABEL)}


def triggered(label: str, conf: float, abstain: bool, rule: dict, card: dict) -> bool:
    """Is the whole-photo result unsure enough to look at crops?"""
    if abstain:
        return True
    trig = rule.get("trigger_conf")
    return trig is not None and label in rule.get("trigger_labels", ()) and conf < trig


def aggregate(labels: list[str], confs, fams, boxes, rule: dict, card: dict) -> dict | None:
    """The fallback's answer from the crops, or None (keep the whole-photo result)."""
    skip = non_pest(card)
    counted = [i for i, (lab, c, f) in enumerate(zip(labels, confs, fams))
               if lab not in skip and c >= rule["crop_conf"] and (f is None or f >= rule["crop_familiarity"])]
    names = {labels[i] for i in counted}
    if len(names) != 1 or len(counted) < rule["min_agree"]:
        return None
    best = max(counted, key=lambda i: confs[i])
    b = np.asarray([boxes[i] for i in counted])
    return {"label": labels[best], "confidence": float(confs[best]), "votes": len(counted), "best": best,
            "box": [round(float(b[:, 0].min()), 3), round(float(b[:, 1].min()), 3),
                    round(float(b[:, 2].max()), 3), round(float(b[:, 3].max()), 3)]}


# ---------------------------------------------------------------- evaluation (cache, selection, report)
def _out_dir(run: str):
    d = RUNS / run / "multicrop"
    d.mkdir(exist_ok=True)
    return d


def _sets(cfg: dict, card: dict) -> dict[str, list[dict]]:
    classes = card["classes"]
    rows = read_csv(MANIFEST)
    recipe = recipe_of(card)
    out = {name: [{"id": r["image_id"], "path": str(source_path(r, recipe["photo_size"])), "label": r["label"]}
                  for r in rows if r["split"] == name and r["label"] in classes]
           for name in ("val", "test", "test_context")}
    from ..ood import _sets as ood_sets
    for name, paths in ood_sets(cfg).items():
        ps = [p if str(p).startswith("/") else str(ROOT / p) for p in paths]
        out["ood_" + name] = [{"id": p.rsplit("/", 1)[-1], "path": p, "label": "unsupported"}
                              for p in ps if (ROOT / p).exists()]
    return out


class _Photos(torch.utils.data.Dataset):
    def __init__(self, rows, card, scales=SCALES):
        self.rows, self.card, self.scales = rows, card, scales
        self.side = recipe_of(card)["test_size"]
        self.tf = eval_transform(self.side, recipe_of(card)["resize"])

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        img = photo.decode(Path(self.rows[i]["path"]).read_bytes())         # as the live service decodes
        reason, soft = photo.photo_gate(img, self.card)
        gate = "reject" if reason else "soft" if soft else "ok"
        whole = photo.model_input(img, self.side, self.tf)
        crops, boxes, scales = crop_inputs(img, self.scales, self.tf, self.side)
        return whole, crops, boxes, scales, gate


def _collate(batch):
    return batch


def collect(cfg: dict, run: str, gpu: int | None = None, only: list[str] | None = None) -> dict:
    """Every photo and every crop of every set through the model once, as inference does (fp32, no TF32)."""
    from ..predict import Predictor
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    device = f"cuda:{gpu}" if gpu is not None else None
    pred = Predictor(run, device=device)
    model, parts, card = pred.model, pred.parts, pred.card
    bank = pred.bank.to(pred.device) if pred.bank is not None else None
    out = {}
    for name, rows in _sets(cfg, card).items():
        if only and name not in only:
            continue
        dl = torch.utils.data.DataLoader(_Photos(rows, card), batch_size=8, num_workers=10, collate_fn=_collate)
        rec = {"whole_p": [], "whole_fam": [], "gate": [], "n": [], "crop_p": [], "crop_fam": [], "box": [], "scale": []}
        for batch in dl:
            whole = np.stack([b[0] for b in batch])
            crops = np.concatenate([b[1] for b in batch])
            p, fam = score(model, parts, to_device(whole, pred.device, model.norm), card["temperature"], bank)
            cps, cfs = [], []
            for i in range(0, len(crops), 128):
                cp, cf = score(model, parts, to_device(crops[i:i + 128], pred.device, model.norm), card["temperature"], bank)
                cps.append(cp)
                cfs.append(cf if cf is not None else np.full(len(cp), np.nan))
            rec["whole_p"].append(p.astype(np.float16))
            rec["whole_fam"].append(fam if fam is not None else np.full(len(p), np.nan))
            rec["crop_p"].append(np.concatenate(cps).astype(np.float16))
            rec["crop_fam"].append(np.concatenate(cfs))
            for b in batch:
                rec["gate"].append(b[4])
                rec["n"].append(len(b[1]))
                rec["box"].append(b[2])
                rec["scale"].append(b[3])
        np.savez_compressed(
            _out_dir(run) / f"cache_{name}.npz", ids=np.array([r["id"] for r in rows]),
            labels=np.array([r["label"] for r in rows]), gate=np.array(rec["gate"]), n=np.array(rec["n"]),
            whole_p=np.concatenate(rec["whole_p"]), whole_fam=np.concatenate(rec["whole_fam"]),
            crop_p=np.concatenate(rec["crop_p"]), crop_fam=np.concatenate(rec["crop_fam"]),
            box=np.concatenate(rec["box"]), scale=np.concatenate(rec["scale"]))
        out[name] = {"photos": len(rows), "crops": int(sum(rec["n"]))}
        print(name, out[name], flush=True)
    return out


FEATURE_SCALES = (0.5, 0.6, 0.7)


@torch.no_grad()
def collect_features(cfg: dict, run: str, gpu: int | None = None, only: list[str] | None = None,
                     train_photos: int = 3000) -> dict:
    """Like `collect`, for the crop-level rejector experiment (`sv.croprej`): also stores every crop's L2-normalised
    feature vector (float16), for crop scales 0.5–0.7 only. Adds `train_sample` (a seeded random sample of training
    photos) for the crop familiarity bank. → cache_feat_<set>.npz"""
    from ..predict import Predictor
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    pred = Predictor(run, device=f"cuda:{gpu}" if gpu is not None else None)
    model, card = pred.model, pred.card
    feat, head = pred.parts
    bank = pred.bank.to(pred.device)
    sets = _sets(cfg, card)
    train = [{"id": r["image_id"], "path": str(source_path(r, recipe_of(card)["photo_size"])), "label": r["label"]}
             for r in read_csv(MANIFEST) if r["split"] == "train" and r["label"] in card["classes"]]
    rng = np.random.default_rng(20261025)
    sets = {"train_sample": [train[i] for i in sorted(rng.choice(len(train), min(train_photos, len(train)), replace=False))]} | sets

    def run_batch(x):
        f = feat(x)
        logits = (head(f) + model(torch.flip(x, dims=[3]))) / 2
        fn = torch.nn.functional.normalize(f.float(), dim=1)
        return (softmax(logits.float().cpu().numpy() / card["temperature"]), knn.scores(fn.cpu(), bank),
                fn.cpu().numpy().astype(np.float16))

    out = {}
    for name, rows in sets.items():
        if only and name not in only:
            continue
        dl = torch.utils.data.DataLoader(_Photos(rows, card, FEATURE_SCALES), batch_size=8, num_workers=10,
                                         collate_fn=_collate)
        rec = defaultdict(list)
        for batch in dl:
            p, fam, _ = run_batch(to_device(np.stack([b[0] for b in batch]), pred.device, model.norm))
            rec["whole_p"].append(p.astype(np.float16))
            rec["whole_fam"].append(fam)
            crops = np.concatenate([b[1] for b in batch])
            for i in range(0, len(crops), 128):
                cp, cf, cfeat = run_batch(to_device(crops[i:i + 128], pred.device, model.norm))
                rec["crop_p"].append(cp.astype(np.float16))
                rec["crop_fam"].append(cf)
                rec["crop_feat"].append(cfeat)
            for b in batch:
                rec["gate"].append(b[4])
                rec["n"].append(len(b[1]))
                rec["box"].append(b[2])
                rec["scale"].append(b[3])
        np.savez(_out_dir(run) / f"cache_feat_{name}.npz", ids=np.array([r["id"] for r in rows]),
                 labels=np.array([r["label"] for r in rows]), gate=np.array(rec["gate"]), n=np.array(rec["n"]),
                 **{k: np.concatenate(rec[k]) for k in ("whole_p", "whole_fam", "crop_p", "crop_fam", "crop_feat",
                                                        "box", "scale")})
        out[name] = {"photos": len(rows), "crops": int(sum(rec["n"]))}
        print(name, out[name], flush=True)
    return out


def _load(run: str, name: str) -> dict:
    z = np.load(_out_dir(run) / f"cache_{name}.npz")
    d = {k: z[k] for k in z.files}
    d["start"] = np.concatenate([[0], np.cumsum(d["n"])[:-1]])
    return d


def decide(d: dict, card: dict, rule: dict | None, crop_ok: np.ndarray | None = None) -> dict:
    """Final decision per photo, as Predictor.predict_image makes it, with or without the fallback rule.
    Vectorised form of `triggered` + `aggregate` (tests check that both agree). Arrays: accepted, label (class
    index, -1 = none), rescued, whole_label, whole_accepted. crop_ok: an extra per-crop rejector (sv.croprej)."""
    classes, tau, knn_thr = card["classes"], card["threshold"], (card.get("knn") or {}).get("threshold")
    p = d["whole_p"].astype(np.float32)
    whole_label, conf = p.argmax(1), p.max(1)
    fam = d["whole_fam"]
    abstain = conf < tau
    if knn_thr is not None:
        abstain |= ~np.isnan(fam) & (fam < knn_thr)
    gate = d["gate"]
    accepted = ~abstain & (gate != "reject")
    label = np.where(gate == "reject", -1, whole_label)
    rescued = np.zeros(len(label), bool)
    if rule:
        trig = abstain.copy()
        if rule.get("trigger_conf") is not None:
            tl = np.isin(whole_label, [classes.index(c) for c in rule.get("trigger_labels", ())])
            trig |= tl & (conf < rule["trigger_conf"])
        trig &= gate == "ok"
        cl = d["crop_p"].argmax(1)
        cc = d["crop_p"].max(1).astype(np.float32)
        cf = d["crop_fam"]
        skip = [classes.index(c) for c in non_pest(card) if c in classes]
        m = (_in_scales(d["scale"], rule["scales"]) & ~np.isin(cl, skip) & (cc >= rule["crop_conf"])
             & (np.isnan(cf) | (cf >= rule["crop_familiarity"])))
        if crop_ok is not None:
            m &= crop_ok
        start = d["start"]
        count = np.add.reduceat(m.astype(np.int32), start)
        lo = np.minimum.reduceat(np.where(m, cl, 10_000), start)
        hi = np.maximum.reduceat(np.where(m, cl, -1), start)
        rescued = trig & (count >= rule["min_agree"]) & (count > 0) & (lo == hi)
        accepted = accepted | rescued
        label = np.where(rescued, lo, label)
    soft_no = (gate == "soft") & ~accepted
    label = np.where(soft_no, -1, label)
    return {"accepted": accepted, "label": label, "rescued": rescued, "whole_label": whole_label,
            "whole_accepted": ~abstain & (gate != "reject")}


def metrics(d: dict, dec: dict, card: dict) -> dict:
    classes = card["classes"]
    y = np.array([classes.index(c) if c in classes else -2 for c in d["labels"]])
    acc, resc = dec["accepted"], dec["rescued"]
    good = acc & (dec["label"] == y)
    pests = {classes.index(c) for c in set(classes) - non_pest(card)}
    per = {c: float(good[y == c].mean()) for c in np.unique(y)}
    pest_per = [v for c, v in per.items() if c in pests]
    return {"photos": int(len(y)), "coverage": round(float(acc.mean()), 4),
            "accepted_accuracy": round(float(good[acc].mean()), 4) if acc.any() else None,
            "accepted_correct_macro_recall": round(float(np.mean(list(per.values()))), 4),
            "accepted_correct_pest_macro_recall": round(float(np.mean(pest_per)), 4) if pest_per else None,
            "rescued": int(resc.sum()), "rescued_correct": int((resc & (dec["label"] == y)).sum()),
            "rescued_from_confident": int((resc & dec["whole_accepted"]).sum())}


def ood_metrics(d: dict, dec: dict, card: dict) -> dict:
    classes = card["classes"]
    advice = [classes.index(c) for c in set(classes) - non_pest(card) - {"strawberry_whiteflies"}]
    n = max(len(dec["accepted"]), 1)
    return {"photos": int(len(dec["accepted"])), "confident_rate": round(float(dec["accepted"].sum() / n), 4),
            "confident_pest_rate": round(float((dec["accepted"] & np.isin(dec["label"], advice)).sum() / n), 4),
            "rescued": int(dec["rescued"].sum())}


def _in_scales(scale: np.ndarray, scales) -> np.ndarray:
    """Scales are stored as float32 (0.6 → 0.6000000238), so compare with a tolerance, never with ==."""
    return (np.abs(scale.astype(np.float64)[:, None] - np.asarray(scales, dtype=np.float64)[None, :]) < 1e-3).any(1)


def _crops_per_photo(d: dict, scales) -> float:
    keep = _in_scales(d["scale"], scales)
    return round(float(keep.sum() / len(d["n"])), 1)


def candidates(card: dict):
    np_labels = [card.get("healthy_label", "strawberry_healthy"), card.get("out_of_scope_label", "strawberry_not_invertebrate")]
    scale_sets = [(0.4,), (0.5,), (0.6,), (0.7,), (0.5, 0.7), (0.4, 0.6), (0.6, 0.7), (0.5, 0.6, 0.7), SCALES]
    triggers = [(None, ()), (0.6, tuple(np_labels)), (0.9, tuple(np_labels)), (1.01, tuple(np_labels)),
                (0.9, tuple(np_labels) + (card.get("other_label", OTHER_LABEL),))]
    tau = card["threshold"]
    knn_thr = (card.get("knn") or {}).get("threshold", 0.0)
    for sc, (tc, tl), cc, cf, k in itertools.product(scale_sets, triggers, sorted({round(tau, 4), 0.5, 0.7, 0.9}),
                                                     sorted({round(knn_thr, 4), 0.65, 0.6}), (1, 2, 3)):
        yield {"scales": [round(s, 2) for s in sc], "trigger_conf": tc, "trigger_labels": list(tl),
               "crop_conf": cc, "crop_familiarity": cf, "min_agree": k}


def select(cfg: dict, run: str) -> dict:
    card = json.loads((RUNS / run / "model_card.json").read_text())
    val = _load(run, "val")
    base = metrics(val, decide(val, card, None), card)
    rows = []
    for rule in candidates(card):
        m = metrics(val, decide(val, card, rule), card)
        prec = m["rescued_correct"] / m["rescued"] if m["rescued"] else None
        ok = (m["accepted_accuracy"] or 0) >= TARGET_ACCEPTED_ACCURACY and (prec is None or prec >= TARGET_ACCEPTED_ACCURACY)
        rows.append({"rule": rule, "val": m, "rescued_precision": None if prec is None else round(prec, 4),
                     "meets_target": ok, "crops_per_photo": _crops_per_photo(val, rule["scales"])})
    ok = [r for r in rows if r["meets_target"] and r["val"]["rescued"] > 0]
    best = None
    if ok:
        top = max(r["val"]["accepted_correct_macro_recall"] for r in ok)
        ties = [r for r in ok if top - r["val"]["accepted_correct_macro_recall"] < TIE]
        # Tie → cheaper (fewer crops), then stricter (more agreeing crops, higher crop confidence), then narrower trigger.
        best = min(ties, key=lambda r: (r["crops_per_photo"], -r["rule"]["min_agree"], -r["rule"]["crop_conf"],
                                         -r["rule"]["crop_familiarity"], r["rule"]["trigger_conf"] or 0))
    # Two experimental rules, reported but never applied unless they are `best`: the plan's looser criterion
    # (accepted accuracy ≥ 95% overall only) and the most precise rule with at least 20 rescues on validation.
    loose = [r for r in rows if (r["val"]["accepted_accuracy"] or 0) >= TARGET_ACCEPTED_ACCURACY and r["val"]["rescued"] > 0]
    plan = None
    if loose:
        top = max(r["val"]["accepted_correct_macro_recall"] for r in loose)
        plan = min([r for r in loose if top - r["val"]["accepted_correct_macro_recall"] < TIE],
                   key=lambda r: (r["crops_per_photo"], -r["rule"]["min_agree"], -r["rule"]["crop_conf"]))
    many = [r for r in rows if r["val"]["rescued"] >= 20]
    precise = max(many, key=lambda r: (r["rescued_precision"], r["val"]["rescued"], -r["crops_per_photo"])) if many else None
    out = {"run": run, "selected_on": "val", "created": datetime.now().isoformat(timespec="seconds"),
           "baseline_val": base, "candidates": len(rows), "meeting_target": len(ok), "best": best,
           "experimental": {"plan_criterion_overall_95": plan, "most_precise_rescues": precise},
           "top10": sorted(ok, key=lambda r: -r["val"]["accepted_correct_macro_recall"])[:10]}
    (_out_dir(run) / "selection.json").write_text(json.dumps(out, indent=2))
    (_out_dir(run) / "all_candidates_val.json").write_text(json.dumps(rows))
    return {k: out[k] for k in ("baseline_val", "candidates", "meeting_target", "best", "experimental")}


def report(cfg: dict, run: str) -> dict:
    """The selected rule (and the experimental ones) on every held-out set, once. Writes report_<date>.{json,md};
    never overwrites. Only `selected` can be applied, and only if its unsupported-photo gate passes."""
    card = json.loads((RUNS / run / "model_card.json").read_text())
    sel = json.loads((_out_dir(run) / "selection.json").read_text())
    rules = {"selected": sel["best"]} | (sel.get("experimental") or {})
    names = [n for n in ("val", "test", "test_context", "ood_A_unsupported_pest_cyclamen_broad_mite",
                         "ood_B_off_topic_reed_gall_mite", "ood_C_lookalike_non_target_caterpillars")
             if (_out_dir(run) / f"cache_{n}.npz").exists()]
    data = {n: _load(run, n) for n in names}
    ood = [n for n in names if n.startswith("ood_")]

    def tot(m, key):                     # photos over all unsupported sets
        return sum(m[n][key] * m[n]["photos"] for n in ood)
    res = {"run": run, "baseline": {n: (ood_metrics if n.startswith("ood_") else metrics)(d, decide(d, card, None), card)
                                    for n, d in data.items()}, "rules": {}}
    for key, cand in rules.items():
        if not cand:
            res["rules"][key] = None
            continue
        rule = cand["rule"]
        r = {"rule": rule, "val_rescued_precision": cand["rescued_precision"], "sets": {}}
        for n, d in data.items():
            dec = decide(d, card, rule)
            r["sets"][n] = (ood_metrics if n.startswith("ood_") else metrics)(d, dec, card) | {
                "crops_per_photo": _crops_per_photo(d, rule["scales"])}
            if not n.startswith("ood_"):
                cls = card["classes"]
                r["sets"][n]["rescued_examples"] = [
                    {"id": str(d["ids"][k]), "true": str(d["labels"][k]), "whole": cls[dec["whole_label"][k]],
                     "rescued_as": cls[dec["label"][k]]} for k in np.flatnonzero(dec["rescued"])[:40]]
        r["ood_gate"] = {"confident_before": tot(res["baseline"], "confident_rate"), "confident_after": tot(r["sets"], "confident_rate"),
                         "pest_before": tot(res["baseline"], "confident_pest_rate"), "pest_after": tot(r["sets"], "confident_pest_rate")}
        r["ood_gate"] = {k: round(v) for k, v in r["ood_gate"].items()}
        r["ood_gate"]["passes"] = (r["ood_gate"]["confident_after"] <= r["ood_gate"]["confident_before"]
                                   and r["ood_gate"]["pest_after"] <= r["ood_gate"]["pest_before"])
        res["rules"][key] = r
    stem = f"report_{datetime.now():%Y-%m-%d}"
    if (_out_dir(run) / f"{stem}.json").exists():
        stem = f"report_{datetime.now():%Y-%m-%d_%H%M%S}"
    (_out_dir(run) / f"{stem}.json").write_text(json.dumps(res, indent=2))
    (_out_dir(run) / f"{stem}.md").write_text(_markdown(res, sel))
    return {"report": str((_out_dir(run) / f"{stem}.md").relative_to(ROOT)),
            "ood_gates": {k: (v or {}).get("ood_gate") for k, v in res["rules"].items()}}


def _markdown(res: dict, sel: dict) -> str:
    lines = [f"# Multi-crop fallback — `{res['run']}`", "",
             f"Rule search on validation: {sel['candidates']} candidates; {sel['meeting_target']} met the target "
             "(accepted accuracy ≥ 95% overall **and** on the rescued photos).", "",
             "Accepted = the photo gets a label (not sent to an expert). Accepted-correct macro recall = per class, the share "
             "of photos accepted with the right label, averaged. Rescued = sent to an expert before, labelled by the fallback.", ""]
    titles = {"selected": "Selected rule (would be applied)",
              "plan_criterion_overall_95": "Experiment: plan's criterion (accepted accuracy ≥ 95% overall only), not applied",
              "most_precise_rescues": "Experiment: most precise rule with ≥ 20 rescues on validation, not applied"}
    for key, r in res["rules"].items():
        lines += [f"## {titles.get(key, key)}", ""]
        if not r:
            lines += ["None.", ""]
            continue
        lines += [f"Rule: `{json.dumps(r['rule'])}`; rescued precision on validation {r['val_rescued_precision']}.", "",
                  "| set | photos | crops/photo | coverage | accepted accuracy | accepted-correct macro recall | pest classes only | rescued (correct) |",
                  "|---|---|---|---|---|---|---|---|"]
        for n, m in r["sets"].items():
            if n.startswith("ood_"):
                continue
            b = res["baseline"][n]
            lines.append(f"| {n} before | {b['photos']} | 1 | {b['coverage']} | {b['accepted_accuracy']} | "
                         f"{b['accepted_correct_macro_recall']} | {b['accepted_correct_pest_macro_recall']} | — |")
            lines.append(f"| {n} after | {m['photos']} | {m['crops_per_photo']} | {m['coverage']} | {m['accepted_accuracy']} | "
                         f"{m['accepted_correct_macro_recall']} | {m['accepted_correct_pest_macro_recall']} | "
                         f"{m['rescued']} ({m['rescued_correct']}) |")
        lines += ["", "| unsupported set | photos | confident before → after | confident pest label before → after |", "|---|---|---|---|"]
        for n, m in r["sets"].items():
            if n.startswith("ood_"):
                b = res["baseline"][n]
                lines.append(f"| {n[4:]} | {m['photos']} | {b['confident_rate']} → {m['confident_rate']} | "
                             f"{b['confident_pest_rate']} → {m['confident_pest_rate']} |")
        g = r["ood_gate"]
        lines += ["", f"Unsupported-photo gate (photos, tolerance 0): confident {g['confident_before']} → {g['confident_after']}, "
                  f"confident pest label {g['pest_before']} → {g['pest_after']}: **{'PASS' if g['passes'] else 'FAIL'}**", ""]
    return "\n".join(lines) + "\n"


def apply(run: str) -> dict:
    """Write the selected rule into the run's model card (the Predictor then uses it). Only after the report passes:
    the newest `report_*.json` must show the selected rule with a passing unsupported-photo gate."""
    sel = json.loads((_out_dir(run) / "selection.json").read_text())
    if not sel["best"]:
        raise SystemExit("no rule selected")
    reports = sorted(_out_dir(run).glob("report_*.json"), key=lambda p: p.stat().st_mtime)
    if not reports:
        raise SystemExit(f"no report for {run}: run `sv multicrop {run} report` first")
    chosen = (json.loads(reports[-1].read_text())["rules"].get("selected") or {})
    if chosen.get("rule") != sel["best"]["rule"] or not (chosen.get("ood_gate") or {}).get("passes"):
        raise SystemExit(f"not applied: the selected rule failed the unsupported-photo gate in {reports[-1].name}")
    card_path = RUNS / run / "model_card.json"
    card = json.loads(card_path.read_text())
    card["multicrop"] = sel["best"]["rule"] | {"selected": sel["created"]}
    write_text_atomic(card_path, json.dumps(card, indent=2))
    return card["multicrop"]


__all__ = ["crop_boxes", "crop_inputs", "score", "triggered", "aggregate", "collect", "select", "report", "apply"]
