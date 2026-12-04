"""Manifest, split, validation and import (the parts that build data/manifest.csv).

Offline (no network, no real data unless a test says so): `.venv/bin/python -m unittest discover -s tests -v`.
Generated images are for interface checks only, never training evidence.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, noise_image
from PIL import ImageFilter


def _row(i, **kw):
    r = {"image_id": f"i{i}", "path": f"x{i}.jpg", "sha256": f"{i:064x}", "dhash": f"{(i * 0x9E3779B97F4A7C15) % (1 << 64):016x}",
         "crop": "unknown", "plant_part": "unknown", "label": "strawberry_spider_mite", "target_type": "pest_observed",
         "cause_status": "not_assessed", "label_status": "research", "verified_by": "x", "source": "inaturalist",
         "source_id": str(i), "group_id": f"g{i}", "taxon": "Tetranychus urticae", "taxon_tier": "core", "context": "",
         "license": "cc-by", "commercial_ok": "true", "attribution": "x", "url": "", "split": "train"}
    r.update(kw)
    return r


class ValidationTests(unittest.TestCase):
    """Manifest rules: strawberry-only crop, taxonomy, target types, verification status, leakage."""

    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads((ROOT / "config.json").read_text())

    def run_rows(self, rows):
        from sv.validate import validate
        return validate(self.cfg, rows=rows, check_files=False)

    def errors_for(self, **kw):
        rows = [_row(i) for i in range(1, 6)] + [_row(99, split="test", **kw)]
        return self.run_rows(rows)["error_examples"]

    def test_clean_rows_pass(self):
        self.assertEqual(self.run_rows([_row(i) for i in range(1, 6)] + [_row(9, split="test")])["errors"], 0)

    def test_non_strawberry_crop_is_rejected(self):
        self.assertTrue(any("not strawberry" in e for e in self.errors_for(crop="grape")))
        self.assertTrue(any("crop unknown" in e for e in self.errors_for(label="strawberry_healthy",
                                                                         target_type="healthy_unverified")))

    def test_taxonomy_and_target_type_consistency(self):
        self.assertTrue(any("not in the taxonomy" in e for e in self.errors_for(label="grape_mealybug")))
        self.assertTrue(any("inconsistent with label" in e for e in self.errors_for(target_type="non_target")))
        self.assertTrue(any("damage_confirmed needs" in e
                            for e in self.errors_for(target_type="damage_confirmed", cause_status="suspected")))
        self.assertTrue(any("healthy_verified needs" in e
                            for e in self.errors_for(crop="strawberry", label="strawberry_healthy",
                                                     target_type="healthy_verified")))
        self.assertTrue(any("label_status" in e for e in self.errors_for(label_status="casual")))

    def test_leakage_and_duplicates_are_caught(self):
        base = [_row(i) for i in range(1, 6)]
        near = _row(50, split="test", dhash=base[0]["dhash"][:-1] + ("0" if base[0]["dhash"][-1] != "0" else "1"))
        self.assertTrue(any("near-duplicate" in e for e in self.run_rows(base + [near])["error_examples"]))
        spans = _row(51, split="val", group_id=base[1]["group_id"])
        self.assertTrue(any("spans splits" in e for e in self.run_rows(base + [spans])["error_examples"]))
        dup = _row(52, split="train", sha256=base[2]["sha256"])
        self.assertTrue(any("duplicate sha256" in e for e in self.run_rows(base + [dup])["error_examples"]))
        ctx = _row(53, split="test_context", taxon_tier="context", context="not_strawberry")
        self.assertTrue(any("test_context" in e for e in self.run_rows(base + [ctx])["error_examples"]))
        nc = _row(54, license="cc-by-nc", commercial_ok="true")
        self.assertTrue(any("commercial_ok" in e for e in self.run_rows(base + [nc])["error_examples"]))
        weak = _row(55, split="test", label_status="needs_id")
        self.assertTrue(any("needs-ID photo outside train" in e for e in self.run_rows(base + [weak])["error_examples"]))
        kept_out = _row(56, split="unreviewed", label_status="needs_id", group_id=base[0]["group_id"])
        self.assertEqual(self.run_rows(base + [kept_out])["errors"], 0)

    def test_photographer_overlap_is_a_warning_not_an_error(self):
        base = [_row(i) for i in range(1, 6)]
        ctx = _row(60, split="test_context", taxon_tier="context", context="strawberry", crop="strawberry",
                   group_id=base[0]["group_id"])
        out = self.run_rows(base + [ctx])
        self.assertEqual(out["errors"], 0)
        self.assertEqual(out["held_out_photographer_overlap"], {"test_context": 1})
        self.assertTrue(any("photographer overlap" in w for w in out["warnings"]))


class HashAndSplitTests(unittest.TestCase):
    def test_dhash_matches_near_duplicates_not_different_images(self):
        from sv.manifest import dhash
        a = noise_image(1).filter(ImageFilter.GaussianBlur(3))
        b = a.resize((300, 225)).resize((320, 240))
        c = noise_image(2).filter(ImageFilter.GaussianBlur(3))
        self.assertLessEqual(bin(dhash(a) ^ dhash(b)).count("1"), 4)
        self.assertGreater(bin(dhash(a) ^ dhash(c)).count("1"), 10)

    def test_split_is_group_aware_and_stable(self):
        from sv import common, split
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.csv"
            rows = [{"image_id": f"i{i}", "label": "x", "group_id": f"g{i % 20}", "taxon_tier": "core",
                     "split": ""} for i in range(200)]
            rows[0].update(taxon_tier="context", context="strawberry")     # reviewed: strawberry visible
            rows[20].update(taxon_tier="context", context="not_strawberry")
            common.write_csv(manifest, rows, common.MANIFEST_FIELDS)
            old_m, old_d = split.MANIFEST, split.DATA
            split.MANIFEST, split.DATA = manifest, Path(tmp)
            try:
                cfg = {"seed": 1, "train": {"test_fraction": 0.2, "val_fraction": 0.2, "min_test_per_class": 1}}
                split.assign(cfg)
                first = {r["image_id"]: r["split"] for r in common.read_csv(manifest)}
                by_group = {}
                for r in common.read_csv(manifest):
                    if r["taxon_tier"] != "context":
                        by_group.setdefault(r["group_id"], set()).add(r["split"])
                self.assertTrue(all(len(s) == 1 for s in by_group.values()))       # groups never span splits
                self.assertEqual(first["i0"], "test_context")
                self.assertEqual(first["i20"], "test")                              # context hint, not strawberry
                self.assertEqual(by_group["g0"], {"test"})                          # rest of a context group → test
                more = common.read_csv(manifest) + [{"image_id": "new", "label": "x", "group_id": "g3",
                                                     "taxon_tier": "core", "split": ""}]
                common.write_csv(manifest, more, common.MANIFEST_FIELDS)
                split.assign(cfg)
                second = {r["image_id"]: r["split"] for r in common.read_csv(manifest)}
                self.assertEqual({k: second[k] for k in first}, first)              # old assignments unchanged
                self.assertEqual(second["new"], first["i3"])                        # new image joins its group
                g_train = next(r["group_id"] for r in common.read_csv(manifest) if r["split"] == "train")
                g_held = next(r["group_id"] for r in common.read_csv(manifest)
                              if r["split"] in ("val", "test") and r["taxon_tier"] != "context")
                weak = [{"image_id": f"weak-{g}", "label": "x", "group_id": g, "taxon_tier": "core",
                         "label_status": "needs_id", "split": ""} for g in (g_train, g_held, "brand-new")]
                common.write_csv(manifest, common.read_csv(manifest) + weak, common.MANIFEST_FIELDS)
                split.assign(cfg)
                third = {r["image_id"]: r["split"] for r in common.read_csv(manifest)}
                self.assertEqual(third[f"weak-{g_train}"], "train")                 # needs-ID: train only
                self.assertEqual(third[f"weak-{g_held}"], "unreviewed")
                self.assertIn(third["weak-brand-new"], ("train", "unreviewed"))
            finally:
                split.MANIFEST, split.DATA = old_m, old_d


class ImportTests(unittest.TestCase):
    def test_folder_import_maps_labels_skips_unknown_and_duplicates(self):
        from sv import importer
        cfg = json.loads((ROOT / "config.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            src = tmp / "jh"
            for label, seed in (("strawberry_spider_mite", 1), ("tungau", 2), ("mystery_bug", 3)):
                (src / label / "fieldA").mkdir(parents=True)
                noise_image(seed).save(src / label / "fieldA" / "a.jpg")
            noise_image(1).save(src / "strawberry_spider_mite" / "fieldA" / "copy.jpg")      # same bytes as a.jpg
            (src / "label_map.csv").write_text("their_label,our_label\ntungau,strawberry_spider_mite\n")
            old = importer.DATA, importer.ROOT
            importer.DATA, importer.ROOT = tmp / "data", tmp
            try:
                out = importer.import_folder(cfg, str(src), "jh")
                rows = importer.imported_rows()
            finally:
                importer.DATA, importer.ROOT = old
            self.assertEqual(out["imported"], 2)
            self.assertEqual(out["skipped_duplicates"], 1)
            self.assertEqual(out["unknown_labels"], {"mystery_bug": 1})
            self.assertEqual({r["label"] for r in rows}, {"strawberry_spider_mite"})
            self.assertTrue(all(r["commercial_ok"] == "true" and r["source"] == "jh" for r in rows))
            self.assertEqual({r["group_id"] for r in rows}, {"jh-fieldA"})

    def test_import_without_groups_stops_before_copying(self):
        from sv import importer
        cfg = json.loads((ROOT / "config.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            src = tmp / "jh"
            (src / "photos").mkdir(parents=True)
            for i in range(3):
                noise_image(10 + i).save(src / "photos" / f"{i}.jpg")
            (src / "labels.csv").write_text("file,label,field,plot,date\n"
                                            "photos/0.jpg,strawberry_spider_mite,north,p3,2026-11-02\n"
                                            "photos/1.jpg,strawberry_spider_mite,,,\n"
                                            "photos/2.jpg,strawberry_spider_mite,north,p3,2026-11-02\n")
            old = importer.DATA, importer.ROOT
            importer.DATA, importer.ROOT = tmp / "data", tmp
            try:
                with self.assertRaisesRegex(ValueError, "1 of 3 photos have no group"):
                    importer.import_folder(cfg, str(src), "jh")
                self.assertFalse((tmp / "data" / "raw" / "jh").exists() and any((tmp / "data" / "raw" / "jh").iterdir()))
                self.assertEqual(importer.imported_rows(), [])
                out = importer.import_folder(cfg, str(src), "jh", allow_ungrouped=True)
                groups = sorted(r["group_id"] for r in importer.imported_rows())
            finally:
                importer.DATA, importer.ROOT = old
            self.assertEqual(out["imported"], 3)
            self.assertEqual(groups.count("jh-north-p3-2026-11-02"), 2)          # field-plot-date joined
            self.assertTrue(groups[0].startswith("jh-img-"))                    # --allow-ungrouped: own group


class ManifestBuildTests(unittest.TestCase):
    """sv.manifest.build on a sandboxed iNaturalist index: duplicates, near-duplicate groups, exclusions."""

    def test_duplicates_groups_and_exclusions(self):
        import helpers

        from sv import manifest
        from sv.common import read_csv
        cfg = helpers.config() | {"exclude_taxa": {"Bad taxon": "junk"}}
        with helpers.sandbox() as root:
            raw = root / "data" / "raw" / "inat"
            raw.mkdir(parents=True)
            base = noise_image(1, (400, 300)).filter(ImageFilter.GaussianBlur(3))
            photos = {1: base, 2: base, 3: base.resize((380, 285)), 4: noise_image(4, (400, 300)),
                      5: noise_image(5, (400, 300)), 6: noise_image(6, (400, 300)), 7: noise_image(7, (400, 300)),
                      8: noise_image(8, (400, 300)), 9: noise_image(8, (400, 300))}
            for i, im in photos.items():
                im.save(raw / f"{i}.jpg", quality=95)
            def rec(i, observer, label="strawberry_spider_mite", taxon="Tetranychus urticae"):
                return {"photo_id": i, "obs_id": 100 + i, "observer_id": observer, "label": label, "taxon": taxon,
                        "tier": "core", "context": False, "quality_grade": "research", "license": "cc-by",
                        "commercial_ok": True, "attribution": "x", "obs_url": ""}
            index = [rec(1, "a"), rec(2, "b"), rec(3, "c"), rec(4, "d"), rec(5, "e", taxon="Bad taxon"), rec(6, "f"),
                     rec(7, "g") | {"quality_grade": "casual"}, rec(8, "h"),
                     rec(9, "i", label="strawberry_aphids", taxon="Aphis")]
            (root / "data" / "inat").mkdir()
            (root / "data" / "inat" / "photos.jsonl").write_text("\n".join(json.dumps(r) for r in index))
            (root / "data" / "review").mkdir()
            (root / "data" / "review" / "exclusions.csv").write_text("image_id,reason\ninat-6,not the pest\n")
            report = manifest.build(cfg)
            rows = {r["image_id"]: r for r in read_csv(root / "data" / "manifest.csv")}
        checks = report["checks"]
        self.assertEqual(checks["exact_duplicates_removed"], 1)                 # 1 and 2: same bytes, same label
        self.assertEqual(checks["dropped_conflicting_duplicates"], 2)           # 8 and 9: same bytes, two labels
        self.assertEqual((checks["excluded_taxon"], checks["excluded_by_review"], checks["excluded_casual_grade"]),
                         (1, 1, 1))
        self.assertEqual(sorted(rows), ["inat-1", "inat-3", "inat-4"])
        self.assertEqual(rows["inat-1"]["group_id"], rows["inat-3"]["group_id"])   # near duplicates: one group
        self.assertNotEqual(rows["inat-1"]["group_id"], rows["inat-4"]["group_id"])


if __name__ == "__main__":
    os.chdir(ROOT)
    unittest.main()
