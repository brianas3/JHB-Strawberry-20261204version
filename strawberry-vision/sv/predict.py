"""Inference: image → JSON in the vision_response contract (../strawberry-rag/contracts/).

    python -m sv predict leaf.jpg [--run <run>]       # default: runs/production

Output fields:
- label: a key of labels.yaml;
- confidence: temperature-calibrated top-1 probability;
- image_ok and reason: the photo gate (unreadable, too small or too blurry → image_ok false, no label);
- abstain: confidence below the validation-chosen threshold τ (the grower should see an expert);
- top3, threshold, model_version.

The RAG block applies its own `diagnosis_min_confidence`. It should be set to the same τ.

`target_type` says what kind of claim the label is (docs/TAXONOMY.md). The model was trained on photos of the
organisms, so a pest label means "this organism is probably visible" (pest_observed). It never establishes
that visible damage was caused by it. `note` states this in plain words for every answer.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps

from . import knn, photo
from .common import OTHER_LABEL, RUNS
from .data import eval_transform, load_rgb, recipe_of, to_device
from .evaluate import softmax
from .knn import split_model
from .models import build

NOTES = {
    "pest_observed": "AI prediction of the invertebrate most likely visible in the photo, not an expert-confirmed "
                     "diagnosis. The cause of any visible damage is not assessed; confirm in the field.",
    "healthy_unverified": "No supported pest recognised. This does not verify that the plant is healthy.",
    "non_target": "Looks like a problem outside invertebrate pests (for example a disease). Outside this model's "
                  "scope; ask an expert.",
    "other_observed": "Looks like an invertebrate that is not one of the supported strawberry pests; it may be a "
                      "beneficial (predatory mite, lady beetle, pollinator…). Do not spray on the basis of this photo; "
                      "ask an expert if unsure.",
}


class Predictor:
    def __init__(self, run: str | None = None, device: str | None = None):
        self.dir = (RUNS / (run or "production")).resolve()
        card_path = self.dir / "model_card.json"
        if not card_path.exists():
            raise FileNotFoundError(f"{card_path} missing: evaluate and promote a run first")
        self.card = json.loads(card_path.read_text())
        self.classes = self.card["classes"]
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        model = build(self.card["model"], len(self.classes), pretrained=False,
                      aux={k: len(v) for k, v in (self.card.get("aux") or {}).items()})
        model.load_state_dict(torch.load(self.dir / "model.pt", map_location="cpu", weights_only=True))
        self.model = model.eval().to(self.device)
        self.recipe = recipe_of(self.card)
        self.tf = eval_transform(self.recipe["test_size"], self.recipe["resize"])
        self.version = f"{self.card['model']}:{self.card['run']}"
        # Familiarity gate (sv.knn), when the card has one: abstain on photos unlike every training photo.
        self.knn = self.card.get("knn")
        self.bank = (torch.load(self.dir / "knn_bank.pt", map_location="cpu", weights_only=True).float()
                     if self.knn else None)
        self.parts = split_model(self.model) if self.knn else None
        # Multi-crop fallback rule (experiment, sv.experiments.multicrop), written by `sv multicrop RUN apply` only
        # when its report passed. The experiment code is imported only for a card that asks for it.
        self.multicrop = self.card.get("multicrop")
        if self.multicrop:
            from .experiments import multicrop
            self._mc = multicrop

    BLURRY = photo.BLURRY

    @torch.no_grad()
    def predict_image(self, img: Image.Image) -> dict:
        return self._predict_rgb(ImageOps.exif_transpose(img).convert("RGB"))

    def _predict_rgb(self, img: Image.Image) -> dict:
        base = {"model_version": self.version, "plant_part": None, "threshold": self.card["threshold"]}
        # Too small or very blurry → reject. Soft (between the hard limit and the training-based threshold) →
        # decided after the model runs: kept only if the prediction is confident (sv.photo).
        reason, soft = photo.photo_gate(img, self.card)
        if reason:
            return base | {"label": None, "confidence": 0.0, "image_ok": False, "reason": reason, "abstain": True,
                           "top3": [], "target_type": None, "note": "No prediction: the photo was not usable."}
        x = to_device(photo.model_input(img, self.recipe["test_size"], self.tf)[None], self.device, self.model.norm)
        familiarity = None
        if self.parts:
            feat, head = self.parts
            f = feat(x)
            logits = (head(f) + self.model(torch.flip(x, dims=[3]))) / 2      # same logits as model(x) + flip
            familiarity = float(knn.scores(torch.nn.functional.normalize(f.float(), dim=1).cpu(), self.bank)[0])
        else:
            logits = (self.model(x) + self.model(torch.flip(x, dims=[3]))) / 2      # fp32, like evaluation
        p = softmax(logits.float().cpu().numpy() / self.card["temperature"])[0]
        out = base | self._describe(p)
        if familiarity is not None:
            out["familiarity"] = round(familiarity, 4)
            if familiarity < self.knn["threshold"]:
                out["abstain"] = True
                out["unfamiliar"] = True      # unlike every training photo: maybe not a supported pest at all
        # Multi-crop fallback, when the card has a rule: an unsure whole-photo result gets a second look at
        # overlapping crops. Sure results and soft photos never reach it.
        if self.multicrop and not soft and self._mc.triggered(out["label"], float(p.max()), out["abstain"],
                                                              self.multicrop, self.card):
            out = self._multicrop(img, out, base)
        if soft:
            if out["abstain"]:
                return base | {"label": None, "confidence": 0.0, "image_ok": False, "reason": self.BLURRY,
                               "abstain": True, "top3": [], "target_type": None,
                               "note": "No prediction: the photo is soft and the model is not confident."}
            out["quality_warning"] = "The photo is soft; the result is shown because the model is confident."
        return out

    def _describe(self, p: np.ndarray) -> dict:
        """Label, confidence, claim type, note, top-3 and look-alike group from calibrated probabilities."""
        order = np.argsort(-p)
        conf = float(p[order[0]])
        label = self.classes[order[0]]
        target = ("healthy_unverified" if label == self.card.get("healthy_label", "strawberry_healthy") else
                  "non_target" if label == self.card.get("out_of_scope_label", "strawberry_not_invertebrate") else
                  "other_observed" if label == self.card.get("other_label", OTHER_LABEL) else
                  "pest_observed")
        out = {"label": label, "confidence": round(conf, 4), "image_ok": True,
               "target_type": target, "note": NOTES[target],
               "reason": None, "abstain": conf < self.card["threshold"],
               "top3": [{"label": self.classes[i], "confidence": round(float(p[i]), 4)} for i in order[:3]]}
        # Look-alike group of the top class (e.g. caterpillars): its summed probability is reported so an
        # uncertain species can still be shown as "a caterpillar, most likely X or Y".
        for name, members in (self.card.get("groups") or {}).items():
            if label in members:
                idx = [self.classes.index(c) for c in members]
                out["group"] = {"name": name, "confidence": round(float(p[idx].sum()), 4),
                                "members": sorted(members, key=lambda c: -p[self.classes.index(c)])[:3]}
        return out

    def _multicrop(self, img: Image.Image, whole: dict, base: dict) -> dict:
        rule, mc = self.multicrop, self._mc
        arrays, boxes, _ = mc.crop_inputs(img, rule["scales"], self.tf, self.recipe["test_size"])
        probs, fams = [], []
        for i in range(0, len(arrays), 16):
            pr, fa = mc.score(self.model, self.parts, to_device(arrays[i:i + 16], self.device, self.model.norm),
                              self.card["temperature"], self.bank)
            probs.append(pr)
            fams += list(fa) if fa is not None else [None] * len(pr)
        probs = np.concatenate(probs)
        found = mc.aggregate([self.classes[k] for k in probs.argmax(1)], probs.max(1), fams, boxes, rule, self.card)
        if not found:
            return whole | {"crops_checked": len(arrays)}
        out = base | self._describe(probs[found["best"]])
        out |= {"abstain": False, "found_in_crop": True, "crop_box": found["box"], "crop_votes": found["votes"],
                "crops_checked": len(arrays),
                "note": out["note"] + " Found in part of the photo (crop_box: left, top, right, bottom as fractions).",
                "whole_photo": {k: whole[k] for k in ("label", "confidence", "familiarity", "unfamiliar") if k in whole}}
        if fams[found["best"]] is not None:
            out["familiarity"] = round(float(fams[found["best"]]), 4)
        return out

    @torch.no_grad()
    def predict_bytes(self, data: bytes) -> dict:
        """Unreadable, truncated, too large or decompression-bomb files get image_ok false with a reason (sv.photo)."""
        try:
            img = photo.decode(data)
        except photo.PhotoError as e:
            return {"label": None, "confidence": 0.0, "image_ok": False, "abstain": True, "top3": [],
                    "reason": str(e), "target_type": None, "note": "No prediction: the photo was not usable.",
                    "model_version": self.version, "plant_part": None, "threshold": self.card["threshold"]}
        return self._predict_rgb(img)

    def predict_path(self, path: str | Path) -> dict:
        return {"image": str(path)} | self.predict_bytes(Path(path).read_bytes())


__all__ = ["Predictor", "load_rgb"]
