"""Afzaal et al. (2021) strawberry-disease dataset → out-of-scope class.

The zip (data/downloads/afzaal_strawberry_disease.zip) has train/val/test folders of
7 diseases, plus "Test Disease Severity Level", which repeats test images and is skipped.
Every image becomes label `strawberry_not_invertebrate`. The disease name is kept in
`taxon`, so per-disease behaviour can still be inspected.

Provenance: the authors collected the images from the web (Bugwood, extension sites,
stock sites…; see Dataset.txt in the zip). Their Kaggle page grants use and modification
with citation, but third-party copyrights remain, so `commercial_ok` is false.
"""
from __future__ import annotations

import re
import zipfile

from .common import DATA, append_jsonl, log, read_jsonl

ZIP = DATA / "downloads" / "afzaal_strawberry_disease.zip"
RAW = DATA / "raw" / "afzaal"
INDEX = DATA / "afzaal" / "images.jsonl"
FOLDERS = ("train", "val", "test")
PLANT_PART = {"angular_leafspot": "leaf", "leaf_spot": "leaf", "powdery_mildew_leaf": "leaf",
              "anthracnose_fruit_rot": "fruit", "gray_mold": "fruit", "powdery_mildew_fruit": "fruit",
              "blossom_blight": "flower"}
CITATION = ("Afzaal, U.; Bhattarai, B.; Pandeya, Y.R.; Lee, J. An Instance Segmentation Model for "
            "Strawberry Diseases Based on Mask R-CNN. Sensors 2021, 21, 6565")


def import_afzaal(cfg: dict) -> dict:
    if not ZIP.exists():
        raise FileNotFoundError(f"{ZIP} missing; download it first (see DEPENDENCIES.md D3)")
    label = cfg["kaggle_afzaal"]["label"]
    done = {r["source_id"] for r in read_jsonl(INDEX)}
    RAW.mkdir(parents=True, exist_ok=True)
    rows = []
    with zipfile.ZipFile(ZIP) as z:
        for name in z.namelist():
            folder = name.split("/")[0]
            if folder not in FOLDERS or not name.lower().endswith(".jpg"):
                continue
            stem = name.rsplit("/", 1)[-1].rsplit(".", 1)[0]
            disease = re.sub(r"\d+$", "", stem)
            source_id = f"{folder}/{stem}"
            if source_id in done:
                continue
            dest = RAW / f"{folder}__{stem}.jpg"
            dest.write_bytes(z.read(name))
            rows.append({"source_id": source_id, "path": str(dest.relative_to(DATA.parent)), "label": label,
                         "disease": disease, "plant_part": PLANT_PART.get(disease, "unknown"),
                         "original_split": folder, "license": "afzaal-kaggle-permission",
                         "commercial_ok": False, "attribution": CITATION,
                         "url": "https://www.kaggle.com/datasets/usmanafzaal/strawberry-disease-detection-dataset"})
    append_jsonl(INDEX, rows)
    total = read_jsonl(INDEX)
    by = {}
    for r in total:
        by[r["disease"]] = by.get(r["disease"], 0) + 1
    log.info("afzaal: %d new, %d total", len(rows), len(total))
    return {"new": len(rows), "total": len(total), "by_disease": by}
