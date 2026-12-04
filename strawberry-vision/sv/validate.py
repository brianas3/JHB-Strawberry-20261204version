"""Manifest and split validation: `python -m sv validate` → data/validation_report.json (exit 1 on errors).

Errors (the data must not be trained on until fixed):
* missing required values, missing image files, duplicate image_id or sha256;
* crop other than strawberry/unknown, or crop "unknown" on anything but an organism photo;
* label outside the class taxonomy (config.json);
* target_type / cause_status / label_status outside the allowed sets, or inconsistent with the label:
  healthy label ↔ healthy_*, out-of-scope label ↔ non_target, pest labels ↔ pest_observed / damage_*;
  damage_confirmed needs cause_status=confirmed and label_status=confirmed;
* split outside {train, val, test, test_context, unreviewed}; test_context must be reviewed strawberry context;
  unreviewed is only for unreviewed context photos and needs-ID photos of groups outside train;
  needs-ID iNaturalist photos never in val/test;
* a group spanning splits (context and unreviewed photos excluded: they are never trained on);
* a near-duplicate pair (dHash distance ≤ NEAR_DUP_BITS) or exact duplicate across train and val/test;
* commercial_ok inconsistent with the license.
Warnings: classes below the minimum test count, split assignments that changed since the last validation, and
held-out photos whose group (photographer) also has training photos (PLAN #13: context photos are never trained on,
but their photographer's other photos may already be in train; splits never move, so `sv evaluate` reports the
score without them).
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime

import numpy as np

from .common import (
    CAUSE_STATUSES,
    CROPS,
    DATA,
    LABEL_STATUSES,
    MANIFEST,
    ORGANISM_TYPES,
    OTHER_LABEL,
    ROOT,
    TARGET_TYPES,
    read_csv,
)
from .manifest import NEAR_DUP_BITS

REQUIRED = ["image_id", "path", "sha256", "dhash", "crop", "label", "target_type", "cause_status", "label_status",
            "source", "group_id", "license", "split"]
SPLITS = {"train", "val", "test", "test_context", "unreviewed"}
COMMERCIAL = {"cc0", "cc-by"}


def validate(cfg: dict, rows: list[dict] | None = None, check_files: bool = True) -> dict:
    """Validate the manifest (default) or the given rows. Report files are written only for the real manifest."""
    from_manifest = rows is None
    rows = read_csv(MANIFEST) if from_manifest else rows
    errors: list[str] = []
    out_of_scope = cfg["kaggle_afzaal"]["label"]
    classes = set(cfg["classes"]) | {out_of_scope}

    def err(msg, r=None):
        errors.append(f"{r['image_id']}: {msg}" if r else msg)

    for r in rows:
        for f in REQUIRED:
            if not (r.get(f) or "").strip():
                err(f"missing {f}", r)
        if check_files and not (ROOT / r["path"]).exists():
            err("image file missing", r)
        if r["crop"] not in CROPS:
            err(f"crop {r['crop']!r} is not strawberry", r)
        if r["crop"] == "unknown" and r["target_type"] not in ORGANISM_TYPES:
            err("crop unknown is only allowed for organism photos (pest_observed / other_observed)", r)
        if r["label"] not in classes:
            err(f"label {r['label']!r} not in the taxonomy", r)
        if r["target_type"] not in TARGET_TYPES:
            err(f"target_type {r['target_type']!r} not allowed", r)
        if r["cause_status"] not in CAUSE_STATUSES:
            err(f"cause_status {r['cause_status']!r} not allowed", r)
        if r["label_status"] not in LABEL_STATUSES:
            err(f"label_status {r['label_status']!r} not allowed", r)
        healthy, oos, other = (r["label"] == "strawberry_healthy", r["label"] == out_of_scope,
                               r["label"] == OTHER_LABEL)
        tt = r["target_type"]
        if healthy != tt.startswith("healthy") or oos != (tt == "non_target") or other != (tt == "other_observed") or \
                (not (healthy or oos or other) and tt not in {"pest_observed", "damage_suspected", "damage_confirmed",
                                                              "unknown"}):
            err(f"target_type {tt} inconsistent with label {r['label']}", r)
        if tt == "damage_confirmed" and (r["cause_status"] != "confirmed" or r["label_status"] != "confirmed"):
            err("damage_confirmed needs cause_status=confirmed and label_status=confirmed", r)
        if tt == "healthy_verified" and r["label_status"] != "confirmed":
            err("healthy_verified needs label_status=confirmed", r)
        if r["split"] not in SPLITS:
            err(f"split {r['split']!r} not allowed", r)
        if r["split"] == "test_context" and r["context"] != "strawberry":
            err("test_context photo is not reviewed strawberry context", r)
        unreviewed_ctx = r["taxon_tier"] == "context" and r["context"] == "unreviewed"
        needs_id = r["taxon_tier"] != "context" and r["label_status"] == "needs_id"
        if r["split"] == "unreviewed" and not (unreviewed_ctx or needs_id) or unreviewed_ctx and r["split"] != "unreviewed":
            err("unreviewed split must hold exactly the unreviewed context photos (+ needs-ID photos kept out)", r)
        if needs_id and r["split"] not in ("train", "unreviewed"):
            err("needs-ID photo outside train", r)
        lic = r["license"]
        if lic in COMMERCIAL | {"cc-by-nc"} and (r["commercial_ok"] == "true") != (lic in COMMERCIAL):
            err(f"commercial_ok={r['commercial_ok']} inconsistent with license {lic}", r)

    for field in ("image_id", "sha256"):
        for value, n in Counter(r[field] for r in rows).items():
            if n > 1:
                err(f"duplicate {field} {value} ({n} rows)")

    groups = defaultdict(set)
    for r in rows:
        if r["taxon_tier"] != "context" and r["split"] != "unreviewed":
            groups[r["group_id"]].add(r["split"])
    for g, s in groups.items():
        if len(s) > 1:
            err(f"group {g} spans splits {sorted(s)}")

    # independent near-duplicate check between training and held-out images
    train = [r for r in rows if r["split"] == "train"]
    held = [r for r in rows if r["split"] in ("val", "test", "test_context")]
    if train and held:
        th = np.array([int(r["dhash"], 16) for r in train], dtype=np.uint64)
        for r in held:
            d = np.bitwise_count(th ^ np.uint64(int(r["dhash"], 16)))
            j = int(np.argmin(d))
            if d[j] <= NEAR_DUP_BITS:
                err(f"near-duplicate of training image {train[j]['image_id']} (distance {int(d[j])})", r)

    warnings = []
    min_test = int(cfg["train"]["min_test_per_class"])
    test_counts = Counter(r["label"] for r in rows if r["split"] == "test")
    warnings += [f"{c}: only {test_counts[c]} test images" for c in sorted(classes) if test_counts[c] < min_test]
    train_groups = {r["group_id"] for r in rows if r["split"] == "train"}
    overlap = Counter(r["split"] for r in rows if r["split"] in ("val", "test", "test_context")
                      and r["group_id"] in train_groups)
    if overlap:
        warnings.append(f"photographer overlap: held-out photos whose group also has training photos {dict(overlap)}; "
                        "they stay where they are (stable splits) and `sv evaluate` reports scores without them")
    prev_path = DATA / "validation_splits.json"
    if from_manifest and prev_path.exists():
        prev = json.loads(prev_path.read_text())
        moved = [i for i, s in ((r["image_id"], r["split"]) for r in rows) if i in prev and prev[i] != s
                 and prev[i] != "test_context" and s != "test_context"]
        if moved:
            warnings.append(f"{len(moved)} images changed split since the last validation (e.g. {moved[:3]})")
    report = {"validated_at": datetime.now().isoformat(), "images": len(rows), "errors": len(errors),
              "error_examples": errors[:50], "warnings": warnings,
              "target_types": dict(Counter(r["target_type"] for r in rows)),
              "label_statuses": dict(Counter(r["label_status"] for r in rows)),
              "crops": dict(Counter(r["crop"] for r in rows)),
              "splits": dict(Counter(r["split"] for r in rows)),
              "held_out_photographer_overlap": dict(overlap)}
    if from_manifest:
        if not errors:
            prev_path.write_text(json.dumps({r["image_id"]: r["split"] for r in rows}))
        (DATA / "validation_report.json").write_text(json.dumps(report, indent=2))
    return report
