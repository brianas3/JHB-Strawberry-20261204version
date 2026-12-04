"""The real production model on real held-out photos (skipped when they are not on disk).

Offline (no network, no real data unless a test says so): `.venv/bin/python -m unittest discover -s tests -v`.
Generated images are for interface checks only, never training evidence.
"""
import os
import unittest

from helpers import ROOT


class ProductionModelTests(unittest.TestCase):
    """The real production model and real held-out photos, when they exist (skipped otherwise): the live Predictor
    must reproduce the evaluation's predictions. It uses the newest live-equivalent re-evaluation of the production
    run (`sv evaluate RUN --as-deployed --out runs/RUN/reeval_as_deployed_*`, PLAN #14) when there is one, else the run's own files."""

    @classmethod
    def setUpClass(cls):
        prod = ROOT / "runs" / "production"
        if not (prod / "model_card.json").exists():
            raise unittest.SkipTest("no production model")
        import csv
        import json

        from sv.common import MANIFEST, read_csv
        from sv.data import source_path
        from sv.predict import Predictor
        cls.p = Predictor(device="cpu")
        evals = sorted(prod.glob("reeval_as_deployed_*/predictions_test_context.csv"))
        src = evals[-1].parent if evals else prod
        if not (src / "predictions_test.csv").exists():
            raise unittest.SkipTest("no evaluation predictions")
        card = json.loads((src / "model_card.json").read_text())
        cls.familiarity = evals != []
        # outcomes are comparable only if the evaluation applied the live card's thresholds
        cls.outcomes = cls.familiarity and all(card.get(k) == cls.p.card.get(k) for k in
                                               ("temperature", "threshold", "knn", "blur_threshold", "blur_hard_threshold"))
        # the same file the evaluation read (e.g. the 1024 px version for a photo_size=large model)
        paths = {r["image_id"]: source_path(r, cls.p.recipe["photo_size"]) for r in read_csv(MANIFEST)}
        preds = list(csv.DictReader(open(src / "predictions_test.csv")))[:100]
        if (src / "predictions_test_context.csv").exists():
            preds += list(csv.DictReader(open(src / "predictions_test_context.csv")))[:40]
        cls.rows = [(r, paths[r["image_id"]]) for r in preds if r["image_id"] in paths and paths[r["image_id"]].exists()]
        if not cls.rows:
            raise unittest.SkipTest("held-out photos not on disk")

    def test_inference_matches_evaluation(self):
        """Same file → same label, confidence, familiarity and outcome as the evaluation (except gate rejections)."""
        checked = 0
        expected = {"accepted": (True, False), "abstained": (True, True), "rejected": (False, True)}
        for r, path in self.rows:
            out = self.p.predict_path(ROOT / path)
            if self.outcomes:
                self.assertEqual((out["image_ok"], out["abstain"]), expected[r["outcome"]], path)
            if not out["image_ok"]:
                continue
            checked += 1
            self.assertEqual(out["label"], r["predicted"], path)
            self.assertAlmostEqual(out["confidence"], float(r["confidence"]), delta=0.002)
            if self.familiarity:
                self.assertAlmostEqual(out["familiarity"], float(r["familiarity"]), delta=0.002, msg=str(path))
        self.assertGreater(checked, 100)

    def test_threshold_and_claim_fields(self):
        out = self.p.predict_path(ROOT / self.rows[0][1])
        self.assertEqual(out["abstain"], out["confidence"] < self.p.card["threshold"] or bool(out.get("unfamiliar")))
        self.assertIn(out["target_type"], {"pest_observed", "other_observed", "healthy_unverified", "non_target", None})
        self.assertTrue(out["note"])
        self.assertIn(out["label"], self.p.classes + [None])

if __name__ == "__main__":
    os.chdir(ROOT)
    unittest.main()
