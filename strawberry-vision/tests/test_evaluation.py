"""Calibration, recipes, familiarity gate, evaluation run and the champion/challenger gate.

Offline (no network, no real data unless a test says so): `.venv/bin/python -m unittest discover -s tests -v`.
Generated images are for interface checks only, never training evidence.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path

import numpy as np
from helpers import ROOT


class CalibrationTests(unittest.TestCase):
    def test_temperature_and_threshold(self):
        from sv.evaluate import choose_threshold, fit_temperature, softmax
        rng = np.random.default_rng(0)
        z = rng.normal(0, 2, (3000, 3))
        p = softmax(z)
        y = np.array([rng.choice(3, p=row) for row in p])   # labels drawn from softmax(z): z is calibrated
        logits = 3 * z                                      # over-confident by a factor of 3
        t = fit_temperature(logits, y)
        self.assertAlmostEqual(t, 3.0, delta=0.5)
        thr = choose_threshold(softmax(logits / t), y, 0.95)
        self.assertTrue(thr["target_reached"] and thr["rule"] == "plain")
        self.assertGreaterEqual(thr["val_accepted_accuracy"], 0.95)
        balanced = choose_threshold(softmax(logits / t), y, 0.95, balanced=True)
        self.assertGreaterEqual(balanced["val_balanced_accepted_accuracy"], 0.95)

    def test_balanced_threshold_ignores_class_mix(self):
        from sv.evaluate import choose_threshold
        rng = np.random.default_rng(1)

        def batch(cls, n, acc):                   # n predictions for one true class, with accuracy ~ acc
            conf = rng.uniform(0.5, 1.0, n)
            right = rng.uniform(0, 1, n) < acc * conf / conf.mean()
            probs = np.full((n, 2), 0.0)
            probs[np.arange(n), np.where(right, cls, 1 - cls)] = conf
            probs[np.arange(n), np.where(right, 1 - cls, cls)] = 1 - conf
            return probs, np.full(n, cls)

        hard, easy = batch(0, 400, 0.85), batch(1, 400, 0.99)
        more_easy = batch(1, 2000, 0.99)
        base = [np.concatenate(x) for x in zip(hard, easy)]
        grown = [np.concatenate(x) for x in zip(hard, easy, more_easy)]
        # more photos of the easy class lower a plain-accuracy threshold, but not the class-balanced one
        self.assertLess(choose_threshold(*grown, 0.95, balanced=False)["threshold"],
                        choose_threshold(*base, 0.95, balanced=False)["threshold"])
        self.assertAlmostEqual(choose_threshold(*grown, 0.95, balanced=True)["threshold"],
                               choose_threshold(*base, 0.95, balanced=True)["threshold"], delta=0.02)


class RecipeTests(unittest.TestCase):
    """Experiment recipe (2026-10-24): defaults reproduce the original pipeline; pad keeps the whole photo;
    auxiliary targets; multi-head model; evaluation size."""

    def test_old_cards_get_the_original_recipe(self):
        from sv.data import recipe_of
        r = recipe_of({"image_size": 288})
        self.assertEqual((r["resize"], r["crop_scale_min"], r["photo_size"], r["test_size"]), ("crop", 0.35, "medium", 288))
        self.assertEqual(recipe_of({"image_size": 288, "test_size": 352, "resize": "pad"})["test_size"], 352)

    def test_pad_keeps_the_whole_photo(self):
        from PIL import Image

        from sv.data import eval_transform, pad_square
        im = Image.new("RGB", (400, 300), (255, 0, 0))
        sq = pad_square(im)
        self.assertEqual(sq.size, (400, 400))
        self.assertEqual(sq.getpixel((200, 10))[0], round(255 * 0.485))     # padding, not cropped content
        self.assertEqual(eval_transform(288, "pad")(im).size, (288, 288))
        self.assertEqual(eval_transform(288, "crop")(im).size, (288, 288))

    def test_aux_targets_and_unknown_stage(self):
        from sv.train import aux_targets
        cfg = json.loads((ROOT / "config.json").read_text())
        rows = [{"taxon": "Lygus hesperus", "label": "strawberry_lygus_damage", "life_stage": "nymph"}] * 6 + \
               [{"taxon": "rare sp.", "label": "strawberry_aphids", "life_stage": ""}]
        fns, vocab = aux_targets(cfg, rows, ["taxon", "group", "life_stage"])
        self.assertEqual(vocab["taxon"], ["Lygus hesperus", "(other)"])
        self.assertEqual(fns["taxon"](rows[-1]), 1)                       # rare species → "(other)"
        self.assertEqual(fns["life_stage"](rows[-1]), -100)               # unannotated → ignored by the loss
        self.assertEqual(vocab["group"][fns["group"](rows[-1])], "small_sap_feeders")

    def test_net_main_logits_unchanged_by_aux_heads(self):
        import torch
        from torch import nn

        from sv.models import Net
        torch.manual_seed(0)
        net = Net(nn.Sequential(nn.Flatten(), nn.Linear(12, 8)), 8, 3, aux={"taxon": 5})
        x = torch.randn(2, 3, 2, 2)
        main, extra = net.forward_all(x)
        self.assertTrue(torch.equal(main, net(x)))
        self.assertEqual(tuple(extra["taxon"].shape), (2, 5))

    def test_derive_reuses_weights_with_another_test_size(self):
        from sv import evaluate
        with tempfile.TemporaryDirectory() as tmp:
            old = evaluate.RUNS
            evaluate.RUNS = Path(tmp)
            try:
                src = Path(tmp) / "r1"
                src.mkdir()
                (src / "config.json").write_text(json.dumps({"image_size": 288, "model": "baseline"}))
                (src / "model.pt").write_bytes(b"x")
                name = evaluate.derive("r1", 352)
                conf = json.loads((Path(tmp) / name / "config.json").read_text())
                self.assertEqual((name, conf["test_size"], conf["derived_from"]), ("r1_t352", 352, "r1"))
                self.assertEqual((Path(tmp) / name / "model.pt").read_bytes(), b"x")
            finally:
                evaluate.RUNS = old


class FamiliarityGateTests(unittest.TestCase):
    """sv.knn: kNN similarity to training features; threshold chosen on validation."""

    def test_scores_and_threshold(self):
        import torch

        from sv import knn
        bank = torch.nn.functional.normalize(torch.eye(4)[:3], dim=1)          # three training "photos"
        near = torch.nn.functional.normalize(torch.tensor([[1.0, 0.1, 0, 0]]), dim=1)
        far = torch.tensor([[0.0, 0, 0, 1]])
        s = knn.scores(torch.cat([near, far]), bank, k=1)
        self.assertGreater(s[0], 0.99)
        self.assertAlmostEqual(float(s[1]), 0.0, places=5)
        self.assertAlmostEqual(knn.threshold(np.linspace(0, 1, 101), keep=0.95), 0.05, places=6)

    def test_feature_split_reproduces_the_logits(self):
        import torch
        from torch import nn

        from sv.knn import split_model
        from sv.models import Net
        net = Net(nn.Sequential(nn.Flatten(), nn.Linear(12, 8)), 8, 3).eval()
        feat, head = split_model(net)
        x = torch.randn(2, 3, 2, 2)
        self.assertTrue(torch.allclose(head(feat(x)), net(x)))
        self.assertIsNone(split_model(nn.Linear(2, 2)))


class RetrainRecipeTests(unittest.TestCase):
    def test_retrain_reuses_the_production_recipe(self):
        from sv import retrain
        with tempfile.TemporaryDirectory() as tmp:
            old = retrain.RUNS
            retrain.RUNS = Path(tmp)
            try:
                run = Path(tmp) / "r1"
                run.mkdir()
                (run / "config.json").write_text(json.dumps({"model": "bioclip2", "image_size": 224, "resize": "crop",
                                                             "photo_size": "large", "aux": {"taxon": ["a"]}}))
                (Path(tmp) / "production").symlink_to("r1")
                kw = retrain.production_recipe()
                self.assertEqual(kw, {"model_name": "bioclip2", "image_size": 224, "resize": "crop",
                                      "photo_size": "large", "aux": ["taxon"]})
            finally:
                retrain.RUNS = old


class _TinyModelCase(unittest.TestCase):
    """A sandboxed project (tests/helpers.py) with tinted-noise photos and a tiny Net instead of BioCLIP 2."""

    def setUp(self):
        import helpers

        from sv import evaluate, predict
        self._builds = evaluate.build, predict.build
        evaluate.build = predict.build = helpers.tiny_build
        self._sandbox = helpers.sandbox()
        self.root = self._sandbox.__enter__()
        self.rows = helpers.synthetic_project(self.root)
        self.cfg = helpers.config()

    def tearDown(self):
        from sv import evaluate, predict
        self._sandbox.__exit__(None, None, None)
        evaluate.build, predict.build = self._builds


class EvaluationRunTests(_TinyModelCase):
    def test_card_report_and_live_parity(self):
        """evaluate_run → card + report + predictions; the live Predictor reproduces every prediction, familiarity
        and outcome (accepted / abstained / rejected) of the evaluation."""
        import csv

        import helpers

        from sv.evaluate import evaluate_run
        from sv.predict import Predictor
        run = helpers.write_run(self.root, "r1")
        before = sorted(p.name for p in run.iterdir())
        out = run / "elsewhere"
        evaluate_run(self.cfg, "r1", out_dir=out, device="cpu")
        self.assertEqual(sorted(p.name for p in run.iterdir()), sorted(before + ["elsewhere"]))   # run untouched
        card = json.loads((out / "model_card.json").read_text())
        for key in ("classes", "temperature", "threshold", "knn", "blur_threshold", "blur_hard_threshold", "min_side"):
            self.assertIn(key, card)
        self.assertEqual(card["run"], "r1")
        report = json.loads((out / "report.json").read_text())
        self.assertTrue(report["live_equivalent"])
        ctx = report["test_context"]
        self.assertEqual(set(ctx["by_label_status"]), {"needs_id", "research"})
        self.assertEqual(ctx["observer_overlap"]["images"], 1)
        self.assertEqual(ctx["without_observer_overlap"]["images"], ctx["images"] - 1)
        self.assertAlmostEqual(sum(ctx["live"][k] for k in ("accepted", "abstained", "rejected")), 1.0, places=3)
        (out / "model.pt").symlink_to(run / "model.pt")
        live = Predictor(str(out), device="cpu")
        expected = {"accepted": (True, False), "abstained": (True, True), "rejected": (False, True)}
        for name in ("val", "test", "test_context"):
            for r in csv.DictReader(open(out / f"predictions_{name}.csv")):
                path = next(x["path"] for x in self.rows if x["image_id"] == r["image_id"])
                got = live.predict_path(self.root / path)
                self.assertEqual((got["image_ok"], got["abstain"]), expected[r["outcome"]], r)
                if got["image_ok"]:
                    self.assertEqual(got["label"], r["predicted"])
                    self.assertAlmostEqual(got["confidence"], float(r["confidence"]), delta=0.002)
                    self.assertAlmostEqual(got["familiarity"], float(r["familiarity"]), delta=0.002)

    def test_as_deployed_reapplies_the_card_to_the_published_photos(self):
        """--as-deployed: same card values, same photos (even after the manifest grew), same predictions."""
        import csv

        import helpers

        from sv.common import MANIFEST, MANIFEST_FIELDS, read_csv, write_csv
        from sv.evaluate import evaluate_run
        run = helpers.write_run(self.root, "r1")
        evaluate_run(self.cfg, "r1", device="cpu")
        rows = read_csv(MANIFEST)
        extra = [dict(r, image_id=r["image_id"] + "-new", group_id=r["group_id"] + "-new") for r in rows
                 if r["split"] in ("val", "test")][:5]
        write_csv(MANIFEST, rows + extra, MANIFEST_FIELDS)                  # the manifest grew since
        with self.assertRaises(ValueError):
            evaluate_run(self.cfg, "r1", device="cpu", as_deployed=True)  # never over the reference itself
        out = self.root / "check"
        evaluate_run(self.cfg, "r1", out_dir=out, device="cpu", as_deployed=True)
        a, b = (json.loads((d / "model_card.json").read_text()) for d in (run, out))
        for key in ("temperature", "threshold", "knn", "blur_threshold", "blur_hard_threshold"):
            self.assertEqual(a[key], b[key])
        for name in ("val", "test", "test_context"):
            old, new = (list(csv.DictReader(open(d / f"predictions_{name}.csv"))) for d in (run, out))
            self.assertEqual([(r["image_id"], r["predicted"], r["confidence"]) for r in old],
                             [(r["image_id"], r["predicted"], r["confidence"]) for r in new])

    def test_rejection_rate_counts_soft_and_unconfident_photos(self):
        from sv import photo
        card = {"min_side": 128, "blur_threshold": 50.0, "blur_hard_threshold": 10.0}
        self.assertEqual(photo.gate_from_stats((100, 400), None, card)[1], False)
        self.assertIsNotNone(photo.gate_from_stats((100, 400), None, card)[0])
        self.assertEqual(photo.gate_from_stats((400, 400), 5.0, card), (photo.BLURRY, False))
        self.assertEqual(photo.gate_from_stats((400, 400), 30.0, card), (None, True))
        self.assertEqual(photo.outcome(None, True, 0.9, 0.5, 0.9, 0.7), "accepted")
        self.assertEqual(photo.outcome(None, True, 0.9, 0.5, 0.6, 0.7), "rejected")     # soft + unfamiliar
        self.assertEqual(photo.outcome(None, False, 0.9, 0.5, 0.6, 0.7), "abstained")
        self.assertEqual(photo.outcome(None, False, 0.4, 0.5, None, None), "abstained")


class GateTests(_TinyModelCase):
    """sv.retrain.gate decides on validation only, and a losing challenger leaves production byte-for-byte unchanged."""

    def _fake_eval(self, val: float, test: float, ood: int):
        """evaluate_run / ood_report stand-ins: write report.json (and a card with another τ) to wherever asked."""
        def per_class(recall):
            return {"per_class": {c: {"recall": recall, "support": 5} for c in ["strawberry_spider_mite", "strawberry_healthy"]}}

        def evaluate_run(cfg, run, out_dir=None, device=None):
            from sv import retrain
            d = Path(out_dir) if out_dir else retrain.RUNS / run
            metrics = self.metrics[run]
            (d / "report.json").write_text(json.dumps({"val": per_class(metrics[0]), "test": per_class(metrics[1]),
                                                       "test_context": per_class(metrics[1])}))
            (d / "model_card.json").write_text(json.dumps({"run": run, "threshold": 0.123}))
            return {"run": run}

        def ood_report(cfg, run=None):
            from sv import retrain
            d = Path(run) if run and Path(run).is_absolute() else retrain.RUNS / run
            n = self.metrics[d.name][2]
            (d / "ood_report.json").write_text(json.dumps({"sets": {"A": {"photos": 10, "confidently_assigned": n}}}))
        return evaluate_run, ood_report

    def _gate(self, prod_metrics, new_metrics, allow_promote=True):
        import helpers

        from sv import ood, retrain
        for name in ("prod", "new"):
            helpers.write_run(self.root, name)
        prod_card = self.root / "runs" / "prod" / "model_card.json"
        prod_card.write_text(json.dumps({"run": "prod", "threshold": 0.1981}))
        (self.root / "runs" / "production").symlink_to("prod")
        self.metrics = {"prod": prod_metrics, "new": new_metrics}
        fake_eval, fake_ood = self._fake_eval(0, 0, 0)
        old = retrain.evaluate_run, ood.ood_report
        retrain.evaluate_run, ood.ood_report = fake_eval, fake_ood
        try:
            before = prod_card.read_bytes()
            entry = retrain.gate(self.cfg, "new", allow_promote=allow_promote)
        finally:
            retrain.evaluate_run, ood.ood_report = old
        return entry, before, prod_card

    def test_worse_on_validation_loses_even_if_better_on_test(self):
        entry, before, prod_card = self._gate(prod_metrics=(0.95, 0.90, 1), new_metrics=(0.90, 0.99, 1))
        self.assertFalse(entry["promoted"])
        self.assertEqual(prod_card.read_bytes(), before)                                  # live card untouched
        self.assertEqual(os.readlink(self.root / "runs" / "production"), "prod")
        self.assertEqual([p.name for p in (self.root / "runs").glob(".gate-*")], [])      # shadow removed
        self.assertFalse((self.root / "runs" / "prod" / "report.json").exists())
        log = [json.loads(x) for x in (self.root / "runs" / "retrain_log.jsonl").read_text().splitlines()]
        self.assertEqual(log[-1]["checks"], {"val_recall": False, "unsupported": True})

    def test_better_on_validation_wins_even_if_worse_on_test_unless_unsupported_rises(self):
        entry, _, _ = self._gate(prod_metrics=(0.90, 0.99, 1), new_metrics=(0.95, 0.80, 1))
        self.assertTrue(entry["promoted"])
        self.assertEqual(os.readlink(self.root / "runs" / "production"), "new")

    def test_more_confident_unsupported_photos_veto_a_promotion(self):
        entry, before, prod_card = self._gate(prod_metrics=(0.90, 0.90, 1), new_metrics=(0.95, 0.95, 3))
        self.assertFalse(entry["promoted"])
        self.assertEqual(entry["checks"]["unsupported"], False)
        self.assertEqual(prod_card.read_bytes(), before)

    def test_no_promote_never_switches_production_but_keeps_both_evaluations(self):
        entry, before, prod_card = self._gate(prod_metrics=(0.90, 0.99, 1), new_metrics=(0.95, 0.80, 1),
                                              allow_promote=False)
        self.assertFalse(entry["promoted"])
        self.assertTrue(entry["would_promote"])
        self.assertEqual(os.readlink(self.root / "runs" / "production"), "prod")
        self.assertEqual(prod_card.read_bytes(), before)
        kept = self.root / "runs" / "new" / "champion_reeval"
        self.assertTrue((kept / "report.json").exists())                                 # production's re-evaluation
        self.assertTrue((kept / "model.pt").is_symlink())                                # weights linked, not copied
        self.assertEqual([p.name for p in (self.root / "runs").glob(".gate-*")], [])


class UnsupportedPhotoTests(_TinyModelCase):
    def test_sets_and_tradeoff_include_the_card_threshold(self):
        import helpers

        from sv.common import MANIFEST, MANIFEST_FIELDS, read_csv, write_csv
        from sv.evaluate import evaluate_run
        from sv.ood import _sets, ood_report
        run = helpers.write_run(self.root, "r1")
        evaluate_run(self.cfg, "r1", device="cpu")
        raw = self.root / "data" / "raw" / "inat"
        raw.mkdir(parents=True)
        photos = []
        for i, (taxon, label) in enumerate([("Steneotarsonemus phragmitidis", "strawberry_other_invertebrate"),
                                            ("Orthosia hibisci", "strawberry_cutworms"),
                                            ("Agrotis ipsilon", "strawberry_cutworms")]):
            helpers.noise_image(100 + i).save(raw / f"{i}.jpg")
            photos.append({"photo_id": i, "taxon": taxon, "label": label})
        (self.root / "data" / "inat").mkdir(exist_ok=True)
        (self.root / "data" / "inat" / "photos.jsonl").write_text("\n".join(json.dumps(p) for p in photos))
        rows = read_csv(MANIFEST)
        rows[0]["label"] = "strawberry_cyclamen_mite"
        write_csv(MANIFEST, rows, MANIFEST_FIELDS)
        sets = _sets(self.cfg)
        self.assertEqual([len(v) for v in sets.values()], [1, 1, 1])       # Agrotis is a real cutworm: not in C
        out = ood_report(self.cfg, "r1")
        tau = json.loads((run / "model_card.json").read_text())["threshold"]
        self.assertIn(tau, [r["threshold"] for r in out["tradeoff"]])
        self.assertTrue((run / "ood_report.md").exists())


if __name__ == "__main__":
    os.chdir(ROOT)
    unittest.main()
