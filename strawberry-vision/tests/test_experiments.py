"""Crop experiments (sv.experiments; not in the live path).

Offline (no network, no real data unless a test says so): `.venv/bin/python -m unittest discover -s tests -v`.
Generated images are for interface checks only, never training evidence.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path

import numpy as np
from helpers import ROOT, noise_image


class MultiCropTests(unittest.TestCase):
    CARD = {"classes": ["strawberry_spider_mite", "strawberry_aphids", "strawberry_healthy", "strawberry_not_invertebrate",
                        "strawberry_other_invertebrate"], "threshold": 0.3, "knn": {"threshold": 0.7}}

    def test_crop_boxes_are_square_overlapping_and_cover_the_photo(self):
        from sv.experiments.multicrop import crop_boxes
        for w, h, f in [(1024, 768, 0.5), (500, 500, 0.6), (400, 705, 0.7), (300, 300, 1.0)]:
            boxes = crop_boxes(w, h, f)
            s = round(f * min(w, h))
            self.assertTrue(all(b[2] - b[0] == s and b[3] - b[1] == s for b in boxes))
            self.assertEqual((min(b[0] for b in boxes), min(b[1] for b in boxes)), (0, 0))
            self.assertEqual((max(b[2] for b in boxes), max(b[3] for b in boxes)), (w, h))
            xs = sorted({b[0] for b in boxes})
            self.assertTrue(all(b - a <= s / 2 + 1 for a, b in zip(xs, xs[1:])))     # neighbours overlap ≥ half

    def test_aggregate_needs_agreement_and_no_conflict(self):
        from sv.experiments.multicrop import aggregate
        rule = {"crop_conf": 0.5, "crop_familiarity": 0.7, "min_agree": 2}
        box = [(0, 0, 0.5, 0.5), (0.25, 0, 0.75, 0.5), (0.5, 0.5, 1, 1)]
        mite, aph, healthy = "strawberry_spider_mite", "strawberry_aphids", "strawberry_healthy"
        self.assertEqual(aggregate([aph, aph, healthy], [0.9, 0.8, 0.99], [0.8, 0.8, 0.9], box, rule, self.CARD)["box"],
                         [0, 0, 0.75, 0.5])                                   # healthy crops never count
        self.assertIsNone(aggregate([aph, mite, aph], [0.9, 0.9, 0.9], [0.8] * 3, box, rule, self.CARD))   # conflict
        self.assertIsNone(aggregate([aph, aph, aph], [0.9, 0.9, 0.9], [0.8, 0.5, 0.5], box, rule, self.CARD))  # unfamiliar
        self.assertIsNone(aggregate([aph, aph, aph], [0.9, 0.4, 0.4], [0.8] * 3, box, rule, self.CARD))    # not confident

    def test_vectorised_decision_matches_the_predictor_logic(self):
        from sv.experiments.multicrop import aggregate, decide, triggered
        rng = np.random.default_rng(1)
        n, c = 300, len(self.CARD["classes"])
        counts = rng.integers(1, 9, n)
        whole = rng.dirichlet(np.ones(c) * 0.4, n)
        crops = rng.dirichlet(np.ones(c) * 0.3, counts.sum())
        d = {"labels": np.array(["strawberry_aphids"] * n), "gate": rng.choice(["ok", "ok", "ok", "soft", "reject"], n),
             "n": counts, "start": np.concatenate([[0], np.cumsum(counts)[:-1]]), "whole_p": whole,
             "whole_fam": rng.uniform(0.5, 0.9, n), "crop_p": crops, "crop_fam": rng.uniform(0.5, 0.9, counts.sum()),
             "box": rng.uniform(0, 1, (counts.sum(), 4)),
             "scale": rng.choice([0.6, 0.7], counts.sum()).astype(np.float32)}      # float32, as in the cache
        rule = {"scales": [0.6], "trigger_conf": 0.8, "trigger_labels": ["strawberry_healthy"], "crop_conf": 0.4,
                "crop_familiarity": 0.6, "min_agree": 2}
        dec = decide(d, self.CARD, rule)
        cls = self.CARD["classes"]
        for i in range(n):
            p = whole[i]
            abstain = p.max() < self.CARD["threshold"] or d["whole_fam"][i] < 0.7
            expect = None
            if d["gate"][i] == "ok" and triggered(cls[p.argmax()], p.max(), abstain, rule, self.CARD):
                idx = [j for j in range(d["start"][i], d["start"][i] + counts[i]) if abs(d["scale"][j] - 0.6) < 1e-3]
                found = aggregate([cls[crops[j].argmax()] for j in idx], [crops[j].max() for j in idx],
                                  [d["crop_fam"][j] for j in idx], [d["box"][j] for j in idx], rule, self.CARD)
                expect = cls.index(found["label"]) if found else None
            self.assertEqual(bool(dec["rescued"][i]), expect is not None, i)
            if expect is not None:
                self.assertEqual(int(dec["label"][i]), expect)
        self.assertGreater(int(dec["rescued"].sum()), 0)

    def test_predictor_without_a_rule_is_unchanged_and_with_one_reports_crops(self):
        import torch

        from sv import predict
        from sv.models import build
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "dummy"
            run.mkdir()
            classes = ["strawberry_spider_mite", "strawberry_healthy", "strawberry_not_invertebrate"]
            torch.save(build("baseline", 3).state_dict(), run / "model.pt")
            card = {"run": "dummy", "model": "baseline", "classes": classes, "image_size": 224, "temperature": 1.0,
                    "threshold": 0.99, "blur_threshold": 5.0, "min_side": 128}
            (run / "model_card.json").write_text(json.dumps(card))
            old = predict.RUNS
            predict.RUNS = Path(tmp)
            try:
                img = noise_image(3, (400, 300))
                plain = predict.Predictor("dummy", device="cpu").predict_image(img)
                self.assertNotIn("crops_checked", plain)
                card["multicrop"] = {"scales": [0.7], "trigger_conf": None, "trigger_labels": [], "crop_conf": 0.0,
                                     "crop_familiarity": 0.0, "min_agree": 1}
                (run / "model_card.json").write_text(json.dumps(card))
                out = predict.Predictor("dummy", device="cpu").predict_image(img)
                self.assertTrue(plain["abstain"])                        # τ 0.99: the fallback is triggered
                self.assertEqual(out["crops_checked"], 6)                # 3 × 2 crops of 210 px, half overlap
                if out.get("found_in_crop"):
                    self.assertFalse(out["abstain"])
                    self.assertEqual(out["label"], "strawberry_spider_mite")   # the only pest class
                    self.assertTrue(all(0 <= v <= 1 for v in out["crop_box"]))
                    self.assertEqual(out["whole_photo"]["label"], plain["label"])
            finally:
                predict.RUNS = old


class CropRejectorTests(unittest.TestCase):
    def test_logistic_separates_and_auc_is_rank_based(self):
        from sv.experiments.croprej import _auc, _fit_logistic
        rng = np.random.default_rng(0)
        x = rng.normal(size=(400, 5)).astype(np.float32)
        y = x[:, 0] + 0.3 * rng.normal(size=400) > 0
        score = _fit_logistic(x[:300], y[:300])(x[300:])
        self.assertGreater(_auc(score, y[300:]), 0.9)
        self.assertEqual(_auc(np.array([0.1, 0.2, 0.3, 0.4]), np.array([False, False, True, True])), 1.0)
        self.assertIsNone(_auc(np.array([0.1, 0.2]), np.array([True, True])))


class MultiCropApplyTests(unittest.TestCase):
    def test_apply_refuses_unless_the_selected_rule_passed_its_report(self):
        import helpers

        from sv.experiments import multicrop
        rule = {"scales": [0.7], "min_agree": 2}
        with helpers.sandbox() as root:
            run = root / "runs" / "r1"
            (run / "multicrop").mkdir(parents=True)
            (run / "model_card.json").write_text(json.dumps({"run": "r1", "threshold": 0.2}))
            (run / "multicrop" / "selection.json").write_text(json.dumps({"best": {"rule": rule}, "created": "t"}))
            with self.assertRaisesRegex(SystemExit, "no report"):
                multicrop.apply("r1")
            report = {"rules": {"selected": {"rule": rule, "ood_gate": {"passes": False}}}}
            (run / "multicrop" / "report_2026-10-25.json").write_text(json.dumps(report))
            with self.assertRaisesRegex(SystemExit, "failed the unsupported-photo gate"):
                multicrop.apply("r1")
            self.assertNotIn("multicrop", json.loads((run / "model_card.json").read_text()))
            report["rules"]["selected"]["ood_gate"]["passes"] = True
            (run / "multicrop" / "report_2026-10-25.json").write_text(json.dumps(report))
            self.assertEqual(multicrop.apply("r1")["scales"], [0.7])


if __name__ == "__main__":
    os.chdir(ROOT)
    unittest.main()
