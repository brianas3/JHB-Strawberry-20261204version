"""Shared fixtures for the offline tests. Every image here is generated (noise / tinted noise) for interface and
pipeline checks only, never training evidence. `sandbox()` points every sv module at a temporary project folder, so
tests never read or write the real data/ or runs/."""
from __future__ import annotations

import contextlib
import json
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RAG_LABELS = ROOT.parent / "strawberry-rag" / "labels.yaml"
SCHEMA = ROOT.parent / "strawberry-rag" / "contracts" / "vision_response.schema.json"
CLASSES = ["strawberry_spider_mite", "strawberry_healthy", "strawberry_not_invertebrate"]


def noise_image(seed=0, size=(320, 240), tint=None):
    rng = np.random.default_rng(seed)
    a = rng.integers(0, 255, (size[1], size[0], 3), dtype=np.uint8)
    if tint is not None:
        a = (a // 2 + np.array(tint, dtype=np.uint8) // 2).astype(np.uint8)
    return Image.fromarray(a)


def row(i, **kw):
    """A valid manifest row (see sv.common.MANIFEST_FIELDS)."""
    r = {"image_id": f"img{i}", "path": f"data/raw/x/{i}.jpg", "sha256": f"{i:064x}", "dhash": f"{(i * 0x9E3779B97F4A7C15) % 2**64:016x}",
         "width": "400", "height": "300", "crop": "strawberry", "plant_part": "leaf", "label": "strawberry_spider_mite",
         "target_type": "pest_observed", "cause_status": "not_assessed", "label_status": "research",
         "verified_by": "x", "source": "inaturalist", "source_id": str(i), "group_id": f"g{i}", "taxon": "t",
         "taxon_tier": "species", "context": "", "license": "cc-by", "commercial_ok": "true", "attribution": "a",
         "url": "", "split": "train", "life_stage": ""}
    return r | kw


def tiny_model(n_classes: int):
    """A small Net (features + head), so the familiarity gate is exercised like the production model's."""
    import torch
    from torch import nn

    from sv.models import IMAGENET, Net
    torch.manual_seed(0)
    backbone = nn.Sequential(nn.Conv2d(3, 8, 5, stride=4), nn.ReLU(), nn.AdaptiveAvgPool2d(2), nn.Flatten())
    return Net(backbone, 32, n_classes, norm=IMAGENET)


def tiny_build(name, n_classes, pretrained=True, aux=None, frozen=False):
    return tiny_model(n_classes)


@contextlib.contextmanager
def sandbox():
    """Temporary ROOT/DATA/RUNS/MANIFEST for every loaded sv module; yields the temporary root."""
    import importlib
    import sys
    for name in ("common", "data", "evaluate", "predict", "retrain", "ood", "manifest", "split", "validate",
                 "importer", "inat", "photo"):
        importlib.import_module(f"sv.{name}")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "data").mkdir()
        (root / "runs").mkdir()
        values = {"ROOT": root, "DATA": root / "data", "RUNS": root / "runs", "MANIFEST": root / "data" / "manifest.csv",
                  "EXCLUSIONS": root / "data" / "review" / "exclusions.csv",
                  "CONTEXT_REVIEW": root / "data" / "review" / "context_review.csv",
                  "RAW": root / "data" / "raw" / "inat", "CACHE": root / "data" / "cache" / "s288"}
        saved = []
        for mod_name, mod in list(sys.modules.items()):
            if mod_name == "sv" or mod_name.startswith("sv."):
                for k, v in values.items():
                    if hasattr(mod, k):
                        saved.append((mod, k, getattr(mod, k)))
                        setattr(mod, k, v)
        try:
            yield root
        finally:
            for mod, k, v in saved:
                setattr(mod, k, v)


def config() -> dict:
    cfg = json.loads((ROOT / "config.json").read_text())
    return cfg | {"groups": {"pests": ["strawberry_spider_mite"]}}


def synthetic_project(root: Path, per_split=None) -> list[dict]:
    """Tinted-noise photos for 3 classes in train/val/test/test_context + a manifest; returns the rows."""
    from sv.common import MANIFEST_FIELDS, write_csv
    tints = {c: t for c, t in zip(CLASSES, [(255, 0, 0), (0, 255, 0), (0, 0, 255)])}
    per_split = per_split or {"train": 8, "val": 8, "test": 6, "test_context": 3}
    rows, i = [], 0
    for split, n in per_split.items():
        for c in CLASSES:
            for k in range(n):
                i += 1
                p = root / "data" / "raw" / "x" / f"{i}.jpg"
                p.parent.mkdir(parents=True, exist_ok=True)
                noise_image(i, (320, 240), tints[c]).save(p, "JPEG", quality=95)
                tt = {"strawberry_healthy": "healthy_unverified", "strawberry_not_invertebrate": "non_target"}.get(
                    c, "pest_observed")
                rows.append(row(i, path=str(p.relative_to(root)), label=c, target_type=tt, split=split,
                                group_id=f"g{i}", label_status="needs_id" if split == "test_context" and k == 0
                                else "research", taxon_tier="context" if split == "test_context" else "species",
                                context="strawberry" if split == "test_context" else ""))
    # one test_context photo by a photographer who also has a training photo
    ctx = next(r for r in rows if r["split"] == "test_context")
    ctx["group_id"] = next(r for r in rows if r["split"] == "train")["group_id"]
    write_csv(root / "data" / "manifest.csv", rows, MANIFEST_FIELDS)
    return rows


def write_run(root: Path, name: str, classes=CLASSES, seed=1) -> Path:
    """A trained-looking run folder: config.json + model.pt of tiny_model."""
    import torch
    run = root / "runs" / name
    run.mkdir(parents=True)
    torch.save(tiny_model(len(classes)).state_dict(), run / "model.pt")
    (run / "config.json").write_text(json.dumps({"run": name, "model": "tiny", "classes": classes, "image_size": 64,
                                                 "seed": seed}))
    return run
