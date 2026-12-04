"""Command-line entry point: python -m sv <command>.

    collect-inat [--update] [--only LABEL]  iNaturalist photos (+ nymph top-up: stage_topup)
    collect-host · fetch-annotations      host-plant context photos · Life Stage per observation → data/inat/, data/raw/inat/
    import-kaggle                 Afzaal strawberry-disease zip → data/raw/afzaal/
    import-folder DIR --source jh labelled photos (JH, growers) → data/raw/<source>/
    manifest                      all sources → data/manifest.csv (+ quality checks)
    split                         stable group-aware train/val/test → split column
    validate                      manifest + split checks (crop, labels, target types, leakage)
    contact-sheet LABEL           grid images for visual review → data/review/
    train --model baseline|convnext
    evaluate RUN [--out DIR]      live-equivalent report + model card for a run (DIR: leave the run untouched)
    jh-eval [--run RUN] [--check-live URL]   live model on JH's Dropbox photos → reports/jh_field_eval_<date>.*
    predict IMAGE [--run RUN]     JSON in the vision_response contract
    compare RUN RUN… / promote RUN    pick and publish a model (runs/production)
    retrain [--model convnext]    champion/challenger: promote only if not worse
    serve [--port 8030]           HTTP endpoint POST /vision for the RAG block
    multicrop RUN collect|collect-features|select|report|apply   multi-crop fallback experiment (sv/experiments/multicrop.py)
    croprej RUN                   crop-level rejectors for that fallback (sv/experiments/croprej.py)
"""
from __future__ import annotations

import argparse
import json
import logging
import sys


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="sv")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("collect-inat")
    s.add_argument("--update", action="store_true", help="only observations newer than the last run")
    s.add_argument("--max-new", type=int, default=200, help="per class, with --update")
    s.add_argument("--no-download", action="store_true")
    s.add_argument("--only", action="append", help="collect only this class (repeatable)")
    s = sub.add_parser("download-inat")
    s.add_argument("--size", help="another iNaturalist photo size, e.g. large (1024 px) → data/raw/inat_large/")
    s.add_argument("--manifest-only", action="store_true", help="only photos that are in data/manifest.csv")
    s = sub.add_parser("collect-host", help="context photos whose host-plant field is strawberry (inat.host_context)")
    s.add_argument("--no-download", action="store_true")
    sub.add_parser("fetch-annotations", help="iNaturalist Life Stage annotation of every observation")
    sub.add_parser("import-kaggle")
    s = sub.add_parser("import-folder", help="labelled photos (e.g. JH): <dir>/<label>/*.jpg or <dir>/labels.csv")
    s.add_argument("folder")
    s.add_argument("--source", required=True, help="short name, e.g. jh")
    s.add_argument("--label-status", default="confirmed")
    s.add_argument("--license", default="jh-internal")
    s.add_argument("--allow-ungrouped", action="store_true",
                   help="accept photos without a field/plot/visit group (each becomes its own group)")
    sub.add_parser("manifest")
    sub.add_parser("split")
    sub.add_parser("validate", help="manifest + split checks → data/validation_report.json (exit 1 on errors)")
    s = sub.add_parser("contact-sheet")
    s.add_argument("label")
    s.add_argument("--context", action="store_true", help="only strawberry-context images")
    s.add_argument("--n", type=int, default=48)
    s = sub.add_parser("train")
    s.add_argument("--model", required=True, choices=["baseline", "convnext", "convnext_small", "convnext_small_mt",
                                                      "convnext_small_22k", "bioclip2"])
    s.add_argument("--epochs", type=int)
    s.add_argument("--image-size", type=int, help="default: config image_size")
    s.add_argument("--commercial-only", action="store_true", help="train only on cc0/cc-by images")
    s.add_argument("--gpu", type=int, help="GPU index (default: the one with most free memory)")
    s.add_argument("--resize", choices=["crop", "pad"], help="crop (default) or pad the photo to a square")
    s.add_argument("--crop-scale-min", type=float, help="smallest RandomResizedCrop area (default 0.35)")
    s.add_argument("--photo-size", choices=["medium", "large"], help="iNaturalist photo size (default medium)")
    s.add_argument("--aux", help="auxiliary heads, comma-separated: taxon,group,life_stage (Net models only)")
    s.add_argument("--freeze-backbone", action="store_true", help="linear probe: train only the heads")
    s.add_argument("--tag", default="", help="suffix of the run name")
    s = sub.add_parser("evaluate")
    s.add_argument("run")
    s.add_argument("--out", help="write card, bank, report and predictions to this folder instead of the run's own "
                                 "(re-evaluate a live run without changing it)")
    s.add_argument("--as-deployed", action="store_true",
                   help="with --out: apply the run's own card and familiarity bank to the photos of its published "
                        "evaluation (what the live service does; nothing re-chosen)")
    s = sub.add_parser("ood", help="behaviour on unsupported photos (abstain vs confident)")
    s.add_argument("--run")
    s = sub.add_parser("benchmark", help="model size and inference speed (CPU, GPU)")
    s.add_argument("runs", nargs="+")
    s = sub.add_parser("derive", help="a candidate with RUN's weights and another evaluation size (E4)")
    s.add_argument("run")
    s.add_argument("--test-size", type=int, required=True)
    s = sub.add_parser("compare")
    s.add_argument("runs", nargs="+")
    s = sub.add_parser("promote")
    s.add_argument("run")
    s = sub.add_parser("retrain", help="train a challenger; promote only if not worse than production")
    s.add_argument("--model", choices=["baseline", "convnext", "convnext_small", "convnext_small_mt",
                                        "convnext_small_22k", "bioclip2"],
                   help="default: the production run's model and recipe")
    s.add_argument("--no-promote", action="store_true",
                   help="experiment: run and log the gate, keep production's re-evaluation, never promote")
    s.add_argument("--tag", default="", help="suffix of the run name")
    s.add_argument("--gpu", type=int)
    s.add_argument("--epochs", type=int, help="default: the model's setting (document any change)")
    s = sub.add_parser("gate", help="champion/challenger decision for a trained run")
    s.add_argument("run")
    s.add_argument("--no-promote", action="store_true")
    s = sub.add_parser("predict")
    s.add_argument("images", nargs="+")
    s.add_argument("--run", help="run directory name (default: runs/production)")
    s = sub.add_parser("multicrop", help="multi-crop fallback: collect (GPU) → select (val) → report → apply")
    s.add_argument("run")
    s.add_argument("action", choices=["collect", "collect-features", "select", "report", "apply"])
    s.add_argument("--gpu", type=int)
    s.add_argument("--only", help="collect: comma-separated sets (val,test,test_context,ood_…)")
    s = sub.add_parser("croprej", help="crop-level rejectors for the multi-crop fallback (experiment)")
    s.add_argument("run")
    s = sub.add_parser("jh-eval", help="live model on the clean JH Dropbox photos (data/jh_dropbox/manifest.csv)")
    s.add_argument("--run", help="run directory name (default: runs/production)")
    s.add_argument("--device", default="cpu", help="cpu (default, like the service) or cuda:0")
    s.add_argument("--check-live", metavar="URL", help="also POST every photo to this /vision URL and compare")
    s.add_argument("--date", help="report date in the file name (default: today)")
    s.add_argument("--tag", default="", help="suffix of the report name (e.g. for another run)")
    s = sub.add_parser("retrain-report", help="side-by-side report of a `retrain --no-promote` experiment")
    s.add_argument("run")
    s.add_argument("--date", help="report date in the file name (default: today)")
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=8030)
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--run", help="serve this run instead of runs/production (e.g. an end-to-end comparison)")
    args = p.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s",
                        datefmt="%H:%M:%S")
    from .common import load_config
    cfg = load_config()
    out = None
    if args.cmd == "collect-inat":
        from .inat import collect
        out = collect(cfg, update=args.update, max_new_per_class=args.max_new, download=not args.no_download,
                      only=args.only)
    elif args.cmd == "download-inat":
        from .inat import download_photos
        ids = None
        if args.manifest_only:
            from .common import MANIFEST, read_csv
            ids = {r["image_id"].removeprefix("inat-") for r in read_csv(MANIFEST) if r["source"] == "inaturalist"}
        out = download_photos(size=args.size, only_photo_ids=ids)
    elif args.cmd == "collect-host":
        from .inat import collect_host_context
        out = collect_host_context(cfg, download=not args.no_download)
    elif args.cmd == "fetch-annotations":
        from .inat import fetch_annotations
        out = fetch_annotations(cfg)
    elif args.cmd == "import-kaggle":
        from .kaggle import import_afzaal
        out = import_afzaal(cfg)
    elif args.cmd == "import-folder":
        from .importer import import_folder
        out = import_folder(cfg, args.folder, args.source, args.label_status, args.license,
                            allow_ungrouped=args.allow_ungrouped)
    elif args.cmd == "manifest":
        from .manifest import build
        out = build(cfg)
    elif args.cmd == "split":
        from .split import assign
        out = assign(cfg)
    elif args.cmd == "validate":
        from .validate import validate
        out = validate(cfg)
        if out["errors"]:
            print(json.dumps(out, indent=2))
            return 1
    elif args.cmd == "contact-sheet":
        from .review import contact_sheet
        out = contact_sheet(args.label, n=args.n, context=args.context)
    elif args.cmd == "train":
        from .train import train
        out = train(cfg, args.model, epochs=args.epochs, commercial_only=args.commercial_only, gpu=args.gpu,
                    image_size=args.image_size, resize=args.resize, crop_scale_min=args.crop_scale_min,
                    photo_size=args.photo_size, aux=args.aux.split(",") if args.aux else None,
                    freeze_backbone=args.freeze_backbone, tag=args.tag)
    elif args.cmd == "evaluate":
        from .evaluate import evaluate_run
        out = evaluate_run(cfg, args.run, out_dir=args.out, as_deployed=args.as_deployed)
    elif args.cmd == "ood":
        from .ood import ood_report
        out = ood_report(cfg, args.run)
    elif args.cmd == "benchmark":
        from .benchmark import benchmark
        out = benchmark(args.runs)
    elif args.cmd == "derive":
        from .evaluate import derive
        out = {"run": derive(args.run, args.test_size)}
    elif args.cmd == "compare":
        from .evaluate import compare
        out = compare(args.runs)
    elif args.cmd == "promote":
        from .evaluate import promote
        out = promote(args.run)
    elif args.cmd == "retrain":
        from .retrain import retrain
        out = retrain(cfg, args.model, allow_promote=not args.no_promote, tag=args.tag, gpu=args.gpu,
                      epochs=args.epochs)
    elif args.cmd == "gate":
        from .retrain import gate
        out = gate(cfg, args.run, allow_promote=not args.no_promote)
    elif args.cmd == "predict":
        from .predict import Predictor
        pred = Predictor(args.run)
        out = [pred.predict_path(x) for x in args.images]
    elif args.cmd == "multicrop":
        from .experiments import multicrop
        out = {"collect": lambda: multicrop.collect(cfg, args.run, args.gpu, args.only.split(",") if args.only else None),
               "collect-features": lambda: multicrop.collect_features(cfg, args.run, args.gpu,
                                                                      args.only.split(",") if args.only else None),
               "select": lambda: multicrop.select(cfg, args.run), "report": lambda: multicrop.report(cfg, args.run),
               "apply": lambda: multicrop.apply(args.run)}[args.action]()
    elif args.cmd == "croprej":
        from .experiments.croprej import run as croprej_run
        out = croprej_run(cfg, args.run)
    elif args.cmd == "jh-eval":
        from .jh_eval import jh_eval
        out = jh_eval(args.run, device=args.device, check_live=args.check_live, day=args.date, tag=args.tag)
    elif args.cmd == "retrain-report":
        from .experiments.retrain_report import retrain_report
        out = retrain_report(args.run, day=args.date)
    elif args.cmd == "serve":
        from .serve import serve
        serve(args.host, args.port, args.run)
    if out is not None:
        print(json.dumps(out, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
