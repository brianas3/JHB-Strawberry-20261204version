"""Paths, config and small helpers shared by every stage."""
from __future__ import annotations

import csv
import hashlib
import json
import logging
import os
from pathlib import Path

ROOT = Path(os.environ.get("SV_ROOT", Path(__file__).resolve().parents[1]))
DATA = ROOT / "data"
RUNS = ROOT / "runs"
MANIFEST = DATA / "manifest.csv"
MANIFEST_FIELDS = ["image_id", "path", "sha256", "dhash", "width", "height", "crop", "plant_part", "label",
                   "target_type", "cause_status", "label_status", "verified_by", "source", "source_id", "group_id",
                   "taxon", "taxon_tier", "context", "license", "commercial_ok", "attribution", "url", "split",
                   "life_stage"]

# What a label means for an image (docs/TAXONOMY.md). The current public data only supports
# pest_observed (the organism is visible), healthy_unverified and non_target; damage_* types are reserved for
# expert-annotated photos (e.g. JH), where the cause is "confirmed" or "suspected".
TARGET_TYPES = {"pest_observed", "other_observed", "damage_suspected", "damage_confirmed", "healthy_verified",
                "healthy_unverified", "non_target", "unknown"}
OTHER_LABEL = "strawberry_other_invertebrate"   # rejection class: an invertebrate that is not a supported pest
CAUSE_STATUSES = {"confirmed", "suspected", "unknown", "not_assessed", "not_applicable"}
LABEL_STATUSES = {"research", "needs_id", "dataset", "confirmed", "proposed"}
CROPS = {"strawberry", "unknown"}       # "unknown" only for organism photos whose host plant isn't shown or known
ORGANISM_TYPES = {"pest_observed", "other_observed"}

log = logging.getLogger("sv")


def load_config(path: str | os.PathLike | None = None) -> dict:
    return json.loads(Path(path or ROOT / "config.json").read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def write_text_atomic(path: Path, text: str) -> None:
    """Write a new file next to `path`, then rename it over `path`: readers (the watchdog, the service) see the old
    or the new content, never half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def append_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
