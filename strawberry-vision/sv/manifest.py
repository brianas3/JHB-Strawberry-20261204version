"""All sources → data/manifest.csv, with quality checks.

Checks:
* the image opens, is RGB-convertible and at least MIN_SIDE px on its short side;
* exact duplicates (sha256): kept once; if the copies disagree on label, all are dropped;
* near duplicates (64-bit dHash, Hamming distance ≤ NEAR_DUP_BITS) are put in the same
  `group_id`, so a split can never separate them;
* images listed in data/review/exclusions.csv (visual review) are dropped, with the reason
  logged in the report; so are taxa listed in config `exclude_taxa`, and iNaturalist rows outside a
  class's `only_genera` (when set).

group_id starts as the natural group (iNaturalist observer, so one person's photos stay
together; the Kaggle set has no group information) and is then merged across near
duplicates (union-find). The report is written to data/manifest_report.json.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict

import numpy as np
from PIL import Image, ImageOps

from .common import (
    DATA,
    MANIFEST,
    MANIFEST_FIELDS,
    OTHER_LABEL,
    ROOT,
    log,
    read_csv,
    read_jsonl,
    sha256_file,
    write_csv,
)

MIN_SIDE = 128
NEAR_DUP_BITS = 4
EXCLUSIONS = DATA / "review" / "exclusions.csv"


def dhash(img: Image.Image) -> int:
    g = np.asarray(ImageOps.exif_transpose(img).convert("L").resize((9, 8), Image.Resampling.LANCZOS),
                   dtype=np.int16)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


CONTEXT_REVIEW = DATA / "review" / "context_review.csv"


def _context_review() -> dict[str, dict]:
    """Visual review of 'context' photos: pest_ok (right pest visible) and strawberry (plant/fruit visible)."""
    return {r["image_id"]: r for r in read_csv(CONTEXT_REVIEW)}


def _inat_rows(cfg: dict) -> list[dict]:
    from .inat import photo_path
    rows = []
    review = _context_review()
    ann_path = DATA / "inat" / "annotations.json"
    stages = json.loads(ann_path.read_text()) if ann_path.exists() else {}
    for r in read_jsonl(DATA / "inat" / "photos.jsonl"):
        p = photo_path(r["photo_id"])
        image_id = f"inat-{r['photo_id']}"
        if r["context"]:
            # A description that mentions strawberry is only a hint ("strawberry root weevil" on a wall).
            # Only reviewed photos showing the right pest *and* a strawberry plant count as strawberry context.
            rv = review.get(image_id)
            if rv and rv["pest_ok"] == "no":
                continue
            strawberry = bool(rv and rv["strawberry"] == "yes")
            ctx = "strawberry" if strawberry else ("not_strawberry" if rv else "unreviewed")
        else:
            strawberry = r["label"] == "strawberry_healthy"
            ctx = "strawberry" if strawberry else ""
        healthy = r["label"] == "strawberry_healthy"
        verified = "iNaturalist community ID (" + r["quality_grade"] + ")"
        if r["context"] and image_id in review:
            verified += "; assistant visual review (proposed, to be confirmed by JH)"
        rows.append({
            "image_id": image_id, "path": str(p.relative_to(ROOT)),
            "crop": "strawberry" if strawberry else "unknown", "plant_part": "unknown", "label": r["label"],
            # The ID is of the organism (or, for healthy, of the plant species); nobody checked tissue health,
            # and any damage in the photo is not attributed.
            "target_type": "healthy_unverified" if healthy else
                           "other_observed" if r["label"] == OTHER_LABEL else "pest_observed",
            "cause_status": "not_applicable" if healthy or r["label"] == OTHER_LABEL else "not_assessed",
            "verified_by": verified,
            "label_status": r["quality_grade"], "source": "inaturalist", "source_id": str(r["obs_id"]),
            "group_id": f"inat-user-{r['observer_id']}", "taxon": r["taxon"], "taxon_tier": r["tier"],
            "context": ctx, "license": r["license"],
            "commercial_ok": str(bool(r["commercial_ok"])).lower(), "attribution": r["attribution"],
            "url": r["obs_url"],
            "life_stage": r.get("life_stage") or stages.get(str(r["obs_id"]), "")})
    return rows


def _afzaal_rows(cfg: dict) -> list[dict]:
    return [{
        "image_id": f"afzaal-{r['source_id'].replace('/', '-')}", "path": r["path"], "crop": "strawberry",
        "plant_part": r["plant_part"], "label": r["label"], "target_type": "non_target",
        "cause_status": "not_applicable", "verified_by": "dataset authors (Afzaal et al. 2021)",
        "label_status": "dataset", "source": "kaggle_afzaal",
        "source_id": r["source_id"], "group_id": f"afzaal-{r['source_id']}", "taxon": r["disease"],
        "taxon_tier": "dataset", "context": "strawberry", "license": r["license"],
        "commercial_ok": str(bool(r["commercial_ok"])).lower(), "attribution": r["attribution"], "url": r["url"]}
        for r in read_jsonl(DATA / "afzaal" / "images.jsonl")]


class _UnionFind:
    def __init__(self, items):
        self.parent = {i: i for i in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def build(cfg: dict) -> dict:
    previous = {r["image_id"]: r for r in read_csv(MANIFEST)}
    excluded = {r["image_id"]: r.get("reason", "") for r in read_csv(EXCLUSIONS)}
    report = Counter()
    kept: list[dict] = []
    from .importer import imported_rows
    excluded_taxa = cfg.get("exclude_taxa", {})
    only_genera = {lab: set(spec["only_genera"]) for lab, spec in cfg["classes"].items() if spec.get("only_genera")}
    for row in _inat_rows(cfg) + _afzaal_rows(cfg) + imported_rows():
        if row["taxon"] in excluded_taxa:
            report["excluded_taxon"] += 1
            continue
        if row["source"] == "inaturalist" and row["label_status"] not in ("research", "needs_id"):
            report["excluded_casual_grade"] += 1                  # observer's own ID only, no community check
            continue
        if row["source"] == "inaturalist" and row["label"] in only_genera and \
                (row["taxon"] or "").split(" ")[0] not in only_genera[row["label"]]:
            report["excluded_genus_outside_class"] += 1           # e.g. armyworms under a broad cutworm taxon
            continue
        if row["image_id"] in excluded:
            report["excluded_by_review"] += 1
            continue
        path = ROOT / row["path"]
        if not path.exists():
            report["missing_file"] += 1
            continue
        old = previous.get(row["image_id"])
        if old and old.get("sha256") and old.get("dhash"):        # unchanged file: reuse hashes
            row.update(sha256=old["sha256"], dhash=old["dhash"], width=old["width"], height=old["height"])
        else:
            try:
                with Image.open(path) as im:
                    im.load()
                    w, h = ImageOps.exif_transpose(im).size
                    row.update(dhash=f"{dhash(im):016x}", width=w, height=h)
                row["sha256"] = sha256_file(path)
            except Exception:                                     # noqa: BLE001 — any decode error = corrupt
                report["corrupt"] += 1
                continue
        if min(int(row["width"]), int(row["height"])) < MIN_SIDE:
            report["too_small"] += 1
            continue
        kept.append(row)

    # exact duplicates
    by_sha = defaultdict(list)
    for r in kept:
        by_sha[r["sha256"]].append(r)
    rows = []
    for dups in by_sha.values():
        labels = {r["label"] for r in dups}
        if len(labels) > 1:
            report["dropped_conflicting_duplicates"] += len(dups)
            continue
        report["exact_duplicates_removed"] += len(dups) - 1
        rows.append(sorted(dups, key=lambda r: r["image_id"])[0])

    # near duplicates → same group (and drop cross-label near duplicates: ambiguous)
    hashes = np.array([int(r["dhash"], 16) for r in rows], dtype=np.uint64)
    pairs = []
    conflict = set()
    for i in range(len(rows)):
        d = np.bitwise_count(hashes[i + 1:] ^ hashes[i])
        for j in np.nonzero(d <= NEAR_DUP_BITS)[0] + i + 1:
            pairs.append((i, int(j)))
            if rows[i]["label"] != rows[j]["label"]:
                conflict.update((i, int(j)))
    report["near_duplicate_pairs"] = len(pairs)
    report["dropped_cross_label_near_duplicates"] = len(conflict)

    # A new image that is a near duplicate of old images in *different* splits would merge their groups and
    # put a group across splits (old assignments never move). Such bridging images are dropped instead.
    # "Old" = the split snapshot of the last manifest that passed `sv validate`; images outside it are new.
    snap_path = DATA / "validation_splits.json"
    trusted = json.loads(snap_path.read_text()) if snap_path.exists() else \
        {k: v.get("split", "") for k, v in previous.items()}

    def old_split(r):
        s = trusted.get(r["image_id"], "")
        return "" if r["taxon_tier"] == "context" or s == "test_context" else s

    dropped = set(conflict)
    for _ in range(5):
        uf = _UnionFind([r["group_id"] for r in rows])
        for i, j in pairs:
            if i not in dropped and j not in dropped:
                uf.union(rows[i]["group_id"], rows[j]["group_id"])
        splits = defaultdict(set)
        for k, r in enumerate(rows):
            if k not in dropped and old_split(r):
                splits[uf.find(r["group_id"])].add(old_split(r))
        bad = {g for g, ss in splits.items() if len(ss) > 1}
        in_pair = {k for pr in pairs for k in pr}
        bridges = {k for k, r in enumerate(rows) if k not in dropped and k in in_pair and not old_split(r)
                   and uf.find(r["group_id"]) in bad}
        if not bridges:
            break
        dropped |= bridges
        report["dropped_split_bridging_near_duplicates"] += len(bridges)
    rows = [r for k, r in enumerate(rows) if k not in dropped]
    for r in rows:
        r["group_id"] = uf.find(r["group_id"])
        r["split"] = trusted.get(r["image_id"], "")       # new images get a split from `sv split`
    write_csv(MANIFEST, rows, MANIFEST_FIELDS)

    counts = Counter(r["label"] for r in rows)
    summary = {"images": len(rows), "checks": dict(report), "per_label": dict(sorted(counts.items())),
               "context_per_label": dict(sorted(Counter(r["label"] for r in rows
                                                         if r["context"] == "strawberry"
                                                         and r["taxon_tier"] == "context").items())),
               "per_license": dict(Counter(r["license"] for r in rows)),
               "commercial_ok": sum(r["commercial_ok"] == "true" for r in rows),
               "groups": len({r["group_id"] for r in rows})}
    (DATA / "manifest_report.json").write_text(json.dumps(summary, indent=2))
    log.info("manifest: %d images, %d groups", len(rows), summary["groups"])
    return summary
