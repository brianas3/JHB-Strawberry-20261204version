"""Familiarity gate (2026-10-24, experiment E6c): is a photo like anything the model was trained on?

Score = mean cosine similarity of the photo's features to its K nearest training photos (the model's own
penultimate features, L2-normalised). The threshold keeps KNN_KEEP of the validation photos, so it is chosen on
validation only. At inference a photo below it abstains (→ expert) even when the softmax is confident: off-topic
photos (e.g. reed-gall mites) got confident pest labels from the softmax alone.
"""
from __future__ import annotations

import numpy as np
import torch
from torch import nn

KNN_K = 10
KNN_KEEP = 0.95


def split_model(model: nn.Module):
    """(features, head) callables, or None for models without a feature layer (baseline)."""
    if hasattr(model, "aux") and hasattr(model, "backbone"):                      # models.Net
        return model.features, model.head
    if hasattr(model, "classifier") and hasattr(model, "avgpool"):                # torchvision ConvNeXt
        return (lambda x: model.classifier[1](model.classifier[0](model.avgpool(model.features(x))))), model.classifier[2]
    return None


def scores(feats: torch.Tensor, bank: torch.Tensor, k: int = KNN_K, batch: int = 1024) -> np.ndarray:
    """feats, bank: L2-normalised rows. Mean cosine similarity to the k nearest bank rows."""
    bank = bank.float()
    out = []
    for i in range(0, len(feats), batch):
        s = feats[i:i + batch].float().to(bank.device) @ bank.T
        out.append(s.topk(min(k, bank.shape[0]), dim=1).values.mean(1).cpu())
    return torch.cat(out).numpy() if out else np.zeros(0)


def threshold(val_scores: np.ndarray, keep: float = KNN_KEEP) -> float:
    return float(np.percentile(val_scores, 100 * (1 - keep)))
