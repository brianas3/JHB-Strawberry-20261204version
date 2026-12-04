"""Import a labelled photo set (JH field photos, grower photos…) into the pipeline.

    python -m sv import-folder /path/to/jh_photos --source jh [--label-status confirmed] [--license jh-internal]

Accepted layouts:
1. `<dir>/<label>/<group>/*.jpg`: one sub-folder per class (folder name = label), one sub-sub-folder per group
   (field / plot / visit, e.g. `fieldA_2026-11-03`);
2. `<dir>/labels.csv` with columns `file,label` and a group: `group_id`, or any of `field,plot,date` (joined into
   one group), and optionally `plant_part,crop,target_type,cause_status,verified_by,notes` (docs/TAXONOMY.md).
   Folder layouts give target_type/cause_status "unknown": say what each photo shows via labels.csv.

Every photo needs a group (PLAN #13): ten photos of one plant must stay in one split, or the test score would be
inflated by near-copies of training photos. An import with ungrouped photos stops before copying anything, unless
`--allow-ungrouped` (each photo then becomes its own group; only for sets of unrelated single photos).

Labels must be classes in config.json, or appear in `<dir>/label_map.csv` (`their_label,our_label`).
Unknown labels are reported and skipped, never guessed. Images are copied to data/raw/<source>/,
indexed in data/imports/<source>/images.jsonl, and picked up by `python -m sv manifest`.
Then run `split` (new groups get a stable assignment; old assignments never move) and
`scripts/retrain.sh` (the new model is promoted only if it is not worse).
"""
from __future__ import annotations

import csv
import hashlib
import shutil
from pathlib import Path

from .common import DATA, ROOT, append_jsonl, log, read_jsonl

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def _classes(cfg: dict) -> set[str]:
    return set(cfg["classes"]) | {cfg["kaggle_afzaal"]["label"]}


def _group(r: dict) -> str:
    if (r.get("group_id") or "").strip():
        return r["group_id"].strip()
    return "-".join(v for v in ((r.get(k) or "").strip() for k in ("field", "plot", "date")) if v)


def import_folder(cfg: dict, folder: str, source: str, label_status: str = "confirmed",
                  license_: str = "jh-internal", allow_ungrouped: bool = False) -> dict:
    src = Path(folder).resolve()
    if not src.is_dir():
        raise NotADirectoryError(src)
    if not source.replace("_", "").isalnum():
        raise ValueError("source must be a short name like 'jh' or 'grower_2026'")
    mapping = {}
    if (src / "label_map.csv").exists():
        with open(src / "label_map.csv", newline="", encoding="utf-8") as f:
            mapping = {r["their_label"].strip(): r["our_label"].strip() for r in csv.DictReader(f)}
    entries = []
    if (src / "labels.csv").exists():
        with open(src / "labels.csv", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                entries.append({"file": src / r["file"], "label": r["label"].strip(),
                                "plant_part": (r.get("plant_part") or "unknown").strip(),
                                "target_type": (r.get("target_type") or "unknown").strip(),
                                "cause_status": (r.get("cause_status") or "unknown").strip(),
                                "verified_by": (r.get("verified_by") or "").strip(),
                                "group": _group(r), "crop": (r.get("crop") or "strawberry").strip(),
                                "notes": (r.get("notes") or "").strip()})
    else:
        for d in sorted(p for p in src.iterdir() if p.is_dir()):
            for f in sorted(d.rglob("*")):
                if f.suffix.lower() in IMAGE_EXT:
                    entries.append({"file": f, "label": d.name, "plant_part": "unknown",
                                    "group": "/".join(f.relative_to(d).parts[:-1]),
                                    "crop": "strawberry", "notes": "", "target_type": "unknown",
                                    "cause_status": "unknown", "verified_by": ""})

    known = _classes(cfg)
    ungrouped = [e for e in entries if not e["group"] and mapping.get(e["label"], e["label"]) in known]
    if ungrouped and not allow_ungrouped:
        raise ValueError(
            f"{len(ungrouped)} of {len(entries)} photos have no group (e.g. {ungrouped[0]['file'].name}). Say which "
            "field / plot / visit each photo comes from: a `group_id` (or `field`, `plot`, `date`) column in "
            "labels.csv, or folders <label>/<group>/photo.jpg. Without groups, photos of one plant can land in both "
            "training and test. Nothing was imported. (--allow-ungrouped only for sets of unrelated single photos.)")
    index = DATA / "imports" / source / "images.jsonl"
    done = {r["sha256"] for r in read_jsonl(index)}
    raw = DATA / "raw" / source
    raw.mkdir(parents=True, exist_ok=True)
    rows, unknown, missing, dup = [], {}, 0, 0
    for e in entries:
        label = mapping.get(e["label"], e["label"])
        if label not in known:
            unknown[e["label"]] = unknown.get(e["label"], 0) + 1
            continue
        if not e["file"].exists():
            missing += 1
            continue
        digest = hashlib.sha256(e["file"].read_bytes()).hexdigest()
        if digest in done:
            dup += 1
            continue
        done.add(digest)
        dest = raw / f"{digest[:20]}{e['file'].suffix.lower()}"
        shutil.copy2(e["file"], dest)
        # --allow-ungrouped: each photo is its own group (near-duplicates are still merged by the manifest's
        # dHash check).
        group = f"{source}-{e['group']}" if e["group"] else f"{source}-img-{digest[:12]}"
        rows.append({"sha256": digest, "path": str(dest.relative_to(ROOT)), "label": label,
                     "original_label": e["label"], "plant_part": e["plant_part"], "crop": e["crop"],
                     "target_type": e["target_type"], "cause_status": e["cause_status"],
                     "verified_by": e["verified_by"] or source,
                     "group_id": group, "label_status": label_status, "license": license_,
                     "source_file": str(e["file"]), "notes": e["notes"]})
    append_jsonl(index, rows)
    out = {"source": source, "imported": len(rows), "skipped_duplicates": dup, "missing_files": missing,
           "unknown_labels": unknown, "total_in_source": len(read_jsonl(index))}
    log.info("import %s: %s", source, out)
    return out


def imported_rows() -> list[dict]:
    """Manifest rows for every imported source (data/imports/<source>/images.jsonl)."""
    out = []
    for index in sorted((DATA / "imports").glob("*/images.jsonl")):
        source = index.parent.name
        for r in read_jsonl(index):
            out.append({
                "image_id": f"{source}-{r['sha256'][:20]}", "path": r["path"], "crop": r["crop"],
                "plant_part": r["plant_part"], "label": r["label"], "target_type": r.get("target_type", "unknown"),
                "cause_status": r.get("cause_status", "unknown"), "verified_by": r.get("verified_by", source),
                "label_status": r["label_status"],
                "source": source, "source_id": r["source_file"], "group_id": r["group_id"],
                "taxon": r["original_label"], "taxon_tier": "imported",
                "context": "strawberry" if r["crop"] == "strawberry" else "", "license": r["license"],
                # JH's own photos may be used in JH's product; anything else stays non-commercial.
                "commercial_ok": str(r["license"].startswith("jh")).lower(), "attribution": source, "url": ""})
    return out
