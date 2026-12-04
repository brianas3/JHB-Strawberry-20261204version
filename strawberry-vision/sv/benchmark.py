"""Model size and single-photo inference speed: `python -m sv benchmark RUN [RUN…]` → runs/benchmark.md.

Times the full predict path (decode, photo gate, resize, model with flip-TTA, softmax) on 30 real test
photos, after 3 warm-up calls, on CPU and, when available, GPU. The shared server's load varies, so
treat the numbers as indicative.
"""
from __future__ import annotations

import json
import time

import torch

from .common import MANIFEST, RUNS, read_csv
from .predict import Predictor

N, WARMUP = 30, 3


def benchmark(runs: list[str]) -> list[dict]:
    paths = [r["path"] for r in read_csv(MANIFEST) if r["split"] == "test"][:N + WARMUP]
    out = []
    for run in runs:
        row = {"run": run}
        for device in ["cpu"] + (["cuda"] if torch.cuda.is_available() else []):
            p = Predictor(run, device=device)
            for x in paths[:WARMUP]:
                p.predict_path(x)
            if device == "cuda":
                torch.cuda.synchronize()
            t = time.perf_counter()
            for x in paths[WARMUP:]:
                p.predict_path(x)
            if device == "cuda":
                torch.cuda.synchronize()
            row[f"{device}_ms_per_photo"] = round((time.perf_counter() - t) / N * 1000, 1)
            row["params_millions"] = round(sum(q.numel() for q in p.model.parameters()) / 1e6, 2)
            row["weights_mb"] = round((RUNS / run / "model.pt").stat().st_size / 1e6, 1)
            row["image_size"] = p.card["image_size"]
        out.append(row)
    lines = ["# Model size and inference speed", "", f"{N} test photos per model, full predict path, after warm-up. "
             f"CPU threads: {torch.get_num_threads()} (shared server).", "",
             "| run | params (M) | weights (MB) | input px | CPU ms/photo | GPU ms/photo |", "|---|---|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r['run']} | {r['params_millions']} | {r['weights_mb']} | {r['image_size']} | "
                     f"{r['cpu_ms_per_photo']} | {r.get('cuda_ms_per_photo', '-')} |")
    (RUNS / "benchmark.md").write_text("\n".join(lines) + "\n")
    (RUNS / "benchmark.json").write_text(json.dumps(out, indent=2))
    return out
