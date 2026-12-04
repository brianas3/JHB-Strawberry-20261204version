"""Champion/challenger retraining: train a new model and promote it only if it is not worse.

    python -m sv retrain [--model NAME]      # default: the production run's model + recipe (size, photos, aux)
    python -m sv gate CHALLENGER_RUN          # decide for an already trained + evaluated run

0. validate the manifest and split (`sv validate`); stop if there are errors;
1. train the challenger on the current train split;
2. evaluate the challenger, and re-evaluate the current production model on the *same* current splits in a
   temporary shadow folder (runs/.gate-*/): the live run's card, bank, threshold and reports are never touched
   unless the challenger replaces it. Run the unsupported-photo test for both;
3. decide on **validation** only, on the classes **both** models have (so adding a class is compared fairly):
   - val macro recall ≥ production's − RECALL_TOLERANCE,
   - and, as a safety veto (it can only block a promotion, never tune anything), the share of unsupported photos
     labelled confidently is not higher than production's + OOD_TOLERANCE.
   Test and test_context numbers are computed and logged for both, never used to decide (PLAN #12, 2026-11-10;
   until then the gate compared test macro recall and test_context accuracy);
4. promotion = an atomic switch of the runs/production link.

Every decision is appended to runs/retrain_log.jsonl.
"""
from __future__ import annotations

import json
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

from .common import RUNS, append_jsonl
from .evaluate import evaluate_run, promote
from .train import train

RECALL_TOLERANCE = 0.005
OOD_TOLERANCE = 0.0


def _macro(per_class: dict, classes: set[str]) -> float | None:
    rec = [v["recall"] for c, v in per_class.items() if c in classes and v["support"]]
    return round(sum(rec) / len(rec), 4) if rec else None


def shared_metrics(run_dir: Path, classes: set[str]) -> dict:
    """Val macro recall (decides), test macro recall and test_context accuracy (reported), unsupported-photo
    confident rate (veto), on the given classes, from the reports in run_dir."""
    r = json.loads((run_dir / "report.json").read_text())
    ctx = [(v["recall"], v["support"]) for c, v in r["test_context"].get("per_class", {}).items()
           if c in classes and v["support"]]
    ood_path = run_dir / "ood_report.json"
    ood = None
    if ood_path.exists():
        sets = json.loads(ood_path.read_text())["sets"]
        ood = round(sum(s["confidently_assigned"] for s in sets.values()) / max(sum(s["photos"] for s in sets.values()), 1), 4)
    return {"val_macro_recall": _macro(r["val"].get("per_class", {}), classes),
            "test_macro_recall": _macro(r["test"].get("per_class", {}), classes),
            "test_context_accuracy": round(sum(a * n for a, n in ctx) / sum(n for _, n in ctx), 4) if ctx else None,
            "unsupported_confident_rate": ood,
            "classes_compared": sum(1 for c, v in r["val"].get("per_class", {}).items() if c in classes and v["support"])}


def decide(new: dict, old: dict) -> dict:
    """The gate's checks: validation recall, plus the unsupported-photo veto. Test numbers are not looked at."""
    return {
        "val_recall": (new["val_macro_recall"] or 0) >= (old["val_macro_recall"] or 0) - RECALL_TOLERANCE,
        "unsupported": new["unsupported_confident_rate"] is None or old["unsupported_confident_rate"] is None
        or new["unsupported_confident_rate"] <= old["unsupported_confident_rate"] + OOD_TOLERANCE,
    }


def _shadow(prod: str) -> Path:
    """A temporary folder that reads the production weights and config but receives every evaluation output."""
    shadow = Path(tempfile.mkdtemp(prefix=".gate-", dir=RUNS)) / prod
    shadow.mkdir()
    for name in ("model.pt", "config.json"):
        (shadow / name).symlink_to((RUNS / prod / name).resolve())
    return shadow


CHAMPION_REEVAL = "champion_reeval"      # where a no-promote gate keeps production's re-evaluation, in the challenger


def _keep_shadow(shadow: Path, challenger: str) -> None:
    """Copy production's re-evaluation (reports, predictions, card, bank) next to the challenger, with links to the
    production weights, so both can be compared and re-run later (e.g. `sv jh-eval --run CHALLENGER/champion_reeval`)."""
    dst = RUNS / challenger / CHAMPION_REEVAL
    dst.mkdir(exist_ok=True)
    for p in shadow.iterdir():
        if p.is_symlink():
            (dst / p.name).unlink(missing_ok=True)
            (dst / p.name).symlink_to(p.resolve())
        elif p.is_file():
            shutil.copy2(p, dst / p.name)


def gate(cfg: dict, challenger: str, allow_promote: bool = True) -> dict:
    """allow_promote=False (experiments): every check runs and is logged, production's re-evaluation is kept in
    RUNS/CHALLENGER/champion_reeval, and the runs/production link is never touched."""
    from .ood import ood_report
    new_full = evaluate_run(cfg, challenger)
    ood_report(cfg, challenger)
    prod_link = RUNS / "production"
    if not prod_link.exists():
        if allow_promote:
            promote(challenger)
        entry = {"promoted": allow_promote, "reason": "no production model yet", "challenger": new_full}
    else:
        prod = prod_link.resolve().name
        shadow = _shadow(prod)
        try:
            old_full = evaluate_run(cfg, prod, out_dir=shadow)
            ood_report(cfg, str(shadow))
            cls = lambda d: set(json.loads((d / "config.json").read_text())["classes"])  # noqa: E731
            shared = cls(RUNS / challenger) & cls(RUNS / prod)
            new, old = shared_metrics(RUNS / challenger, shared), shared_metrics(shadow, shared)
            if not allow_promote:
                _keep_shadow(shadow, challenger)
        finally:
            shutil.rmtree(shadow.parent, ignore_errors=True)
        checks = decide(new, old)
        ok = all(checks.values())
        if ok and allow_promote:
            promote(challenger)
        entry = {"promoted": ok and allow_promote, "decided_on": "validation (test numbers reported only)",
                 "reason": ("all checks passed" if ok else
                            "failed: " + ", ".join(k for k, v in checks.items() if not v))
                 + ("" if ok and allow_promote else "; production kept unchanged"),
                 "checks": checks, "shared_classes": len(shared), "challenger_shared": new, "production_shared": old,
                 "challenger": new_full, "production_reevaluated": old_full,
                 "new_classes": sorted(cls(RUNS / challenger) - cls(RUNS / prod))}
    if not allow_promote:
        entry |= {"dry_run": True, "would_promote": entry.get("reason", "").startswith("all checks passed")}
    entry = {"at": datetime.now().isoformat(), "run": challenger} | entry
    append_jsonl(RUNS / "retrain_log.jsonl", [entry])
    return entry


def production_recipe() -> dict:
    """train() keyword arguments that reproduce the production run (model, input size, data recipe, aux heads)."""
    conf = json.loads((RUNS / "production" / "config.json").read_text())
    kw = {"model_name": conf["model"], "image_size": conf["image_size"]}
    for k in ("resize", "crop_scale_min", "photo_size"):
        if k in conf:
            kw[k] = conf[k]
    if conf.get("aux"):
        kw["aux"] = list(conf["aux"])
    if conf.get("frozen_backbone"):
        kw["freeze_backbone"] = True
    return kw


def retrain(cfg: dict, model: str | None = None, allow_promote: bool = True, tag: str = "", gpu: int | None = None,
            epochs: int | None = None) -> dict:
    """model=None retrains the production recipe (e.g. on JH photos); a name trains that model's defaults.
    A failure anywhere (validation, training, evaluation) raises before `promote`, so production stays as it was.
    allow_promote=False: an experiment; the gate runs and logs but never promotes."""
    from .validate import validate
    check = validate(cfg)
    if check["errors"]:
        raise RuntimeError(f"manifest validation failed ({check['errors']} errors, see data/validation_report.json); "
                           "not training on it")
    kw = {"model_name": model} if model else (production_recipe() if (RUNS / "production").exists()
                                              else {"model_name": "convnext"})
    run = train(cfg, **kw, tag=tag, gpu=gpu, epochs=epochs)["run"]
    return gate(cfg, run, allow_promote=allow_promote)
