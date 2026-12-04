# strawberry-vision: identify invertebrate pests of strawberry from a photo

Workflow block 1 of the JH Biotech capstone (NCCU, Fall 2026), "Identify pest from a photo".

- **Input:** a photo of a strawberry leaf, fruit or flower.
- **Output:**
  - the invertebrate most likely visible, with a calibrated confidence;
  - its look-alike group;
  - what kind of claim it is (`target_type` + `note`);
  - or an honest answer: "retake the photo", "not an invertebrate problem", "an invertebrate but not a supported pest (maybe a beneficial)", "not sure → expert".

  The format is the RAG block's contract (`../strawberry-rag/contracts/vision_response.schema.json`).
- **Connection:** the RAG block's `/analyze` calls it at `http://127.0.0.1:8030/vision`.

Scope: UC IPM strawberry "Pests and Disorders → Invertebrates". Diseases appear only as a rejection class ("not an invertebrate → expert") and are never named.

**Status (2026-11-10):** production model = **BioCLIP 2 (ViT-L/14) fine-tuned on public data** (run K2), with a familiarity gate, connected to the RAG block. The class list is **proposed, not JH-approved** (`docs/TAXONOMY.md`).

A pest label means "this organism is probably in the photo". It never establishes the cause of visible damage. JH's photos are needed for damage symptoms and for a real test set.

| Read | For |
|---|---|
| `docs/TAXONOMY.md` | Classes, what a prediction claims, labeling rules for JH photos, decisions JH must make |
| `EXECUTION_LOG.md` | What is done, what is blocked, the next action (resume from here) |
| `DEPENDENCIES.md` | Every external requirement and its approval |
| `runs/production/report.md`, `ood_report.md`, `runs/benchmark.md` | Evaluation, unsupported photos, speed |

## Quick start and demo

```bash
cd strawberry-project/strawberry-vision
python3 -m venv .venv
.venv/bin/pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
.venv/bin/pip install -r requirements.txt                  # exact versions: requirements.lock.txt

.venv/bin/python -m unittest discover -s tests              # 49 tests (offline; real-model checks if present); CUDA_VISIBLE_DEVICES= keeps them off the GPU
.venv/bin/python -m sv predict data/raw/inat/672496411.jpg  # one photo → JSON (a Lygus bug on strawberry)
scripts/start_vision.sh && scripts/start_watchdog.sh        # HTTP service for the RAG block (CPU, port 8030)
scripts/status.sh
```

**Demo in a presentation:**
1. Run `sv predict` on a pest photo, a disease photo (`data/raw/afzaal/`) and a blurred photo. Show `label`, `confidence`, `abstain`, `target_type` and `note`.
2. On the RAG test page (Diagnose a pest → upload a photo), show the cited advice and the "AI photo prediction, not a confirmed diagnosis" framing.
3. Show `runs/production/ood_report.md`, where an unsupported photo still gets a confident label. That is the honest limit.

## Pipeline

Every step is a command, `.venv/bin/python -m sv <command>`, and reads only the previous step's files:

| Step | Command | Output |
|---|---|---|
| Collect iNaturalist photos | `collect-inat [--update] [--only LABEL]` (+ nymph top-up: `stage_topup`) · `collect-host` · `fetch-annotations` · `download-inat --size large --manifest-only` | `data/inat/photos.jsonl` (license + attribution per photo), `data/inat/annotations.json` (life stage), `data/raw/inat/`, `data/raw/inat_large/` |
| Import Kaggle disease set | `import-kaggle` | `data/afzaal/images.jsonl`, `data/raw/afzaal/` |
| Import JH / grower photos | `import-folder DIR --source jh [--allow-ungrouped]` (every photo needs a field/plot/visit group) | `data/imports/jh/`, `data/raw/jh/` |
| Quality checks + manifest | `manifest` | `data/manifest.csv`, `data/manifest_report.json` |
| Visual review | `contact-sheet LABEL [--context]` → `data/review/exclusions.csv`, `context_review.csv` | |
| Split | `split` | `split` column, `data/split_report.json` |
| Validate | `validate` | `data/validation_report.json`; exit 1 on errors (crop, taxonomy, target types, leakage, licenses) |
| Train | `train --model baseline\|convnext\|convnext_small\|convnext_small_mt\|convnext_small_22k\|bioclip2 [--image-size N] [--photo-size large] [--resize crop\|pad] [--crop-scale-min F] [--aux taxon,group,life_stage] [--freeze-backbone] [--tag T] [--commercial-only]` (production: `--model bioclip2 --image-size 224 --photo-size large --aux taxon,group,life_stage`) | `runs/<run>/model.pt`, `history.jsonl`, `config.json` (the recipe) |
| Evaluate | `evaluate RUN [--out DIR [--as-deployed]]` · `compare RUN…` · `ood [--run RUN]` · `benchmark RUN…` · `derive RUN --test-size N` | `report.md/json` (live-equivalent: what the service answers, scores by label status and without photographer overlap; `test_context_visible`, accuracy by life stage), `confusion_test.csv`, `predictions_*.csv` (incl. familiarity and live outcome), `model_card.json` (recipe, τ, familiarity gate), `knn_bank.pt`, `ood_report.md`, `runs/benchmark.md` |
| Publish | `promote RUN` | `runs/production` → RUN (the watchdog reloads the service) |
| Retrain safely | `retrain [--model M]` / `scripts/retrain.sh` (default: the production recipe) · `gate RUN` | Validate → train → champion/challenger on the classes both models share, decided on **validation** macro recall with the unsupported-photo test as a veto (test numbers logged, never used); production is re-evaluated in a temporary copy, so a losing retrain changes nothing live; `runs/retrain_log.jsonl` |
| Inference | `predict IMAGE…` · `serve` | vision_response JSON |

## Data (frozen 2026-10-24 22:50 for the experiment round)

Every count in this section is the frozen manifest (18,813 images) the production model was trained and evaluated on.
The weekly collection of 2026-10-31 grew `data/manifest.csv` to 20,714 (train 12,652 / val 2,716 / test 3,536 /
test_context 206 / unreviewed 1,604); the production model has not seen the 1,904 new photos.

| Source | What | Label status |
|---|---|---|
| iNaturalist, research or needs-ID grade | 17 pest classes and the healthy class. Only the species UC IPM names for strawberry, plus flagged "extended" top-ups for thin classes. Caterpillars are larvae only; UC IPM's predators are excluded | Community ID of the organism (`pest_observed`) or of the plant (`healthy_unverified`) |
| iNaturalist (D5) | `strawberry_other_invertebrate`: predatory mites, lady beetles, minute pirate / big-eyed / damsel bugs, lacewings, hover flies, honey bees, bumble bees, ants, spiders, ground beetles. At most 100 photos per taxon | Community ID (`other_observed`): "not a supported pest, maybe a beneficial" |
| Kaggle, Afzaal et al. 2021 | 2,459 strawberry disease photos → `strawberry_not_invertebrate` | Dataset labels (`non_target`); web-collected, `commercial_ok=false` |

**Quality fixes found during review and validation:**
- 179 reed-gall mite photos excluded.
- 115 cutworm-labelled photos outside cutworm genera excluded.
- 10 casual-grade observations excluded.
- Duplicates: 48 exact removed; cross-label exact (8) and near duplicates (53) dropped; 538 near-duplicate pairs kept together in one group.
- New images that would bridge two old groups in different splits are dropped. "Old" means the last split snapshot that passed `sv validate`.

**Result:** 18,813 images, 20 labels. Additions on 2026-10-24:
- 797 whitefly photos (D6);
- 200 spittlebug nymphs, 106 *Lygus* nymphs and 6 aphid nymphs (D9; field photos show these stages);
- 17 host-plant-field context photos.

Every iNaturalist photo also has a 1024 px copy (`data/raw/inat_large/`). The iNaturalist Life Stage annotation is stored per photo (`life_stage`, known for 39%). `sv validate` reports **0 errors**; the only warning is that cyclamen mite has 3 test images, so it is not a model class.

**Split:**
- One group = one iNaturalist observer, merged with near duplicates; whole groups go to one split.
- train 11,320 / val 2,465 / test 3,229 / test_context 206 / unreviewed 1,593.
- **Needs-ID photos** (iNaturalist observations without community agreement yet) from the whitefly top-up go to train only; when their observer's group is held out, they go to `unreviewed`.
- **Not every held-out label is research-grade** (corrected 2026-11-10): context photos follow their own rule. **161 of the 206 `test_context` photos** are `needs_id` (the photographer's ID plus the assistant's visual review, to be confirmed by JH), and so are **162 `test` photos** (context photos reviewed as not on strawberry). `sv evaluate` reports each label status separately.
- **Photographer overlap:** 4 of the 206 `test_context` photos come from photographers who also have training photos (their groups were in train before the context photos arrived; splits never move). `sv validate` warns about it; the evaluation shows test_context with and without them.
- 0 groups span splits, and no held-out photo is within 4 dHash bits of a training photo (`sv validate`, 2026-11-10: 0 errors).
- **But the Kaggle disease set leaks burst shots** (found 2026-11-10 with the model's features, checked by eye): it has
  no group information, so two shots of the same leaf (consecutive file numbers, slightly reframed, > 4 dHash bits
  apart) can sit in train and test. Removing the up to 147 suspect Kaggle test photos moves test accuracy 0.971 →
  0.970 and macro recall 0.972 → 0.972 (`runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/near_duplicates_20261110.md`).
  iNaturalist photos showed no such pairs (observer grouping). Group the Kaggle bursts before the next retrain.
- **`test_context`:** photos whose iNaturalist description mentions strawberry and that a visual review confirmed show the right pest *on a strawberry plant*. The review was done by the assistant: **to be confirmed by JH**.
- **`unreviewed`:** context photos nobody has reviewed yet (mostly the D5 class; up to 4 photos per observation, often only the plant). They are neither trained on nor used as ground truth.

## Results (2026-10-25)

Every run below was trained on the same frozen data with the same seed, and **chosen on validation macro recall only**. Test numbers were read after the choice.

| Run | Val macro | τ | Test macro | test_context (206) | context, pest visible (167) | Unsupported labelled confidently | … with advice-giving labels | CPU ms/photo |
|---|---|---|---|---|---|---|---|---|
| C0: ConvNeXt-Small IN-1k, 288 px (previous recipe) | 0.917 | 0.803 | 0.939 | 0.796 | 0.886 | 29% | 23% | 131 |
| E1a pad (whole photo) | 0.904 | 0.832 | 0.923 | 0.786 | 0.868 | 35% | 28% | 137 |
| E1a′ pad + crop scale 0.6 | 0.897 | 0.889 | 0.914 | 0.786 | 0.862 | 27% | 23% | 137 |
| E1b gentler crop (scale 0.6) | 0.916 | 0.814 | 0.931 | 0.825 | 0.904 | 28% | 19% | 136 |
| E2 1024 px photos, 384 px input | 0.926 | 0.718 | 0.947 | 0.830 | 0.904 | 32% | 24% | 200 |
| E3 aux heads (species, group, life stage) | 0.921 | 0.590 | 0.939 | 0.840 | 0.928 | 31% | 23% | 134 |
| E5 ConvNeXt-Small ImageNet-22k (timm), 288 | 0.936 | 0.580 | 0.950 | 0.840 | 0.946 | 31% | 24% | 137 |
| K1 E5 + 1024 px + 384 | 0.939 | 0.595 | 0.951 | 0.840 | 0.928 | 26% | 19% | 205 |
| K4 K1 + aux heads | 0.944 | 0.470 | 0.958 | 0.835 | 0.928 | 28% | 20% | 208 |
| E6a BioCLIP 2 linear probe | 0.950 | 0.370 | 0.966 | 0.845 | 0.934 | 25% | 21% | 516 |
| E6b BioCLIP 2 fine-tuned | 0.951 | 0.366 | 0.972 | 0.840 | 0.940 | 27% | 22% | 492 |
| **K2 E6b + 1024 px photos (production)** | 0.953 | 0.198 | 0.972 | 0.874 | 0.964 | 21% | 17% | 499 |
| K3 K2 + aux heads (tie with K2) | 0.955 | 0.246 | 0.974 | 0.874 | 0.940 | 25% | 18% | 511 |

- **The backbone's pretraining matters most:** ImageNet-22k +0.02, BioCLIP 2 (trained on 214M organism photos) +0.03 to +0.04. Larger photos and auxiliary heads add a little.
- **Rejected on validation:**
  - an ensemble of K2 and K1 (0.952, below K2 alone, at twice the CPU cost);
  - padding (−0.02).
- **Not needed:** distillation, because 0.5 s/photo on CPU is under the 1 s target.
- **Not applicable:** test-resolution changes, because BioCLIP's ViT input is fixed at 224 px.
- **Tie rule (from the plan):** a validation difference under 0.003 is a tie, and the cheaper or simpler run wins. K3 (0.955) and K2 (0.953) tie, so **K2** won: no auxiliary heads, 499 vs 511 ms. K3 was promoted first, under a stricter 0.001 rule set in this session. K2 then passed `sv gate` against K3.
- **Not adopted after validation:** multi-view TTA (+0.003 at twice the CPU cost); pad alone (−0.014).

**Production model** (`runs/production/report.md`, run K2):

| Split | Images | Accuracy | Macro recall | Top-3 | Look-alike group acc. | ECE | Answered | Accuracy of answered |
|---|---|---|---|---|---|---|---|---|
| test | 3,226 | 0.971 | 0.972 | 0.993 | 0.982 | 0.023 | 95.5% | **0.989** |
| test_context | 206 | 0.874 | 0.895 | 0.942 | 0.898 | 0.054 | 93.2% | **0.901** |
| test_context, pest visible | 167 | 0.964 | 0.962 | 1.000 | 0.982 | 0.037 | 98.8% | 0.964 |

**Live-equivalent check (2026-11-10, PLAN #13/#14).** Evaluation now decodes, gates and scores every photo exactly as
the `/vision` service does (fp16 familiarity bank, the card's rounded values, the soft-and-unsure rule). Two re-runs
of the production model, written next to it (the live card was not changed):

| Re-evaluation | test images | test accuracy | test macro recall | test_context (206) | answered (test) | accuracy of answered (test) |
|---|---|---|---|---|---|---|
| published (2026-10-25) | 3,226 | 0.971 | 0.972 | 0.874 | 95.5% | 0.989 |
| as deployed, same photos (`reeval_as_deployed_20261110`) | 3,225 ¹ | **0.971** | **0.972** | **0.874** | 95.4% ² | 0.989 |
| current manifest, everything re-chosen (`reeval_current_manifest_20261110`) | 3,533 ³ | 0.968 | 0.970 | 0.874 | 95.0% | 0.987 |

¹ one published test photo is no longer in the manifest. ² the old figure ignored the photo gate; with it 1 of 3,225
valid test photos is rejected. Every label is identical and every confidence within 0.0001 of the published run.
³ the 2026-10-31 weekly collection added 1,904 photos (308 test, 251 val, 1,334 train the model never saw), so this
run's τ would be 0.2004 (not 0.1981), the familiarity threshold 0.6992, the blur thresholds 32.29/9.25. Not applied:
no promotion tonight; the owner decides.

| Label certainty (as deployed) | images | accuracy | macro recall |
|---|---|---|---|
| test, research-grade | 2,714 | 0.974 | 0.974 |
| test, needs_id (context photos, not on strawberry) | 162 | 0.877 | 0.952 |
| test, Kaggle disease set | 349 | 0.997 | 0.997 |
| test_context, research-grade | 45 | 0.933 | 0.957 |
| test_context, needs_id | 161 | 0.857 | 0.852 |
| test_context without the 4 photographer-overlap photos | 202 | 0.876 | 0.911 |

- **Per-class test recall:** 0.91 (aphids) to 1.00. On nymph photos 0.96.
- **On strawberry context photos (top-1 accuracy, before τ and the familiarity gate):** spittlebugs 12/13 (was 5/13); aphids 0.88 (74 photos); spider mites 0.80 (12/15); lygus 0.87; corn earworm 0.92. What the grower sees (gated recall) is lower for spider mites: 0.73 (11/15), see "Gated recall on our own photos" below.

**Abstention (both chosen on validation):**
- **τ = 0.1981:** the plain rule, at least 95% of accepted validation predictions correct. This model reaches 95% with almost no softmax abstention, so τ is low.
- **Familiarity gate** (`sv/knn.py`): mean cosine similarity of the photo's features to its 10 nearest training photos. The threshold (0.700) keeps 95% of validation photos. Below it, the answer is `abstain` + `unfamiliar`, and the RAG block sends the grower to an expert.
  - It was added because off-topic photos (reed-gall mites) got confident pest labels from the softmax alone.
  - The unsupported sets were looked at when deciding to add it; its threshold comes from validation only.
- The RAG `diagnosis_min_confidence` equals τ, and a test fails if they drift apart.

**Photo gate** (two levels, unchanged rule): calibrated on the collected 500 px photos. Valid test photos rejected: 0%.

**Speed:** about 500 ms/photo on CPU (`runs/benchmark.md`), 25 ms on GPU; end to end through `/analyze` about 0.85 s. 304M parameters. The previous ConvNeXt-Small: 130–185 ms on CPU.

### JH field photos (2026-11-10, `reports/jh_field_eval_2026-11-10.md`)

The live model (K2, τ 0.1981, familiarity gate) on JH's Dropbox photos: the 159 that are not near-duplicates of our
data, not product labels, diagrams or unrelated (`data/jh_dropbox/manifest.csv`, `docs/JH_PHOTOS.md`). Reproduce with
`.venv/bin/python -m sv jh-eval --check-live http://127.0.0.1:8030/vision`: CPU, live-equivalent path, and the same 159
photos POSTed to the running service gave identical answers (0 of 159 differ). **JH's pest photos are UC IPM
reference photos, not field photos, and every class has n < 10**: one photo moves a rate by 0.1–0.3.

| JH set | n | labelled correctly (recall) | → expert | wrong pest advice |
|---|---|---|---|---|
| spider mite, organism visible | 5 | 4 (0.80; 4/4 without the eggs-only photo) | 1 | 0 |
| lygus, organism visible | 3 | 3 (1.00) | 0 | 0 |
| aphids, organism visible | 7 | 7 (1.00) | 0 | 0 |
| all 10 pest classes, organism visible | 40 | 29 (0.72) | 10 | 1 (black cutworm → armyworms) |
| pest damage only (no organism) | 5 | – (3 healthy, 1 not_invertebrate, 1 expert) | 1 | 0 |
| diseases | 90 | 0.82 not_invertebrate or expert; 16 called healthy | 28 | 0 |
| nematodes | 8 | 0.50 not_invertebrate or expert; 3 healthy | 1 | 1 (root gall → slugs) |
| abiotic stress | 14 | 0.50 not_invertebrate or expert; 7 healthy | 2 | 0 |
| cyclamen mite (no class) | 2 | whiteflies 1, healthy 1 | 0 | 0 |

- All 10 missed organism photos went to an expert (unfamiliar), none got wrong advice: 4 caterpillar adults and 3
  eggs (caterpillar classes are trained on larvae; eggs come out as whiteflies), 2 root-weevil grubs (top-1
  leafrollers) and the spider-mite eggs-only photo (top-1 whiteflies). Every labelled pest photo was right except
  the cutworm.
- **Threshold analysis (nothing changed):** τ between 0 and 0.5 changes nothing on the JH set; no τ or familiarity
  setting reaches spider-mite recall 0.85 on JH (the miss's top-1 is whiteflies). Skipping the familiarity gate
  for a spider-mite top-1 raises validation spider-mite recall 0.95 → 0.98 with no extra wrong advice on
  validation or JH, but gives 2 cyclamen-mite photos a confident spider-mite label (the gate's unsupported-photo
  veto) — not recommended. Turning the gate off entirely gives 20 wrong pest labels on JH (2 now).
- **Weak spot outside pests:** `strawberry_healthy` is given to 30 damaged plants (16 diseases, 3 nematodes, 7 stress,
  4 pest-damage photos). It gives no pest advice, but it is misleading; whole-plant disease/stress field photos are
  needed (PLAN #18).
- **Gated recall on our own photos:** the "spider mites 0.80" on strawberry context photos above is top-1 accuracy.
  Counting τ and the familiarity gate (what the grower sees), test_context spider-mite recall is 0.73 (11/15) and
  validation aphid recall 0.83 (both below the 0.85 target).

### Retrain experiment on today's data (2026-11-10, `reports/retrain_exp_2026-11-10.md`, not promoted)

Champion recipe (BioCLIP 2, 1024 px photos, 10 epochs, same seed) retrained on the current manifest: 12,624 training
photos, including the 1,334 added on 2026-10-31.
- Run: `runs/20261110-030622_bioclip2_exp_overnight`, made with `sv retrain --no-promote`, about 23 min on GPU 0.
- Recipe deviation: the new photos have no 1024 px copy, so they were trained from their 500 px copy.
- Licences: 71.3% of this experiment's training set (8,999 of 12,624, today's 20,714-image manifest) is CC-BY-NC, and 88% of the new photos. The production model's frozen 18,813-image data is 69% CC-BY-NC (see Limits).
- How both models were scored: same evaluation code, same splits, τ chosen on validation by the existing rule.

| | challenger | champion (re-evaluated) |
|---|---|---|
| **val macro recall (decides)** | 0.951 | 0.952 (tie, within 0.005) |
| test macro recall / gated wrong advice | 0.976 / 28 of 3,533 | 0.970 / 33 |
| test_context accuracy / gated macro recall (n=206) | 0.859 / 0.796 | 0.874 / 0.845 |
| gated recall on val (spider mite / lygus / aphids) | 0.95 / 0.99 / 0.87 | 0.95 / 0.98 / 0.83 |
| gated recall on test_context (n = 15 / 15 / 74) | 0.73 / 0.93 / 0.84 | 0.73 / 0.87 / 0.85 |
| JH clean set: pest recall (n=40) / wrong advice | 0.725 / 2 | 0.725 / 2 |
| unsupported photos labelled confidently | **25.2%** | 21.2% |

**Gate verdict: not promoted.**
- Validation is a tie.
- The unsupported-photo veto fails: reed-gall mites 14 vs 9, look-alike caterpillars 22 vs 18, cyclamen mites
  called spider mite 14 vs 10.
- On real strawberry photos (test_context, reported only) the challenger is worse.
- More iNaturalist photos of the same kind do not close the field-photo gap.

### Unsupported photos (`runs/production/ood_report.md`)

| Unsupported set | Photos | Abstained (previous model → now) | Still confidently labelled as… |
|---|---|---|---|
| A. Broad/cyclamen mite (in scope, not a class) | 40 | 42% → 35% | spider mite 10, whiteflies 10 (→ expert anyway), aphids 5 |
| B. Reed-gall mite galls (off-topic) | 179 | 65% → **95%** | 9 spread over 3 classes |
| C. Non-target noctuid caterpillars (look-alikes) | 31 | 26% → **42%** | loopers 10, armyworms 8 |

- Unsupported photos that would get advice for a wrong pest fell from 39.6% (previous model, no familiarity gate) to **16.8%** (42 of 250).
- Look-alike caterpillars and cyclamen mites remain the weak spot: the group ("caterpillar", "small sap-feeder") is right, the species isn't. Cyclamen mite needs JH photos.

### Multi-crop fallback (experiment 2026-10-25, not in production)

Idea: when the whole-photo result abstains, classify overlapping square crops (35–70% of the short side), and accept a
pest label only if familiar, confident crops agree. Code: `sv/experiments/multicrop.py` (`sv multicrop RUN collect|select|report|apply`; `apply` refuses unless the
newest report shows the rule passing its unsupported-photo gate); the predictor imports it only when the model card has
`multicrop`, which production does not, so the live service never loads experiment code.

- 1,620 rules searched on validation (crop size, trigger, crop confidence, crop familiarity, crops that must agree).
  **None** kept the rescued photos ≥ 95% correct; the most precise rescued 38 val photos at 84%.
- Two rules measured once on test/test_context/unsupported photos (`runs/20261025-004148_bioclip2_k2_bioclip_ft_large/multicrop/report_2026-10-25.md`):

| Rule | test macro recall (accepted & correct) | test_context | rescued on test (correct) | unsupported photos with a confident pest label |
|---|---|---|---|---|
| none (production) | 0.946 | 0.845 | — | 42 of 250 |
| most precise (70% crops, 3 agree, conf ≥ 0.9, fam ≥ 0.65) | 0.956 | 0.868 | 34 (28) | 47 |
| plan's looser criterion (1 crop, conf ≥ 0.9, fam ≥ 0.6) | 0.965 | 0.888 | 74 (60) | **76** |

- Both fail the unsupported-photo gate (tolerance 0), so the fallback is **not deployed**. The extra confident pest labels
  go to reed-gall galls (B: 9 → 14 with the precise rule, → 34 with the looser one) and, with the looser rule, also to
  cyclamen mites (15 → 19) and look-alike caterpillars (18 → 23): crops of off-topic photos look familiar more often.
- Recall gains are real but bought with wrong answers on photos that are now safely sent to an expert.

**Follow-up: crop-level rejectors** (`sv/experiments/croprej.py`, `sv croprej RUN` after `sv multicrop RUN collect-features`;
report `runs/20261025-004148_bioclip2_k2_bioclip_ft_large/croprej/report_2026-10-25.md`). Crop scales 0.5–0.7, 2,400 rules on validation:

- **R1, crop familiarity bank** (kNN to crops of 3,000 training photos instead of whole photos): no better than the
  whole-photo bank; its most precise rule still added 31 confident pest labels on unsupported photos.
- **R2, crop-correctness classifier** (logistic regression on crop features, top-1 probability, entropy and both
  familiarities; fitted on validation crops with 5-fold photo-grouped cross-validation, out-of-fold AUC 0.953):
  290 rules now meet the validation target (rescued photos ≥ 95% correct).

| Rule (all: crop conf ≥ 0.9, 3 crops agree) | val rescued (correct) | test rescued (correct) | test macro recall* | test_context* | unsupported photos with a confident pest label |
|---|---|---|---|---|---|
| none (production) | — | — | 0.946 | 0.845 | 42 of 250 |
| selected: R2 ≥ 0.5, crops 0.6 + 0.7 | 52 (50) | 62 (53) | 0.963 | 0.893 | 60 ❌ |
| most precise: R2 ≥ 0.8, crops 0.7 | 26 (26) | 13 (12) | 0.950 | 0.868 | 44 ❌ |

\* accepted-and-correct macro recall.

- Both fail the unsupported-photo gate (tolerance 0); the extra labels are again reed-gall galls (B). The selected rule's
  precision on test (85%) is well below validation (96%), so part of the gain was fitted to validation. **Not deployed.**
- The user's field photo of aphids on a leaf underside (a 400 × 705 web thumbnail) is not rescued by any rule: its
  aphid crops reach only 0.55–0.88 confidence and most crops say "not an invertebrate". Field photos (JH) are the fix.

### Honest limits

- **Real strawberry photos are still harder:** 0.97 on test vs 0.87 on test_context (0.96 where the pest is visible). Classes in test_context hold 1–74 photos.
- **The data shows organisms, mostly off the plant.** Damage symptoms are barely represented, so the model doesn't diagnose damage.
- **Healthy is unverified:** mostly wild *Fragaria* in lawns.
- **License:**
  - 69% of training images are CC-BY-NC on the frozen 18,813-image manifest of 2026-10-24 that the production model was trained on (69.3% = 7,822 of 11,290: `reports/retrain_exp_2026-11-10.md` training set minus its new photos). On today's grown 20,714-image `data/manifest.csv` it is 71.2% of the 12,652 train rows (9,002) and 71.3% of the 12,624 rows the retrain experiment used;
  - BioCLIP 2 is MIT-licensed, but it was trained on TreeOfLife-200M, which has mixed image licenses;
  - review both before commercial use, or retrain with `--commercial-only` or JH's photos.
- A prediction is not a diagnosis. Every answer carries `note`. The RAG answer says "AI photo prediction, not a confirmed diagnosis" and asks the grower to confirm in the field and talk to a PCA before spraying.

**Reproducibility:**
- `requirements.txt` now includes `open_clip_torch` and `timm`; `requirements.lock.txt` is current, and the earlier lock is kept as `requirements.lock.20261024.txt`.
- fp32 inference on CPU matches the GPU evaluation, including familiarity and the final answer (`tests/test_production.py::ProductionModelTests`, 140 real photos).

## When JH's photos arrive

```bash
.venv/bin/python -m sv import-folder /path/to/jh_photos --source jh   # labels.csv rules (group_id required): docs/TAXONOMY.md
.venv/bin/python -m sv manifest && .venv/bin/python -m sv split && .venv/bin/python -m sv validate
scripts/retrain.sh                                                     # production recipe; promoted only if not worse
```

Then copy the new τ to `../strawberry-rag/config.yaml → advisor.diagnosis_min_confidence`. The report shows accuracy per source, so the JH test photos become the reference number.

New iNaturalist observations are added weekly by `scripts/start_weekly_collect.sh` (collect → manifest → split → validate). Retraining stays a deliberate step.

## Layout

```
config.json          classes → UC IPM species, licenses, caps, look-alike groups, excluded taxa, split fractions
sv/                  inat, kaggle, importer, manifest, split, validate, review, data, models, train, evaluate,
                     ood, benchmark, retrain, photo (decode limits + photo gate, shared by service and evaluation),
                     predict, serve, __main__ (CLI)
sv/experiments/      multicrop, croprej: failed experiments kept for the paper and a rerun on field photos
scripts/             start_vision, start_watchdog, ensure_running, status, stop, start_weekly_collect, retrain
tests/               unittest by topic (contract, data, inference, evaluation, production, experiments) + helpers.py
                     (sandboxed project, tiny model); synthetic images, real model/photos when present
docs/TAXONOMY.md     proposed taxonomy, claim types, labeling rules, open JH decisions
data/                manifest.csv, *_report.json, inat/, afzaal/, imports/, review/ (raw images and cache not committed)
runs/                one folder per training run; production → the published run; benchmark.md
EXECUTION_LOG.md     resume log
DEPENDENCIES.md      external requirements and approvals
```

The HTTP service (`sv serve`, standard library only) exists because the workflow sends photos from the RAG block's `/analyze` to the vision model. Everything else is a local CLI.
