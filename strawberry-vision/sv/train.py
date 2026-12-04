"""Train one model on the train split; select the epoch with the best validation macro recall.

    python -m sv train --model baseline      # small CNN from scratch (required comparison)
    python -m sv train --model convnext      # ConvNeXt-Tiny, ImageNet weights, fine-tuned

Writes runs/<timestamp>_<model>/: config.json (classes, settings, data counts),
history.jsonl (one line per epoch), model.pt (best epoch). The test splits are not read here.
Classes with fewer than MIN_TRAIN training images are left out of the model and listed in
config.json, instead of being trained on a handful of photos.
"""
from __future__ import annotations

import json
import math
import time
from collections import Counter
from datetime import datetime

import numpy as np
import torch
from torch import nn

from .common import MANIFEST, RUNS, log, read_csv
from .data import DEFAULT_RECIPE, ManifestDataset, collate_numpy, eval_transform, to_device, train_transform
from .models import build, head_parameters, pick_device

MIN_TRAIN = 40
SETTINGS = {
    "baseline": {"epochs": 40, "lr": 2e-3, "head_lr": 2e-3, "weight_decay": 1e-4, "batch_size": 64},
    # convnext at 288 px for 25 epochs won on validation (0.920 vs 0.912 at 224 px/15 epochs), 2026-10-24
    "convnext": {"epochs": 25, "lr": 1e-4, "head_lr": 1e-3, "weight_decay": 0.05, "batch_size": 48},
    "convnext_small": {"epochs": 20, "lr": 8e-5, "head_lr": 8e-4, "weight_decay": 0.05, "batch_size": 48},
    # experiments of 2026-10-24 evening (same schedule as convnext_small unless noted)
    "convnext_small_mt": {"epochs": 20, "lr": 8e-5, "head_lr": 8e-4, "weight_decay": 0.05, "batch_size": 48},
    "convnext_small_22k": {"epochs": 20, "lr": 8e-5, "head_lr": 8e-4, "weight_decay": 0.05, "batch_size": 48},
    # ViT-L/14: smaller backbone LR (large pretrained transformer), fewer epochs; linear probe = --freeze-backbone
    "bioclip2": {"epochs": 10, "lr": 1e-5, "head_lr": 1e-3, "weight_decay": 0.05, "batch_size": 32},
}
AUX_WEIGHT = 0.3            # weight of each auxiliary loss (species, look-alike group)
MIN_TAXON = 5               # species with fewer training images share the "other" species index


def class_list(cfg: dict) -> list[str]:
    return list(cfg["classes"]) + [cfg["kaggle_afzaal"]["label"]]


def macro_recall(y_true: np.ndarray, y_pred: np.ndarray, n: int) -> float:
    rec = [np.mean(y_pred[y_true == c] == c) for c in range(n) if np.any(y_true == c)]
    return float(np.mean(rec)) if rec else 0.0


@torch.no_grad()
def predict_logits_feats(model, loader, device) -> tuple[np.ndarray, np.ndarray, torch.Tensor | None]:
    """Like predict_logits, plus the L2-normalised features of the unflipped image (for the familiarity gate).
    The logits are the same: head(features(x)) is model(x)."""
    from .knn import split_model
    parts = split_model(model)
    if parts is None:
        logits, ys = predict_logits(model, loader, device)
        return logits, ys, None
    feat, head = parts
    model.eval()
    out, ys, fs = [], [], []
    for x, y in loader:
        x = to_device(x, device, getattr(model, "norm", None))
        f = feat(x)
        out.append(((head(f) + model(torch.flip(x, dims=[3]))) / 2).float().cpu())
        fs.append(torch.nn.functional.normalize(f.float(), dim=1).cpu())
        y = torch.from_numpy(y)
        ys.append(y[:, 0] if y.dim() > 1 else y)
    return torch.cat(out).numpy(), torch.cat(ys).numpy(), torch.cat(fs)


@torch.no_grad()
def predict_logits(model, loader, device) -> tuple[np.ndarray, np.ndarray]:
    """Logits averaged over the image and its horizontal flip (same TTA at evaluation and inference).
    fp32, not bf16: bf16 results differed by a few borderline images between GPUs."""
    model.eval()
    out, ys = [], []
    for x, y in loader:
        x = to_device(x, device, getattr(model, "norm", None))
        logits = (model(x) + model(torch.flip(x, dims=[3]))) / 2
        out.append(logits.float().cpu())
        y = torch.from_numpy(y)
        ys.append(y[:, 0] if y.dim() > 1 else y)
    return torch.cat(out).numpy(), torch.cat(ys).numpy()


def aux_targets(cfg: dict, train_rows: list[dict], names: list[str]) -> tuple[dict, dict]:
    """{name: row → index} and {name: vocabulary} for the auxiliary heads ("taxon", "group")."""
    fns, vocab = {}, {}
    if "taxon" in names:
        counts = Counter(r["taxon"] for r in train_rows)
        taxa = sorted(t for t, n in counts.items() if n >= MIN_TAXON) + ["(other)"]
        idx = {t: i for i, t in enumerate(taxa)}
        fns["taxon"] = lambda r, idx=idx: idx.get(r["taxon"], len(idx) - 1)
        vocab["taxon"] = taxa
    if "group" in names:
        groups = {c: g for g, m in (cfg.get("groups") or {}).items() if not g.startswith("_") for c in m}
        gl = sorted(set(groups.values())) + ["(none)"]
        gi = {g: i for i, g in enumerate(gl)}
        fns["group"] = lambda r, groups=groups, gi=gi: gi[groups.get(r["label"], "(none)")]
        vocab["group"] = gl
    if "life_stage" in names:                 # iNaturalist Life Stage annotation; unannotated photos are ignored
        stages = sorted({r.get("life_stage") for r in train_rows if r.get("life_stage")})
        si = {st: i for i, st in enumerate(stages)}
        fns["life_stage"] = lambda r, si=si: si.get(r.get("life_stage") or "", -100)
        vocab["life_stage"] = stages
    return fns, vocab


def train(cfg: dict, model_name: str, epochs: int | None = None, commercial_only: bool = False,
          gpu: int | None = None, image_size: int | None = None, resize: str | None = None,
          crop_scale_min: float | None = None, photo_size: str | None = None, aux: list[str] | None = None,
          freeze_backbone: bool = False, tag: str = "") -> dict:
    """The recipe options default to the original pipeline (DEFAULT_RECIPE), so old commands train the same way."""
    s = dict(SETTINGS[model_name])
    if epochs:
        s["epochs"] = epochs
    recipe = DEFAULT_RECIPE | {k: v for k, v in {"resize": resize, "crop_scale_min": crop_scale_min,
                                                  "photo_size": photo_size}.items() if v is not None}
    aux = aux or []
    if aux and model_name not in ("convnext_small_mt", "convnext_small_22k", "bioclip2"):
        raise ValueError("auxiliary heads need a Net model (convnext_small_mt, convnext_small_22k, bioclip2)")
    seed = int(cfg["seed"])
    torch.manual_seed(seed)
    np.random.seed(seed)
    rows = read_csv(MANIFEST)
    if commercial_only:
        rows = [r for r in rows if r["commercial_ok"] == "true"]
    train_rows = [r for r in rows if r["split"] == "train"]
    counts = Counter(r["label"] for r in train_rows)
    classes = [c for c in class_list(cfg) if counts[c] >= MIN_TRAIN]
    dropped = {c: counts[c] for c in class_list(cfg) if c not in classes}
    train_rows = [r for r in train_rows if r["label"] in classes]
    val_rows = [r for r in rows if r["split"] == "val" and r["label"] in classes]
    size = int(image_size or cfg["image_size"])

    device = pick_device(gpu)
    weights = torch.tensor([1.0 / counts[r["label"]] for r in train_rows], dtype=torch.double)
    sampler = torch.utils.data.WeightedRandomSampler(weights, num_samples=len(train_rows), replacement=True,
                                                     generator=torch.Generator().manual_seed(seed))
    kw = dict(num_workers=10, collate_fn=collate_numpy, persistent_workers=True)
    aux_fns, aux_vocab = aux_targets(cfg, train_rows, aux)
    data_kw = dict(side=size, photo_size=recipe["photo_size"])
    train_dl = torch.utils.data.DataLoader(
        ManifestDataset(train_rows, classes, train_transform(size, recipe["resize"], recipe["crop_scale_min"]),
                        aux=aux_fns, **data_kw),
        batch_size=s["batch_size"], sampler=sampler, drop_last=True, **kw)
    val_dl = torch.utils.data.DataLoader(ManifestDataset(val_rows, classes, eval_transform(size, recipe["resize"]),
                                                         **data_kw),
                                         batch_size=64, shuffle=False, **kw)

    model = build(model_name, len(classes), aux={k: len(v) for k, v in aux_vocab.items()},
                  frozen=freeze_backbone).to(device).to(memory_format=torch.channels_last)
    head, rest = head_parameters(model, model_name)
    rest = [p for p in rest if p.requires_grad]
    groups_ = [{"params": head, "lr": s["head_lr"]}] + ([{"params": rest, "lr": s["lr"]}] if rest else [])
    opt = torch.optim.AdamW(groups_, weight_decay=s["weight_decay"])
    steps = s["epochs"] * len(train_dl)
    warm = len(train_dl)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda i: (i + 1) / warm if i < warm else 0.5 * (1 + math.cos(math.pi * (i - warm) / (steps - warm))))
    loss_fn = nn.CrossEntropyLoss(label_smoothing=0.1)
    aux_loss = nn.CrossEntropyLoss(label_smoothing=0.1, ignore_index=-100)

    run = RUNS / (f"{datetime.now():%Y%m%d-%H%M%S}_{model_name}{'_' + str(size) if size != 224 else ''}"
                  f"{'_commercial' if commercial_only else ''}{'_' + tag if tag else ''}")
    run.mkdir(parents=True)
    config = {"model": model_name, "classes": classes, "dropped_classes_too_few_images": dropped,
              "image_size": size, **recipe, "aux": aux_vocab, "frozen_backbone": freeze_backbone,
              "settings": s, "seed": seed, "commercial_only": commercial_only,
              "train_counts": {c: counts[c] for c in classes},
              "val_counts": dict(Counter(r["label"] for r in val_rows)),
              "device": str(device), "torch": torch.__version__, "started": datetime.now().isoformat()}
    (run / "config.json").write_text(json.dumps(config, indent=2))
    log.info("run %s on %s: %d train / %d val images, %d classes", run.name, device, len(train_rows),
             len(val_rows), len(classes))

    best = -1.0
    for epoch in range(1, s["epochs"] + 1):
        model.train()
        t0, total, n = time.time(), 0.0, 0
        for x, y in train_dl:
            x = to_device(x, device, model.norm)
            y = torch.from_numpy(y).to(device, non_blocking=True)
            with torch.autocast(device.type, dtype=torch.bfloat16, enabled=device.type == "cuda"):
                if aux_fns:
                    main, extra = model.forward_all(x)
                    loss = loss_fn(main, y[:, 0]) + AUX_WEIGHT * sum(
                        aux_loss(extra[k], y[:, i + 1]) for i, k in enumerate(aux_fns))
                    y = y[:, 0]
                else:
                    loss = loss_fn(model(x), y)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 2.0)
            opt.step()
            sched.step()
            total += loss.item() * len(y)
            n += len(y)
        logits, ys = predict_logits(model, val_dl, device)
        pred = logits.argmax(1)
        rec = macro_recall(ys, pred, len(classes))
        line = {"epoch": epoch, "train_loss": round(total / n, 4), "val_acc": round(float(np.mean(pred == ys)), 4),
                "val_macro_recall": round(rec, 4), "seconds": round(time.time() - t0, 1)}
        if rec > best:
            best = rec
            torch.save(model.state_dict(), run / "model.pt")
            line["saved"] = True
        with open(run / "history.jsonl", "a") as f:
            f.write(json.dumps(line) + "\n")
        log.info("%s", line)
    config.update(best_val_macro_recall=round(best, 4), finished=datetime.now().isoformat())
    (run / "config.json").write_text(json.dumps(config, indent=2))
    return {"run": run.name, "best_val_macro_recall": round(best, 4), "classes": len(classes), "dropped": dropped}
