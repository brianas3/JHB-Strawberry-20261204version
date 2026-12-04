"""Contracts with the RAG block: label names, τ, output schema.

Offline (no network, no real data unless a test says so): `.venv/bin/python -m unittest discover -s tests -v`.
Generated images are for interface checks only, never training evidence.
"""
import json
import os
import re
import unittest

from helpers import RAG_LABELS, ROOT


class ContractTests(unittest.TestCase):
    def test_every_class_is_a_label_the_rag_block_knows(self):
        cfg = json.loads((ROOT / "config.json").read_text())
        known = set(re.findall(r"^  (strawberry_[a-z_]+):", RAG_LABELS.read_text(), flags=re.M))
        classes = list(cfg["classes"]) + [cfg["kaggle_afzaal"]["label"]]
        self.assertEqual([c for c in classes if c not in known], [])


    def test_rag_threshold_matches_the_production_model(self):
        card = ROOT / "runs" / "production" / "model_card.json"
        if not card.exists():
            self.skipTest("no production model")
        tau = json.loads(card.read_text())["threshold"]
        rag = (ROOT.parent / "strawberry-rag" / "config.yaml").read_text()
        found = float(re.search(r"^\s*diagnosis_min_confidence:\s*([0-9.]+)", rag, flags=re.M).group(1))
        self.assertAlmostEqual(found, tau, places=3,
                               msg="set strawberry-rag/config.yaml advisor.diagnosis_min_confidence to the model's τ")


if __name__ == "__main__":
    os.chdir(ROOT)
    unittest.main()
