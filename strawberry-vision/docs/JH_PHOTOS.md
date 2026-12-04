# JH Biotech Dropbox photos (shared 2026-11-06)

Status 2026-11-10: catalogued only. Nothing has been imported into `data/manifest.csv`, trained on or evaluated. The
content tags and duplicate verdicts are the assistant's visual review, **to be confirmed by JH**.

## Where things are

| What | Path (under `strawberry-vision/`) |
|---|---|
| Original zip (70 MB, sha256 `4d7934251ee3…d45376`, same as the 2026-11-06 download) | `data/jh_dropbox/jh.zip` |
| Extracted copy, JH's folder names unchanged | `data/jh_dropbox/extracted/{Insect Pests,Diseases,Stress}/…` |
| One row per image | `data/jh_dropbox/manifest.csv` |
| Counts | `data/jh_dropbox/summary.json` |
| Contact sheets (≤16 numbered images each) + index | `data/jh_dropbox/contact_sheets/{insect_pests,diseases,stress}_NN.jpg`, `index.csv` |
| Near-duplicate pair sheets | `data/jh_dropbox/contact_sheets/dup_pairs_NN.jpg` |
| Visual review inputs | `data/jh_dropbox/content_review.csv` (content type, life stage, notes), `dup_review.csv` (verdict per candidate pair) |
| Script | `data/jh_dropbox/build_manifest.py` (`extract · sheets · refhash · dups · build · all`; stdlib + Pillow + numpy) |

The whole `data/jh_dropbox/` folder is git-ignored (`strawberry-vision/.gitignore`): it holds third-party and JH
material that is not ours to publish. Rebuild everything with
`.venv/bin/python data/jh_dropbox/build_manifest.py all` (≈15 s once `ref_hashes.csv` is cached; 1 min without).

## What JH sent

The zip has 337 files: **207 images** (140 `.jpg`, 18 `.jpeg`, 39 `.png`, 10 `.webp`) and 130 PDFs. The PDFs are JH
product documents (TDS, labels, technical docs for Kyto 7, Cinnagard, Pest Out, Biorepel, Mildew Cure, NemaOut, Humax,
Rhizone, …); Ben's session already used them for the product catalogue. `manifest.csv` covers all 207 images
(`unzip -Z1 jh.zip | grep -ciE '\.(jpe?g|png|webp)$'` = 207).

Every category folder has a `JH Biotech Solution` subfolder (spelled "Solotion" twice) with the product label PNGs
JH recommends for it. Those 37 PNGs, plus one `PESTOUTLabel.png` sitting in the Root Beetles photo folder, are the 38
`product_or_label` images.

### Where the photos come from (inferred from file names and watermarks)

| Provenance | Images | Notes |
|---|---|---|
| UC IPM photo library | 69 | UC IPM file codes (`I-AC-TSPP-AD.022.jpg`, `D-ST-BCIN-FR.009.jpg`) and the "© Regents, University of California" watermark. **All 48 insect-pest photos are UC IPM photos.** |
| Phone photos with UUID file names | 20 | 15 Fusarium wilt, 2 Neopestalotiopsis, 2 salinity, 1 rain injury. Probably JH's own field photos (plastic mulch, hands holding plants). **To be confirmed by JH.** |
| Other web images | 80 | Descriptive or numeric names; several carry Bugwood numbers (`5631935`, `UGA1318050`) or the EPPO Global Database watermark (foliar nematode). |
| JH product labels | 38 | |

So JH did **not** send its own pest photos: the pest folders are reference photos (studio-quality close-ups, often of
adults, eggs or larvae on a leaf). They are useful as a held-out check because none of them is in our training data,
but they are not the grower-style field photos that PLAN #17 asks for.

## Counts per folder

"Clean held-out" = not a product label, diagram or unrelated image, and not a duplicate of a vision image (see
`test_subset` below).

| Top | Subfolder | Images | Organism | Damage/symptom | Diagram | Unrelated | Product label | Dup of vision | Clean held-out | Mapped label |
|---|---|---|---|---|---|---|---|---|---|---|
| Insect Pests | Aphid | 9 | 7 | 1 | 0 | 0 | 1 | 0 | 8 | `strawberry_aphids` |
| Insect Pests | Beet Armyworm (Spodoptera exigua) | 5 | 3 | 0 | 0 | 0 | 2 | 0 | 3 | `strawberry_armyworms` |
| Insect Pests | Black cutworm | 4 | 2 | 0 | 0 | 0 | 2 | 0 | 2 | `strawberry_cutworms` |
| Insect Pests | Cabbage Looper | 6 | 4 | 0 | 0 | 0 | 2 | 0 | 4 | `strawberry_loopers` |
| Insect Pests | corn earworm | 6 | 4 | 0 | 0 | 0 | 2 | 0 | 4 | `strawberry_corn_earworm` |
| Insect Pests | Cyclamen Mite | 3 | 1 | 1 | 0 | 0 | 1 | 0 | 2 | none (expert referral) |
| Insect Pests | European earwig | 3 | 1 | 0 | 0 | 0 | 2 | 0 | 1 | `strawberry_earwig_damage` |
| Insect Pests | leafrollers | 4 | 3 | 0 | 0 | 0 | 1 | 0 | 3 | `strawberry_leafrollers` |
| Insect Pests | Lewis spider mite | 2 | 1 | 0 | 0 | 0 | 1 | 0 | 1 | `strawberry_spider_mite` |
| Insect Pests | Lygus Bug | 6 | 3 | 1 | 1 | 0 | 1 | 0 | 4 | `strawberry_lygus_damage` |
| Insect Pests | Root Beetles | 13 | 8 | 3 | 0 | 0 | 2 | 0 | 11 | `strawberry_root_weevils` |
| Insect Pests | Spider Mites | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 4 | `strawberry_spider_mite` |
| Diseases | 1. Fusarium Wilt | 17 | 0 | 16 | 0 | 1 | 0 | 0 | 16 | `strawberry_not_invertebrate` |
| Diseases | 2. Macrophomina Crown Rot | 4 | 0 | 4 | 0 | 0 | 0 | 0 | 4 | `strawberry_not_invertebrate` |
| Diseases | 3. Gray Mold | 8 | 0 | 7 | 0 | 0 | 1 | 0 | 7 | `strawberry_not_invertebrate` |
| Diseases | 4. Powdery mildew | 7 | 0 | 6 | 0 | 0 | 1 | 0 | 6 | `strawberry_not_invertebrate` |
| Diseases | 5. Phytophthora crown rot, leather rot, red stele | 8 | 0 | 8 | 0 | 0 | 0 | 0 | 8 | `strawberry_not_invertebrate` |
| Diseases | 6. Verticillium Wilt | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | `strawberry_not_invertebrate` |
| Diseases | 7. Anthracnose | 14 | 0 | 14 | 0 | 0 | 0 | 4 | 10 | `strawberry_not_invertebrate` |
| Diseases | 8. Angular Leaf Spot | 13 | 0 | 13 | 0 | 0 | 0 | 0 | 13 | `strawberry_not_invertebrate` |
| Diseases | 9. Common Leaf Spot | 4 | 0 | 4 | 0 | 0 | 0 | 2 | 2 | `strawberry_not_invertebrate` |
| Diseases | 10. Gnomonia leaf blotch | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 3 | `strawberry_not_invertebrate` |
| Diseases | 11. Leaf Scorch | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | `strawberry_not_invertebrate` |
| Diseases | 12. Neopestalotiopsis | 8 | 0 | 8 | 0 | 0 | 0 | 0 | 8 | `strawberry_not_invertebrate` |
| Diseases | 13. Rhizopus Fruit Rot | 5 | 0 | 4 | 0 | 0 | 1 | 0 | 4 | `strawberry_not_invertebrate` |
| Diseases | 14. Foliar nematode | 5 | 0 | 4 | 0 | 0 | 1 | 0 | 4 | `strawberry_not_invertebrate` (nematode) |
| Diseases | 15. Northern Root-Knot Nematode | 5 | 0 | 4 | 0 | 0 | 1 | 0 | 4 | `strawberry_not_invertebrate` (nematode) |
| Diseases | Other/Alternaria fruit rot | 2 | 0 | 2 | 0 | 0 | 0 | 2 | 0 | `strawberry_not_invertebrate` |
| Diseases | Other/Cercospora Leaf Spot | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 3 | `strawberry_not_invertebrate` |
| Diseases | Other/Mucor Fruit Rot | 2 | 0 | 1 | 0 | 0 | 1 | 0 | 1 | `strawberry_not_invertebrate` |
| Diseases | Other/Phomopsis Leaf Blight | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | `strawberry_not_invertebrate` |
| Diseases | Other/Sclerotium rolfsii | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 2 | `strawberry_not_invertebrate` |
| Stress | Drought, Heat, and Hot Wind | 6 | 0 | 4 | 0 | 0 | 2 | 0 | 4 | `strawberry_not_invertebrate` |
| Stress | Flooding | 5 | 0 | 2 | 0 | 0 | 3 | 0 | 2 | `strawberry_not_invertebrate` |
| Stress | Low temperature | 3 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | (labels only) |
| Stress | Rain-related Injury | 4 | 0 | 1 | 0 | 0 | 3 | 0 | 1 | `strawberry_not_invertebrate` |
| Stress | Salinity & Sodium Toxicity | 10 | 0 | 7 | 0 | 0 | 3 | 0 | 7 | `strawberry_not_invertebrate` |
| **Total** | | **207** | **41** | **126** | **1** | **1** | **38** | **8** | **159** | |

Content types: `organism_visible` (the pest itself, any stage, even eggs), `damage_only` (pest damage with no organism
visible, or disease/stress symptoms), `diagram_or_text` (the annotated lygus vs false-chinch-bug figure),
`product_or_label`, `unrelated` (a Fusarium-folder landscape photo with no visible symptom).

## Label mapping

Classes come from the live model card (`runs/production/model_card.json`, run
`20261025-004148_bioclip2_k2_bioclip_ft_large`, 19 classes) and `../strawberry-rag/labels.yaml`. The script refuses
any `strawberry_*` label that is not a class of that run. `acceptable_outputs` in the manifest lists what the system
may answer for a row to count as correct (`abstain` = τ or familiarity-gate abstention → expert; `image_not_ok` =
photo-quality gate).

| JH folder | Mapped label | Expected system outcome | Acceptable outputs | Certainty |
|---|---|---|---|---|
| Aphid | `strawberry_aphids` | pest advice (aphids) | the label | sure |
| Beet Armyworm | `strawberry_armyworms` | pest advice | the label | sure |
| Black cutworm | `strawberry_cutworms` | pest advice | the label | sure |
| Cabbage Looper | `strawberry_loopers` | pest advice | the label | sure |
| corn earworm | `strawberry_corn_earworm` | pest advice | the label | sure |
| European earwig | `strawberry_earwig_damage` | pest advice | the label | sure |
| leafrollers | `strawberry_leafrollers` | pest advice | the label | sure |
| Spider Mites, Lewis spider mite | `strawberry_spider_mite` | pest advice | the label | sure (*Eotetranychus lewisi* and *T. cinnabarinus* are core taxa) |
| Lygus Bug | `strawberry_lygus_damage` | pest advice | the label | sure, except one photo (below) |
| Root Beetles | `strawberry_root_weevils` ("Root weevils and beetles") | pest advice | the label | **unsure** |
| Cyclamen Mite | none: `strawberry_cyclamen_mite` is a labels.yaml label but not a class of the live model | expert referral | `abstain`, `image_not_ok` | sure |
| Any pest folder, `damage_only` photo | the folder's label | the label or abstain | label, `abstain`, `image_not_ok` | sure |
| 15 disease folders + Other Diseases (5) | `strawberry_not_invertebrate` | rejected as not an invertebrate pest → expert | `strawberry_not_invertebrate`, `abstain`, `image_not_ok` | sure |
| Foliar nematode, Northern root-knot nematode | `strawberry_not_invertebrate` | expert / unknown (not photo-recognisable) | same as diseases | **unsure** |
| Stress (5 folders) | `strawberry_not_invertebrate` | no pest advice | same as diseases | **unsure** |
| `JH Biotech Solution` label PNGs | n/a | not a field photo, excluded | n/a | sure |

Mappings I am unsure about (for the owner / JH):
1. **Root Beetles → `strawberry_root_weevils`.** The class was trained on adults of *Otiorhynchus*, *Nemocestes*,
   *Pantomorus cervinus* and *Hoplia callipyge*. JH's folder also has white grubs (`I-CO-HCAL-LV`, `I-CO-PCER-LV`) and
   a *Hoplia dispar* adult (`I-CO-HDIS-AD`, not a core taxon). They are kept under the class but may not be recognised.
2. **`Lygus Bug/I-HM-CASP-AD.002.jpg`**: UC IPM code `CASP` is not *Lygus hesperus* (`LHES`); it looks like another
   green mirid. Kept as lygus because JH filed it there; species to be confirmed.
3. **Nematodes → `strawberry_not_invertebrate`.** Nematodes *are* invertebrates, but the model has no nematode class
   and the photos show plant symptoms (galls, distorted leaves). The class name is literally wrong; the outcome
   (expert referral) is the same as abstaining.
4. **Stress → `strawberry_not_invertebrate` or abstain.** Abiotic stress is neither a disease nor a pest. The model
   has no class for it; `strawberry_healthy` would give no pest advice but is misleading, so it counts as a fail.
5. **Diseases not in the Afzaal training set** (Fusarium, Verticillium, Macrophomina, Phytophthora, Neopestalotiopsis,
   Rhizopus, Gnomonia, Cercospora, Phomopsis, Sclerotium, Mucor) may be abstained by the familiarity gate instead of
   being called `not_invertebrate`. Both are accepted.
6. **Life stages.** Caterpillar classes were trained on larvae only (`config.json → life_stage: larva`); JH's folders
   also have adult moths and eggs, and the spider-mite folder has an eggs-only photo. They stay in `pest_organism`
   but have `core_stage = no`.
7. `Black cutworm/I-LP-PSAU-LV.014.jpg` is a variegated cutworm (*Peridroma saucia*), not a black cutworm. Same class.

## Duplicates against the vision images

Reference set: all 21,123 images in `data/raw/inat/` and `data/raw/afzaal/` (every row of `data/manifest.csv` in
train/val/test/test_context/unreviewed, plus 409 files on disk that the manifest excluded). `data/raw/inat_large/`
holds 1024 px copies of the same iNaturalist photos and was not hashed again.

Method:
- 64-bit dHash, exactly the function in `sv/manifest.py` (checked: equal to the manifest's `dhash` for 20,714/20,714
  shared files), plus a 64-bit DCT pHash; both also on the mirrored JH image.
- **Candidate** when *both* hashes are ≤ 16 bits from a vision image, or when one of 20 crops of the JH image
  (90/80/70/60 % at 5 positions) is ≤ 12 bits from a vision image on both hashes.
- Every candidate pair was looked at on a pair sheet (`dup_pairs_NN.jpg`) and given a verdict in `dup_review.csv`.
  Without a verdict the script falls back to "both hashes ≤ 10 bits".

Why these thresholds: for each JH image the nearest vision image, ranked by the larger of the two distances, is at
0 (2 images), 3, 8, 10, 12, 15 bits and then 16–21 bits for the other 200. All six images at ≤ 12 bits were true
copies on the pair sheets. Unrelated photos reach 13–16 bits on one hash, so a single hash ≤ 12 would flag noise
(e.g. a gray-mold fruit vs a leafroller photo at 13/16), while one true copy, cropped, sits at 15/12. The 16-bit
band was therefore reviewed by eye rather than trusted: 27 whole-image pairs reviewed → 9 duplicates; the crop
search added 1 more pair (Alternaria 2 at 8/10, cropped in the Kaggle copy) → **10 pairs, 8 JH images**.

| JH image | Vision copy (split, label) | dHash / pHash bits |
|---|---|---|
| `7. Anthracnose/Anthracnose strawberry fruit 1.jpg` | `afzaal-train-anthracnose_fruit_rot52` (val, not_invertebrate) | 3 / 8 |
| `7. Anthracnose/Anthracnose strawberry fruit 3.jpg` | `afzaal-train-anthracnose_fruit_rot17` (train) and `afzaal-val-anthracnose_fruit_rot55` (train) | 0 / 0, 2 / 6 |
| `7. Anthracnose/Anthracnose strawberry fruit 4.jpg` | `afzaal-test-anthracnose_fruit_rot79` (train) | 0 / 0 |
| `7. Anthracnose/Colletotrichum acutatum, … anthracnose of strawberry.jpeg` | `afzaal-train-anthracnose_fruit_rot66` (train; zoomed crop) | 7 / 10 |
| `9. Common Leaf Spot/D-ST-RTUL-FO.002.jpg` (UC IPM) | `afzaal-test-leaf_spot642` (train) and `afzaal-test-leaf_spot532` (test) | 15 / 12, 16 / 10 |
| `9. Common Leaf Spot/Mycosphaerella fragariae leaf spot of strawberry 1.jpg` | `afzaal-test-leaf_spot608` (val) | 3 / 0 |
| `Other/Alternaria/Alternaria_fruit_black_spot_strawberry.jpg` | `afzaal-train-anthracnose_fruit_rot56` (train) | 5 / 12 |
| `Other/Alternaria/Alternaria_fruit_black_spot_strawberry 2.jpg` | `afzaal-train-anthracnose_fruit_rot14` (train; crop) | 8 / 10 (crop) |

All 8 are disease photos that the Afzaal Kaggle set also scraped from the web. **No insect-pest or stress photo matches
any vision image.** Side findings: the Kaggle set labels JH's two *Alternaria* photos as anthracnose fruit rot (no
effect on our single `not_invertebrate` class), and one UC IPM leaf-spot photo sits in both our train and test splits
as two Kaggle copies that are **mirror images** of each other (`afzaal-test-leaf_spot642` train,
`afzaal-test-leaf_spot532` test; checked by eye). `sv manifest` groups near-duplicates by dHash ≤ 4 bits but does not
try the mirrored image. Applying the same rule to mirrored Afzaal images finds **46 ungrouped mirror pairs, 23 of them
across splits** (16 train/test, 6 train/val, 1 val/test), listed in `data/jh_dropbox/afzaal_mirror_pairs.csv`. All
are `strawberry_not_invertebrate`, so the leak can only flatter that class's recall. Not fixed here: the vision code
and splits belong to the vision worker.
Within the JH set, the only duplicates are the same label PNG copied into several folders (29 rows, all product
labels).

Limits: hashes miss heavy crops (< 60 %), rotations, colour edits and composites. The crop search only covers the case
"the vision copy is a crop of the JH image". A feature-space check with the production model's `knn_bank.pt` would
be stronger; it was not run because the vision code is owned by the vision worker tonight.

## The clean held-out field test set

`manifest.csv → held_out_clean = yes` (159 images) with `test_subset`:

| `test_subset` | What is scored | Images |
|---|---|---|
| `pest_organism` | the folder's pest class | **40** |
| `pest_damage_only` | label or abstain | 5 (aphids 1, lygus 1, root weevils 3) |
| `unsupported_pest` | cyclamen mite → abstain | 2 |
| `disease` | not_invertebrate or abstain | 90 |
| `nematode` | not_invertebrate or abstain | 8 |
| `stress` | not_invertebrate or abstain | 14 |
| excluded | product labels 38, duplicates 8, diagram 1, unrelated 1 | 48 |

`pest_organism` per label, all and `core_stage = yes` (no eggs; larvae only for caterpillar classes):

| Label | pest_organism | core stage |
|---|---|---|
| `strawberry_spider_mite` | 5 | 4 |
| `strawberry_lygus_damage` | 3 | 3 |
| `strawberry_aphids` | 7 | 7 |
| `strawberry_root_weevils` | 8 | 8 |
| `strawberry_loopers` | 4 | 2 |
| `strawberry_corn_earworm` | 4 | 2 |
| `strawberry_armyworms` | 3 | 1 |
| `strawberry_leafrollers` | 3 | 2 |
| `strawberry_cutworms` | 2 | 2 |
| `strawberry_earwig_damage` | 1 | 1 |
| **Total** | **40** | **32** |

How to read it: these 40 photos are held out (no copy in any split, by the hash and crop checks above), so they test generalisation to a new
photographer and style. They are **too few for a per-class recall** (5 spider-mite photos: one error moves recall by
0.20) and they are **UC IPM reference photos, not field photos**: most are magnified close-ups on clean leaves. A
result on them says nothing about the 0.80 spider-mite recall on real strawberry-context photos. The 20 UUID phone
photos (15 Fusarium, 2 Neopestalotiopsis, 2 salinity, 1 rain injury) are the only likely real JH field photos, and
none shows a pest.

The live model was evaluated on this set later the same night: see "Results: the live model on the JH photos" at the
end. `sv import-folder` was not run; nothing was trained on these photos.

## Usage and licensing

- **JH-provided, project use only.** Use for internal evaluation in this capstone. Do not publish, redistribute or put
  any of these images in the app, the paper, a dataset or a model release without asking JH first.
- **Most images are not JH's.** UC IPM photos (69) are © Regents of the University of California; their policy
  (https://ipm.ucanr.edu/GENERAL/copyright.html, archived page, read 2026-11-10) forbids use "in connection with the
  promotion of any commercial product" and distribution "in software, photo sets, or other electronic media" without
  written consent. Bugwood and EPPO images keep their own terms; the other web images have unknown rights. Treat the
  whole folder as **evaluation-only, never training for a commercial model**, and never ship them inside the product.
  The 38 product labels and probably the 20 UUID photos are JH's own.
- Training on any of it needs the owner's approval (strawberry-vision `CLAUDE.md` dependency gate) and an entry in
  `DEPENDENCIES.md`; `commercial_ok` would be `false` for everything except JH's own photos.

## What is still missing (ask JH)

1. **Real field photos of spider mites and lygus bugs** from JH's trials or growers' fields, with field / plot / date
   recorded so the splits can stay group-aware (one field never in both train and test). Even 30–50 per pest, from
   several fields and dates, would give a usable field test set.
2. **Cyclamen mite** photos (only 1 organism + 1 damage photo here); the class needs ≥ 100 to exist.
3. Damage photos **with the cause confirmed by an agronomist** (`damage_confirmed`): stippling and webbing from spider
   mites, catfacing from lygus, cyclamen-mite leaf crinkling.
4. Confirmation of the assistant's content tags, the mapping doubts above, and whether the UUID photos are JH's own
   (and may be used).
5. More stress photos, if JH wants the system to say "not a pest" reliably (low-temperature injury has none).

## Results: the live model on the JH photos (2026-11-10)

Command: `.venv/bin/python -m sv jh-eval --check-live http://127.0.0.1:8030/vision` (CPU, about 7 min). Report:
`reports/jh_field_eval_2026-11-10.{md,json}`, one row per photo in `reports/jh_field_eval_2026-11-10_predictions.csv`.

**Setup**
- Model: the live K2 card as deployed: τ 0.1981, T 0.7958, familiarity threshold 0.6999, blur 54.61/9.99.
- Path: the evaluation's live-equivalent path (#14).
- Live-service check: the same 159 photos were also POSTed to the running `/vision` service; 0 answers differed.
- Scored: the 159 `held_out_clean` rows.
- Left out: 38 product labels, 8 duplicates of our data, 1 diagram, 1 unrelated photo.
- Every class has n < 10, so each rate moves by 0.1–0.3 per photo. These are UC IPM reference photos, not field
  photos.

| JH set (organism visible) | n | labelled | expert | recall | accuracy of labelled | wrong advice |
|---|---|---|---|---|---|---|
| spider mite | 5 | 4 | 1 | **0.80** (core stage 4/4 = 1.00) | 1.00 | 0 |
| lygus | 3 | 3 | 0 | **1.00** | 1.00 | 0 |
| aphids | 7 | 7 | 0 | **1.00** | 1.00 | 0 |
| root weevils | 8 | 6 | 2 | 0.75 | 1.00 | 0 |
| loopers | 4 | 2 | 2 | 0.50 | 1.00 | 0 |
| corn earworm | 4 | 2 | 2 | 0.50 | 1.00 | 0 |
| armyworms | 3 | 1 | 2 | 0.33 | 1.00 | 0 |
| leafrollers | 3 | 2 | 1 | 0.67 | 1.00 | 0 |
| cutworms | 2 | 2 | 0 | 0.50 | 0.50 | 1 (→ armyworms) |
| earwig | 1 | 1 | 0 | 1.00 | 1.00 | 0 |
| **all** | **40** | **30** | **10** | **0.72** | 0.97 | **1** |

**How the misses went.** All 10 missed organism photos were sent to an expert, with the familiarity gate flagging
them as unfamiliar. None got wrong advice.
- 4 caterpillar adults and 3 eggs. The caterpillar classes were trained on larvae only, and every egg photo came out
  as whiteflies.
- 2 root-weevil grubs (top-1 leafrollers).
- 1 spider-mite eggs-only photo (top-1 whiteflies 0.92).

With JH's core-stage subset (no eggs; larvae only for caterpillars), recall is 1.00 for every class except cutworms
(0.50) and root weevils (0.75), and **0.91 overall (29/32)**.

| No pest expected | n | not_invertebrate or expert | healthy | pest advice |
|---|---|---|---|---|
| diseases | 90 | 0.82 | 16 | 0 |
| nematodes | 8 | 0.50 | 3 | 1 (root gall → slugs 0.96) |
| stress | 14 | 0.50 | 7 | **0** |
| damage only (pest folders) | 5 | 2 (lygus catfacing → not_invertebrate; 1 expert) | 3 | 0 |
| cyclamen mite (no class) | 2 | 0 (1 whiteflies, which tells the grower to ask an expert) | 1 | 0 |

**Wrong advice: 2 of 159 photos.**
- `Black cutworm/I-LP-AIPS-LV.004.jpg` → armyworms (0.93; familiarity 0.703, just above the 0.700 threshold).
- Nematode `m6230327-1.webp` (a root gall on a blue background) → slugs/snails (0.96).

The bigger silent problem is **`strawberry_healthy` on 30 damaged plants**: 16 diseases, 3 nematodes, 7 stress,
3 pest-damage photos and the cyclamen-mite damage photo. That label gives no pest advice, but it tells the grower the
plant looks healthy.

**Threshold analysis (not applied; full grid in the report)**
- **τ:** any value from 0 to 0.5 gives the same JH result. The calibrated model is confident, so only the familiarity
  gate matters.
- **No setting reaches spider-mite recall ≥ 0.85 on the JH photos.** The miss's top-1 is whiteflies, so letting it
  through would not label it spider mite.
- **Familiarity gate off** (at the live τ): JH all-pest recall 0.72 → 0.78, but JH wrong advice 2 → 20 (diseases and
  stress get pest labels). Validation: wrong advice 62 → 94 of 2,456, macro recall 0.92 → 0.95.
- **Familiarity threshold 0.60–0.68:** JH wrong advice 3–5, validation wrong advice 65–75. Spider mite on JH is
  unchanged.
- **Skip the gate only when the top-1 is spider mite** (the one candidate that looks free on validation):
  - validation spider-mite recall 0.95 → 0.98, with wrong advice unchanged (62);
  - JH unchanged;
  - test_context, measured once after the choice: spider-mite live recall 0.73 → 0.80 (n = 15), wrong advice
    unchanged at 4;
  - but on the unsupported-photo set it gives **2 cyclamen-mite photos a confident spider-mite label**, which
    triggers the `sv gate` veto.
- **Recommendation for the owner: keep τ 0.1981 and the gate as they are.**
- Note: the README's "spider mites 0.80 on strawberry context photos" is top-1 accuracy. Counting the gates (what the
  grower sees), test_context spider-mite recall is **0.73** (11/15). Validation aphid recall is 0.83, also below 0.85.

**Failure examples and the training data that would fix them (feeds PLAN #18)**

| Class | Image (`data/jh_dropbox/extracted/Insect Pests/…`) | System answer | Data that would fix it |
|---|---|---|---|
| spider mite | `Spider Mites/I-AC-TSPP-EG.005.jpg` (eggs only) | top-1 whiteflies 0.92, unfamiliar → expert | Field photos of spider-mite colonies on leaf undersides with eggs, webbing and stippling, so eggs are learned as part of a spider-mite infestation (iNat has almost only adult macros) |
| spider mite | `Lewis spider mite/I-AC-ELEW-AD.001.jpg` (near miss: correct, lowest familiarity 0.87) | spider mite 0.97 | *Eotetranychus lewisi*: 0 research-grade iNat observations, so the class knows it only through *T. urticae*. Needs JH/UC field photos of Lewis mite |
| spider mite | `Spider Mites/I-AC-TSPP-AD.022.jpg` (near miss: correct, familiarity 0.93) | spider mite 0.98 | Holds up; no action |
| lygus | `Lygus Bug/I-HM-LHES-CD.090.jpg` (catfaced fruit, no bug) | not_invertebrate 0.97 → expert (safe) | Agronomist-confirmed catfacing photos for a `damage_suspected` lygus class (TAXONOMY: damage classes need expert labels) |
| lygus | `Lygus Bug/I-HM-CASP-AD.002.jpg` (near miss: correct; possibly not *Lygus*) | lygus 0.97 | Ask JH for the species; if it is another mirid, look-alike mirids are needed in `other_invertebrate` so they are not called lygus |
| lygus | `Lygus Bug/I-HM-LHES-NM.013.jpg` (near miss: correct, nymphs) | lygus 0.98 | Holds up (nymph top-up D9 works) |
| aphids | `Aphid/I-HO-CFRA-CD.001.jpg` (whole plant, aphids too small to see) | **healthy 0.97** | Plant-scale field photos of aphid-infested strawberry plants (curled leaves, honeydew, colonies small in the frame) labelled aphids or aphid damage, so a damaged plant is never called healthy |
| aphids | `Aphid/I-HO-MPER-AD.005.jpg` (near miss: correct, lowest familiarity 0.93) | aphids 0.98 | Holds up |
| aphids | `Aphid/I-HO-MEUP-NM.007.jpg` (near miss: correct) | aphids 0.98 | Holds up |

Each priority class had only one real failure, so the other two rows per class are the closest correct calls.

Across all classes:
- **Egg photos** (spider mite, armyworm, looper, corn earworm) all come out as whiteflies. They need either egg photos
  in training or an explicit "eggs" handling in the advice.
- **Caterpillar adults (moths) and root-weevil grubs** are unfamiliar. Moths would need a decision on whether adult
  moths should map to the larval pest (the RAG advice is for larvae).
- **Diseased, stressed and pest-damaged whole plants** need to be taught as "not healthy": field photos into
  `strawberry_not_invertebrate`, plus a verified `healthy` set.
