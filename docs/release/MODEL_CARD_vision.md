# Model card (DRAFT): strawberry pest vision model, production run K2

Status: **DRAFT**, written 2026-11-10 from the vision block's own files. Not reviewed by JH Biotech. "Not recorded" = not found in the files listed under Sources.

## Suggested Hugging Face front-matter

```yaml
---
license: other            # OWNER DECISION: 69% of training photos are CC-BY-NC (README.md); not "mit"/"apache-2.0"
license_name: owner-decision-pending
base_model: imageomics/bioclip-2
library_name: open_clip
pipeline_tag: image-classification
tags: [strawberry, pest, agriculture, bioclip, inaturalist]
---
```

## Identity

| Field | Value | Source |
|---|---|---|
| Run name | `20261025-004148_bioclip2_k2_bioclip_ft_large` | `readlink -f strawberry-vision/runs/production`; `model_card.json → run` |
| Model family | `bioclip2` (BioCLIP 2 `hf-hub:imageomics/bioclip-2`, ViT-L/14, 304M visual params), fine-tuned, run K2 | `model_card.json → model`; `DEPENDENCIES.md` D7; `docs/TAXONOMY.md` |
| Weights file | `runs/<run>/model.pt`, 1,216,025,739 bytes (≈1.22 GB) | `ls -l`, 2026-11-10 |
| Card created | 2026-10-25T11:39:59.642942 | `model_card.json → created` |
| Version / git commit | not recorded (repo has no commits by design) | |

## Classes (19)

From `model_card.json → classes`: `strawberry_spider_mite`, `strawberry_lygus_damage`, `strawberry_aphids`, `strawberry_thrips`, `strawberry_whiteflies`, `strawberry_spotted_wing_drosophila`, `strawberry_slug_snail_damage`, `strawberry_earwig_damage`, `strawberry_leafrollers`, `strawberry_armyworms`, `strawberry_cutworms`, `strawberry_corn_earworm`, `strawberry_loopers`, `strawberry_root_weevils`, `strawberry_spittlebugs`, `strawberry_pillbugs_sowbugs`, `strawberry_other_invertebrate`, `strawberry_healthy`, `strawberry_not_invertebrate`.

- Special labels: healthy = `strawberry_healthy`; out of scope = `strawberry_not_invertebrate`; other = `strawberry_other_invertebrate` (`model_card.json`).
- Look-alike groups: caterpillars (leafrollers, armyworms, cutworms, corn earworm, loopers); small sap-feeders (aphids, whiteflies, spider mite, thrips) (`model_card.json → groups`).
- Whiteflies are recognised but out of advisory scope (decision D1); taxonomy is **PROPOSED, not approved by JH Biotech** (`strawberry-vision/docs/TAXONOMY.md`).

## Input recipe (`model_card.json`)

`image_size` 224, `resize` "crop", `crop_scale_min` 0.35, `photo_size` "large" (iNaturalist large photos), `test_size` 224, `min_side` 128 px, `aux` {} (no auxiliary heads recorded in this card).

## Decision thresholds (`model_card.json`)

| Gate | Value |
|---|---|
| Temperature | 0.7958 |
| Abstention threshold τ | 0.1981 (chosen on validation: ≥95% of accepted predictions correct; `report.md`) |
| Familiarity gate (kNN) | k = 10, keep = 0.95, threshold = 0.6999 (bank: `knn_bank.pt`) |
| Blur gate (Laplacian variance) | soft 54.61, hard 9.99 |

## Metrics (as recorded in `runs/production/report.md`)

| split | images | accuracy | macro recall | top-3 | look-alike group acc. | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9503 | 0.9532 | 0.9735 | 0.9878 | 0.0184 | 0.9499 | 0.9674 |
| test | 3226 | 0.9712 | 0.972 | 0.9932 | 0.9823 | 0.0227 | 0.9547 | 0.989 |
| test_context | 206 | 0.8738 | 0.8949 | 0.9417 | 0.8981 | 0.0536 | 0.932 | 0.901 |
| test_context_visible | 167 | 0.9641 | 0.9618 | 1.0 | 0.982 | 0.0367 | 0.988 | 0.9636 |

- `test_context` = strawberry-context photos; `test_context_visible` = those where a reviewer could see the pest.
- Test accuracy by source: iNaturalist 0.968 (2877 images), Kaggle Afzaal 0.9971 (349).
- Weakest test recalls: aphids 0.9104, leafrollers 0.9302 (per-class table in `report.md`).
- Unsupported photos (`ood_report.md`, τ = 0.1981): cyclamen/broad mite set 40 photos, 35% abstained, 26 confidently labelled (mostly spider mite / whiteflies); reed gall mite 179 photos, 95% abstained; look-alike non-target caterpillars 31 photos, 42% abstained, 18 confidently labelled.
- No metrics on JH Biotech field photos: not recorded.

## Training data and licences (`DEPENDENCIES.md`, `strawberry-vision/README.md`)

| Source | Use | Licence |
|---|---|---|
| iNaturalist (D4, D6), research grade (+ needs-ID whitefly top-up, train only) | 17 pest classes + healthy | Per photo CC0 / CC-BY / **CC-BY-NC**; attribution stored per image; `commercial_ok` marks CC0/CC-BY |
| iNaturalist (D5), beneficials/other invertebrates | `strawberry_other_invertebrate` | Per photo, as D4 |
| Kaggle "Strawberry Disease Detection Dataset", Afzaal et al. 2021 (Sensors 21, 6565) | `strawberry_not_invertebrate` | Kaggle lists "Unknown"; authors allow use with citation; web-collected → `commercial_ok=false` |
| BioCLIP 2 backbone (D7) | Pretrained weights | Model card MIT; trained on TreeOfLife-200M (mixed image licences) |

**Commercial caveat:** 69% of training images are CC-BY-NC (README); D4 note: 10,300 of 14,948 images. Review licences before commercial use, or retrain with `python -m sv train --commercial-only` or on JH's own photos.

## Intended use

Capstone demo: a grower photo → which supported strawberry invertebrate pest is most likely visible, with confidence, look-alike group, `target_type` and a note, feeding the RAG advice block. Decision support only.

## Out of scope

- Diagnosing diseases (the 7 Afzaal diseases are a rejection class and are never named).
- Attributing damage to a cause (`damage_suspected/confirmed` have no data yet; `TAXONOMY.md`).
- Crops other than strawberry; pests not in the 19 classes (e.g. cyclamen mite: too few images).
- Commercial deployment without licence review.

## Limitations

- **A prediction is not a diagnosis.** A pest label means the organism is likely visible, not that it caused the damage.
- Trained mostly on curated iNaturalist close-ups; strawberry field photos score lower (test_context macro recall 0.8949 vs test 0.972). No JH field-photo evaluation yet.
- Small pests (aphids, thrips, spider mites, whiteflies) are confused with each other; unsupported mites are often confidently labelled spider mite or whiteflies (`ood_report.md`).
- `strawberry_healthy` is mostly wild *Fragaria* plants and means "no supported pest recognised", not verified healthy tissue.
- Taxonomy is proposed until JH Biotech approves it.

## How it is served

- `sv serve` (standard-library HTTP), CPU, `http://127.0.0.1:8030/vision`; started by `scripts/start_vision.sh` + `scripts/start_watchdog.sh` (`strawberry-vision/README.md`). No public URL.
- Called by the RAG block's `/analyze`; response follows `strawberry-rag/contracts/vision_response.schema.json`.
- Inference needs no internet, account or API key (`DEPENDENCIES.md`).

## Sources (all under `strawberry-project/strawberry-vision/` unless noted)

`runs/production/model_card.json`, `runs/production/report.md`, `runs/production/ood_report.md`, `README.md`, `DEPENDENCIES.md`, `docs/TAXONOMY.md`.
