"""How the model behaves on photos it does not support: `python -m sv ood [--run RUN]` → runs/<run>/ood_report.{json,md}.

A confidence threshold is not an unknown-class detector. This measures how often each kind of
unsupported photo is abstained on (confidence < τ) versus confidently assigned to a supported class.
It uses only photos already on disk, never trained on:

* A. unsupported strawberry pest: broad/cyclamen mite (UC IPM names them; too few photos to train a class);
* B. off-topic invertebrate: reed-gall mite (Steneotarsonemus phragmitidis) galls on reeds, excluded from training;
* C. look-alike non-target caterpillars: named Noctuinae genera that are neither cutworms nor armyworms
  (excluded from the cutworm class). These are the hardest case: a pest-looking caterpillar of another species.
"""
from __future__ import annotations

import json
from collections import Counter

from .common import DATA, MANIFEST, read_csv, read_jsonl, write_text_atomic
from .inat import photo_path
from .predict import Predictor

TRADEOFF_THRESHOLDS = [0.5, 0.6, 0.7, 0.74, 0.8, 0.85, 0.9, 0.95]
NOT_TARGET_NOCTUIDS = {"Kocakina", "Orthosia", "Eupsilia", "Phosphila", "Melanchra", "Brithys", "Lacanobia",
                       "Diaphone", "Papaipema", "Agnorisma", "Phlogophora", "Crocigrapha", "Trichordestra",
                       "Orthodes", "Apamea", "Callopistria"}


def _sets(cfg: dict) -> dict[str, list]:
    photos = read_jsonl(DATA / "inat" / "photos.jsonl")
    unsupported = [r["path"] for r in read_csv(MANIFEST) if r["label"] == "strawberry_cyclamen_mite"]
    reed = [str(photo_path(r["photo_id"])) for r in photos if r["taxon"] == "Steneotarsonemus phragmitidis"]
    noct = sorted({str(photo_path(r["photo_id"])) for r in photos
                   if r["label"] == "strawberry_cutworms" and (r["taxon"] or "").split(" ")[0] in NOT_TARGET_NOCTUIDS})
    return {"A_unsupported_pest_cyclamen_broad_mite": unsupported,
            "B_off_topic_reed_gall_mite": reed,
            "C_lookalike_non_target_caterpillars": noct}


def ood_report(cfg: dict, run: str | None = None) -> dict:
    """run: a run name, or a folder path (sv.retrain's shadow copy of production); the reports go to that folder."""
    pred = Predictor(run)
    out = {"run": pred.card["run"], "threshold": pred.card["threshold"], "sets": {}}
    for name, paths in _sets(cfg).items():
        results = [pred.predict_path(DATA.parent / p) for p in paths if (DATA.parent / p).exists()]   # any cwd
        ok = [r for r in results if r["image_ok"]]
        abstain = [r for r in ok if r["abstain"]]
        confident = [r for r in ok if not r["abstain"]]
        out["sets"][name] = {
            "photos": len(results), "rejected_by_photo_gate": len(results) - len(ok),
            "abstained": len(abstain), "confidently_assigned": len(confident),
            "abstain_rate": round((len(results) - len(ok) + len(abstain)) / max(len(results), 1), 3),
            "confident_predictions": dict(Counter(r["label"] for r in confident).most_common()),
            "group_of_confident": dict(Counter((r.get("group") or {}).get("name", "-") for r in confident)),
            "confidences": [r["confidence"] if r["image_ok"] else 0.0 for r in results]}
    run_dir = pred.dir
    # Trade-off for choosing τ by error cost: coverage/accuracy on validation (where τ is chosen) versus the
    # share of unsupported photos that would still get a confident label.
    val = read_csv(run_dir / "predictions_val.csv")
    out["tradeoff"] = []
    for t in sorted(set(TRADEOFF_THRESHOLDS) | {out["threshold"]}):       # always includes the card's τ
        acc = [r for r in val if float(r["confidence"]) >= t]
        row = {"threshold": t, "val_coverage": round(len(acc) / len(val), 3),
               "val_accepted_accuracy": round(sum(r["label"] == r["predicted"] for r in acc) / max(len(acc), 1), 3)}
        for name, sset in out["sets"].items():
            row[name] = round(sum(c >= t for c in sset["confidences"]) / max(len(sset["confidences"]), 1), 3)
        out["tradeoff"].append(row)
    write_text_atomic(run_dir / "ood_report.json", json.dumps(out, indent=2))
    lines = [f"# Unsupported photos — `{out['run']}` (τ = {out['threshold']})", "",
             "Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a "
             "supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.", "",
             "| set | photos | abstained | confidently assigned | most common confident labels |", "|---|---|---|---|---|"]
    for name, s in out["sets"].items():
        top = ", ".join(f"{k.replace('strawberry_', '')} {v}" for k, v in list(s["confident_predictions"].items())[:4])
        lines.append(f"| {name} | {s['photos']} | {s['abstain_rate']:.0%} | {s['confidently_assigned']} | {top} |")
    names = list(out["sets"])
    lines += ["", "## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)", "",
              "| τ | val coverage | val accepted accuracy | " + " | ".join(n.split("_", 1)[0] + " confident" for n in names)
              + " |", "|---|---|---|" + "---|" * len(names)]
    for row in out["tradeoff"]:
        lines.append(f"| {row['threshold']} | {row['val_coverage']} | {row['val_accepted_accuracy']} | "
                     + " | ".join(f"{row[n]:.0%}" for n in names) + " |")
    lines += ["", "The trade-off columns count softmax confidence ≥ τ only, before the familiarity gate; the table above "
                  "is what the service answers (gate included). The card's τ is always one of the rows."]
    lines += ["", f"τ = {out['threshold']} is the validation choice (≥ 95% of accepted predictions correct). Raising τ "
                  "trades coverage of supported pests for fewer confident labels on unsupported photos; the right "
                  "point depends on JH's cost of a wrong spray recommendation versus an expert referral."]
    write_text_atomic(run_dir / "ood_report.md", "\n".join(lines) + "\n")
    return out
