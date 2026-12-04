"""Stable, group-aware train/val/test split → the `split` column of data/manifest.csv.

* `test_context`: photos whose iNaturalist description mentions strawberry (tier "context") and that a
  visual review confirmed show the right pest on a strawberry plant/fruit. Never trained on; reviewed
  non-strawberry context photos go to `test`, unreviewed ones to `unreviewed` (neither trained nor evaluated). This is the closest public stand-in for "a grower's photo of a strawberry
  plant". A group first seen with a context photo goes to `test`, so that observer's later photos stay out of
  training. A group that already had training photos keeps them (splits never move): its context photos then share
  a photographer with training (4 of 206 on 2026-11-10). `sv validate` warns about it and `sv evaluate` reports
  test_context with and without them.
* needs-ID iNaturalist photos (no community agreement yet; whitefly top-up only) are used for training
  only: a needs-ID photo whose group is not in train goes to `unreviewed`. This rule does not cover context
  photos: most test_context photos (161 of 206) are needs-ID (the photographer's ID + the assistant's visual
  review), and 162 `test` photos are needs-ID context photos reviewed as not on strawberry. `sv evaluate` scores
  each label status separately.
* every other group is assigned by a hash of (seed, group_id): `test` / `val` / `train` with the
  configured fractions. A whole group always lands in one split.
* stable as data grows: an image keeps the split it already has. A new image joins the split its
  group already uses, otherwise the hash decides. So the test set never shrinks or reshuffles,
  and old test images never end up in training.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict

from .common import DATA, MANIFEST, MANIFEST_FIELDS, log, read_csv, write_csv


def _bucket(seed: int, group_id: str) -> float:
    return int(hashlib.sha256(f"{seed}|{group_id}".encode()).hexdigest()[:12], 16) / 16 ** 12


def assign(cfg: dict) -> dict:
    rows = read_csv(MANIFEST)
    if not rows:
        raise RuntimeError("empty manifest; run `python -m sv manifest` first")
    t = cfg["train"]
    test_f, val_f = float(t["test_fraction"]), float(t["val_fraction"])
    groups = defaultdict(list)
    for r in rows:
        groups[r["group_id"]].append(r)
    for members in groups.values():
        has_context = any(r["taxon_tier"] == "context" for r in members)
        # context and kept-out rows never set a group's split (an observer whose only earlier photos were
        # unreviewed context photos must not send new photos to `unreviewed`)
        existing = Counter(r["split"] for r in members
                           if r["split"] and r["taxon_tier"] != "context" and r["split"] != "unreviewed")
        group_split = existing.most_common(1)[0][0] if existing else None
        if group_split is None:
            if has_context:
                group_split = "test"
            else:
                b = _bucket(cfg["seed"], members[0]["group_id"])
                group_split = "test" if b < test_f else "val" if b < test_f + val_f else "train"
        for r in members:
            if r["taxon_tier"] == "context":
                # Never trained on. Reviewed strawberry-context photos form test_context; reviewed photos of the right
                # organism off strawberry go to test; unreviewed ones are kept out of evaluation too (up to 4 photos per
                # observation, often only the plant: not reliable ground truth until someone reviews them).
                r["split"] = ("test_context" if r["context"] == "strawberry" else
                              "unreviewed" if r["context"] == "unreviewed" else "test")
            elif not r["split"]:
                r["split"] = ("unreviewed" if r["label_status"] == "needs_id" and group_split != "train"
                              else group_split)
    write_csv(MANIFEST, rows, MANIFEST_FIELDS)

    table = defaultdict(Counter)
    for r in rows:
        table[r["label"]][r["split"]] += 1
    # Context photos are never trained on, whatever their group, so only non-context rows can leak.
    leaks = [g for g, m in groups.items()
             if len({r["split"] for r in m if r["taxon_tier"] != "context" and r["split"] != "unreviewed"}) > 1]
    observer_overlap = sum(1 for m in groups.values() if any(r["taxon_tier"] == "context" for r in m)
                           and any(r["split"] == "train" for r in m))
    min_test = int(t["min_test_per_class"])
    thin = [lab for lab, c in table.items() if c["test"] < min_test]
    summary = {"per_label": {lab: dict(c) for lab, c in sorted(table.items())},
               "totals": dict(Counter(r["split"] for r in rows)),
               "groups_spanning_splits": len(leaks),
               "context_groups_with_training_photos_of_other_observations": observer_overlap,
               f"labels_with_fewer_than_{min_test}_test_images": thin}
    (DATA / "split_report.json").write_text(json.dumps(summary, indent=2))
    log.info("split: %s", summary["totals"])
    return summary
