# Execution log — strawberry-vision

The log for resuming work: what is done, what was checked, what is blocked, and the next action. Newest first. Detailed numbers live in the reports it points to.

## 2026-11-10 (overnight, worker "polish") — README numbers made unambiguous, no code change

- `README.md`:
  - test count 48 → **49** (`CUDA_VISIBLE_DEVICES= .venv/bin/python -m unittest discover -s tests` → `Ran 49 tests
    in 121.922s, OK`);
  - test_context spider mites: "0.80" is now labelled top-1 accuracy (12/15 in
    `runs/production/predictions_test_context.csv`), next to the gated recall 0.73 (11/15 accepted and correct in
    `reeval_as_deployed_20261110/predictions_test_context.csv`; `reports/jh_field_eval_2026-11-10.md`);
  - CC-BY-NC share now names its manifest: 69% (69.3% = 7,822 / 11,290) on the frozen 18,813-image data,
    71.2% (9,002 / 12,652 train rows) on today's 20,714-image `data/manifest.csv`, 71.3% (8,999 / 12,624) in the
    retrain experiment.
- Retrain pid file (`logs/run/retrain_exp_overnight.pid`, launcher pid instead of the training pid): no code or
  script in this block writes it; it came from the ad-hoc launch command and was removed after the run. Nothing
  changed. Report: `/workspace/users/genai01/.overnight/reports/polish.md`.

## 2026-11-10 (overnight, worker "jh-photos", follow-up 2) — retrain experiment on today's data (PLAN #18), not promoted

- **New `sv retrain --no-promote [--tag] [--gpu] [--epochs]`.**
  - The gate runs and logs as usual, but never touches `runs/production`.
  - Production's re-evaluation is kept in `RUN/champion_reeval/`: weights and config linked, reports and bank
    copied.
  - Also `sv gate RUN --no-promote`, `sv retrain-report RUN` (`sv/experiments/retrain_report.py`) and
    `sv jh-eval --tag`.
  - Test: `GateTests.test_no_promote_never_switches_production_but_keeps_both_evaluations`. 49 tests OK.
- **Run** `runs/20261110-030622_bioclip2_exp_overnight` (GPU 0, 03:06–03:29 training, gate done 03:41):
  - recipe: the champion's (BioCLIP 2, 224, large photos, 10 epochs, seed 20261024);
  - data: 12,624 training photos, 1,334 of them new; the new ones trained from their 500 px copy (no 1024 px copy
    exists; nothing downloaded);
  - licences: CC-BY-NC 71% of the training set, 88% of the new photos.
- **Gate:** validation 0.9514 vs champion 0.9522 (passes the 0.005 tolerance). The unsupported-photo veto fails:
  0.252 vs 0.212 confident. Not promoted; `would_promote: false`.
- **Reported only:**
  - test macro 0.976 vs 0.970, wrong advice 28 vs 33;
  - test_context accuracy 0.859 vs 0.874, gated macro recall 0.796 vs 0.845;
  - JH clean set identical (0.725, wrong advice 2);
  - gated aphids recall up on val/test (0.87/0.85 vs 0.83/0.79); spider mite on test_context unchanged at 0.73.
- Report: `reports/retrain_exp_2026-11-10.{md,json}`. The checkpoint (1.2 GB) is kept for the owner; delete it if
  not wanted. The JPEG training cache `data/cache/s224_large` grew 349 → 393 MB (new photos).
- **Next:** field photos (JH, farm/plot/date); fetch 1024 px copies of the new photos (download approval); group
  the Kaggle bursts and mirror pairs before any retrain meant for promotion.

## 2026-11-10 (overnight, worker "jh-photos", follow-up) — JH field-photo evaluation (PLAN #17/#18 input)

No training, no promotion, no τ change: production stays K2, τ 0.1981.

- **JH Dropbox catalogued** (`data/jh_dropbox/`, git-ignored; `docs/JH_PHOTOS.md`, `docs/FIELD_PHOTOS.md`):
  207 images, 159 clean held-out (40 pest organism photos, all UC IPM reference photos, not field photos).
- **New `sv jh-eval`** (`sv/jh_eval.py`; CLI in `sv/__main__.py`).
  - Runs the live card through the evaluation's live-equivalent path (`evaluate._infer` +
    `photo.gate_from_stats` / `photo.outcome`).
  - Writes `reports/jh_field_eval_<date>.{md,json}` + `_predictions.csv`.
  - `--check-live URL` POSTs every photo to the running service: **0 of 159 answers differ**.
  - The validation and test_context outcomes recomputed from the as-deployed predictions reproduce 2456/2456 and
    206/206 published outcomes.
- **Results on the JH set (2026-11-10, CPU, about 7 min):**
  - Recall on organism photos: spider mite 4/5 = 0.80 (the miss is an eggs-only photo; core stage 4/4), lygus 3/3,
    aphids 7/7; all pests 29/40 = 0.72.
  - All 10 misses → expert (unfamiliar: moths, eggs, grubs).
  - Wrong advice 2/159: black cutworm → armyworms; nematode root gall → slugs.
  - Diseases: 0.82 not_invertebrate/expert, 0 pest advice. Stress: 0 pest advice.
  - **`healthy` given to 30 damaged plants.**
  - Every class has n < 10.
- **Threshold analysis, not applied.**
  - τ 0–0.5 makes no difference.
  - No setting reaches JH spider-mite recall 0.85.
  - Gate off: JH wrong advice 2 → 20, validation 62 → 94.
  - Skipping the gate for a spider-mite top-1: validation spider-mite recall 0.95 → 0.98 and test_context 0.73 → 0.80
    with no extra wrong advice, but +2 confident spider-mite labels on cyclamen-mite photos (gate veto).
  - Recommendation: keep the live setting; fix with field data.
- **Found:** gated test_context spider-mite recall is 0.73 (11/15); the README's 0.80 is top-1 accuracy. Validation
  aphid recall is 0.83.
- **Found:** Afzaal mirror-image duplicates are not grouped by `sv manifest`: 46 pairs, 23 across splits
  (`data/jh_dropbox/afzaal_mirror_pairs.csv`). Next retrain: add a mirrored-dHash check before `sv split`.
- Tests: 48 OK (`python -m unittest discover -s tests`, 116 s). Service untouched and healthy.
- **Next:** ask JH for spider-mite and lygus field photos with farm/plot/date (PLAN #18 data list in
  `docs/JH_PHOTOS.md`).

## 2026-11-10 (overnight, worker "vision") — PLAN #11, #16, #12, #13, #14, #15

No retraining, no download, no promotion: production stays K2 with τ 0.1981 (card unchanged, byte for byte).

- **#11 huge / broken photos** (`sv/photo.py`, `sv/serve.py`, `sv/predict.py`): every decoding error (truncated file,
  garbage, Pillow's DecompressionBombError, which is not an OSError) → `image_ok: false` + "not a readable image" /
  "too large" (the RAG turns this into "retake the photo"); > 40 MP decoded refused before decoding; JPEGs over 16 MP
  decoded at reduced DCT scale (`draft`) and shrunk before any copy. HTTP: bad / missing / negative Content-Length
  400/411, body > 15 MB 413, not multipart or no `photo` 400, model failure 500 (logged, service keeps running), at
  most 2 photos analysed at once (else 503 after 30 s), 30 s socket timeout, daemon threads. The 11 demo photos give
  **byte-identical** JSON before and after the restart (11/11); a 24 KB 20000×10000 PNG bomb gets "too large".
- **#16 experiments out of the live path:** `sv/multicrop.py`, `sv/croprej.py` → `sv/experiments/` (still runnable:
  `sv multicrop …`, `sv croprej …`). The predictor imports them only for a card with `multicrop`; importing `sv.serve`
  loads no experiment (and no training) module (test). `multicrop apply` refuses unless the newest report shows the
  selected rule passing its unsupported-photo gate. Stale `serve.py` header (ConvNeXt) fixed.
- **#12 validation-only, side-effect-free gate** (`sv/retrain.py`): decides on validation macro recall (shared
  classes, tolerance 0.005) + the unsupported-photo veto; test / test_context are logged only. Production is
  re-evaluated in a temporary `runs/.gate-*` copy (removed afterwards); `evaluate_run(..., out_dir=)`; card, bank,
  reports written atomically. Tests: worse-on-val loses even when better on test, and the live card stays
  byte-identical; better-on-val wins even when worse on test; more confident unsupported photos veto.
  **Honest record:** K2 was chosen over K3 by the validation tie rule (0.9532 vs 0.9552, difference < 0.003 → simpler
  model), but the `sv gate` run that promoted K2 (2026-10-25 11:46, `runs/retrain_log.jsonl`) compared **test** macro
  recall (0.972 vs 0.9738, within the 0.005 tolerance) and test_context accuracy. The choice itself was made on
  validation; the gate's check looked at test numbers. From now on it does not.
- **#13 cleaner test sets:** the README claim "val and test keep research-grade labels" was wrong: 161 of 206
  test_context and 162 test photos are `needs_id`. The evaluation now reports each label status separately, and
  test_context without the 4 photographer-overlap photos. `sv validate` warns about the overlap (real manifest:
  0 errors, warning `{'test_context': 4}`; the dHash near-duplicate check between train and held-out finds none).
  `sv import-folder` stops before copying anything if a photo has no group (`group_id`, or `field`/`plot`/`date`
  in labels.csv, or `<label>/<group>/` folders; `--allow-ungrouped` to override). Splits not moved.
  - Feature-space near-duplicate check (production features, held-out vs train; GPU 0, 02:00–02:06):
    `…/reeval_as_deployed_20261110/near_duplicates_20261110.md`. The **Kaggle disease set leaks burst shots** of the
    same leaf across train/val/test (8 of 8 top pairs are the same leaf; e.g. test `val/leaf_spot170` vs train
    `train/leaf_spot169`); iNaturalist top pairs are different photos. Removing up to 147 suspect Kaggle test photos:
    test accuracy 0.9712 → 0.9698, macro recall 0.9720 → 0.9719. Next retrain: group Kaggle bursts first.
- **#14 evaluation = live path:** evaluation decodes, gates and scores each photo with the service's code
  (`photo.decode`, `photo.gate_from_stats`, `photo.outcome`), uses the stored fp16 bank and the card's rounded T/τ;
  predictions carry `familiarity` and `outcome`; the rejected-photo rate includes "soft and unsure/unfamiliar";
  the OOD trade-off table always includes the card's τ. New `sv evaluate RUN --out DIR [--as-deployed]`.
  - GPU 0, 01:36–01:41: `runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_current_manifest_20261110/`.
    **The manifest changed on 2026-10-31** (weekly collection: +1,904 photos, 308 test, 251 val, 1,334 train the
    model never saw). On today's manifest: test 3,533 acc 0.968 / macro recall 0.970, test_context 0.874; a fresh
    choice would give τ 0.2004, T 0.7846, familiarity 0.6992, blur 32.29/9.25. Not applied (no promotion tonight).
  - GPU 0, 01:45–01:47: `…/reeval_as_deployed_20261110/` (the live card + bank on the published photos):
    test 3,225 (1 photo left the manifest) acc **0.971**, macro recall **0.972**, test_context **0.874**, visible
    0.964 — every label identical, confidences within 0.0001. Live-equivalent coverage 95.4% (was 95.5%: 1 test
    photo is rejected by the gate), accuracy of answered 0.989. Research-grade test 0.974; needs-ID test 0.877;
    test_context research 0.933 (45), needs-ID 0.857 (161), without overlap 0.876 (202). OOD report (same folder):
    identical to the published one (A 26, B 9, C 18 confident of 250), τ row now in the table.
  - Parity test (`tests/test_production.py`): 140 real photos, CPU Predictor vs evaluation: label, confidence,
    familiarity (±0.002) and outcome all match.
- **#15 tests:** `tests/test_pipeline.py` split by topic (`test_contract`, `test_data`, `test_inference`,
  `test_evaluation`, `test_production`, `test_experiments`) + `tests/helpers.py` (sandboxed project folder, tiny
  model). New: manifest build (exact / conflicting duplicates, near-duplicate groups, exclusions, casual grade),
  import groups, validate overlap, full `evaluate_run` + live parity, `--as-deployed`, gate decisions, unsupported-
  photo sets + τ in the trade-off, photo limits, HTTP 400/411/413/500/503, live-import isolation, `multicrop apply`
  guard. Fragile test fixed (`other_observed` is a valid target type). Found and fixed on the way: `sv ood` resolved
  manifest paths against the working directory.
- **Result:** 48 tests pass (was 31), ruff clean. Vision restarted 01:46 (pid in `logs/run/vision.pid`), `/health`
  ok, RAG `demo_check.sh --quick` READY. Report: `/workspace/users/genai01/.overnight/reports/vision.md`.
- **Owner decisions:** whether to re-choose τ etc. on the grown manifest (0.2004) or retrain on it first (#18);
  JH must give a field/plot/date group per photo before import.

## Current state (2026-10-25, plan completed)

- **Production model:** `runs/production` → `20261025-004148_bioclip2_k2_bioclip_ft_large`.
  - BioCLIP 2 (ViT-L/14) fine-tuned at 224 px on the 1024 px photos (run K2).
  - Chosen over K3 (same plus auxiliary heads) by the plan's tie rule: val 0.9532 vs 0.9552 is a difference under 0.003, so the simpler, cheaper model wins. Promoted by `sv gate` against K3.
  - τ = 0.1981, temperature 0.796; familiarity gate threshold 0.6999 (keeps 95% of validation); blur gate soft 54.61 / hard 9.99.
  - Test (3,226): accuracy 0.971, macro recall 0.972, accepted accuracy 0.989 at 95.5% coverage. test_context (206): 0.874; pest-visible subset (167): 0.964.
  - Unsupported photos labelled confidently 21.2%; with advice-giving pest labels 16.8%.
  - About 0.5 s/photo on CPU. The RAG `diagnosis_min_confidence` = 0.1981.
- **Data:** frozen 2026-10-24 22:50 (manifest sha256 09f2e000…); 18,813 images; the production model was trained and
  evaluated on it. The 2026-10-31 weekly collection grew the manifest to 20,714 (see the 2026-11-10 entry).
  `sv validate`: 0 errors.
- **Tests:** 48 unittest tests pass (2026-11-10; was 31). Lint clean.
- **Multi-crop fallback and crop-level rejectors (experiments, 2026-10-25): not deployed.** Every measured rule failed
  the unsupported-photo gate (`runs/20261025-004148_bioclip2_k2_bioclip_ft_large/multicrop/report_2026-10-25.md`, `runs/20261025-004148_bioclip2_k2_bioclip_ft_large/croprej/report_2026-10-25.md`). Production card
  unchanged (no `multicrop`); the live service was not restarted.

## 2026-10-25 — crop-level rejectors for the multi-crop fallback (experiment)

Request: "kerjakan nomor 4 dan 5 langsung end-to-end" (5 = a crop-level rejector so the multi-crop idea could pass its gate).

- **Code:** `multicrop.collect_features` (`sv multicrop RUN collect-features`: crop scales 0.5/0.6/0.7, also stores each
  crop's L2-normalised 768-d feature, plus a seeded sample of 3,000 training photos); `sv/croprej.py` (`sv croprej RUN`);
  `multicrop.decide(..., crop_ok=…)` takes an extra per-crop mask. Logistic regression in torch (no scikit-learn, no new
  dependency). Test: `CropRejectorTests`.
- **Cache:** GPU 1, 18:08–19:41 (1.5 GPU-hours): train sample 3,000 photos / 98k crops, val 80k crops, test 106k,
  test_context 7k, unsupported A/B/C 1.3k/6.5k/1.2k. Whole-photo probabilities identical to the earlier cache.
- **R1 (crop familiarity bank):** thresholds keeping 99/95/90/80% of correct val crops (0.514/0.643/0.741/0.857). No gain.
- **R2 (crop-correctness classifier):** fitted on val crops with a pest label (target: label = photo's true label),
  5-fold photo-grouped CV, out-of-fold AUC 0.953; test and unsupported photos only scored by the model fitted on all val.
- **Selection (val):** 2,400 rules, 290 met the target. Selected (tie → fewer crops): R2 ≥ 0.5, scales 0.6+0.7, crop conf
  ≥ 0.9, 3 agree: val rescued 52 (50); test 62 (53), test macro recall 0.946 → 0.963, test_context 0.845 → 0.893;
  unsupported confident pest labels 42 → **60 (FAIL)**. Most precise: R2 ≥ 0.8, scale 0.7: test 13 (12), 42 → **44 (FAIL)**.
- **Field photo** (`Project Documents/Testing/aphids-strawberry-1664536528.jpg`): not rescued by either rule.
- **Decision:** not deployed (the gate was fixed before the run; it is not relaxed after seeing results).

## 2026-10-25 — multi-crop fallback experiment

Request: implement the multi-crop fallback plan ("langsung jalankan semuanya saja … kalo pada akhirnya solusinya tidak works
atau tidak baik, ya anggap saja itu sebagai experimen").

- **Code:** `sv/multicrop.py` (crop boxes, trigger, agreement rule, GPU cache, vectorised decision, selection, report, apply);
  `Predictor._multicrop` / `_describe` (refactor; a rule is used only if the card has `multicrop`); `sv multicrop` CLI.
- **Cache:** every photo + every crop (scales 0.4/0.5/0.6/0.7, half-overlap) through the production model, fp32/no TF32,
  GPU 1: val 2,456 photos / 148k crops, test 3,226 / 197k, test_context 206 / 13k, unsupported A/B/C 40/179/31.
  Whole-photo probabilities match the earlier `ood_report.json` (max difference 0.0003, fp16 storage). About 70 crops/s.
- **Bug found and fixed during the run:** scales are float32 in the cache, so `np.isin(round(scale, 2), [0.6])` never
  matched 0.4/0.6/0.7 and the first selection silently tested only 0.5. Now compared with a tolerance; the unit test uses
  float32 scales.
- **Selection (val only):** 1,620 rules. Target: accepted accuracy ≥ 95% overall and on rescued photos. **0 met it.**
  Baseline val: coverage 0.949, accepted-correct macro recall 0.919. The most precise rule: 38 rescues, 32 correct (84%).
  A trigger on confident "healthy"/"not an invertebrate" never rescued a val photo.
- **Measured once** (both experimental rules; see the README table): test macro recall 0.946 → 0.956 / 0.965, test_context
  0.845 → 0.868 / 0.888, but unsupported photos with a confident pest label 42 → 47 / 76 → **gate FAIL, not applied**.
- **Plantix sanity photos** (another session, © Plantix, not data): 7.jpg not rescued by either rule; 8.jpg (not confirmed
  strawberry) rescued as aphids only by the looser rule.
- **Live service:** not restarted. New code = live output on all 11 demo photos (label, confidence, familiarity, top-3, note).
- Step 4 (contract fields `crop_box`/`found_in_crop`, UI box) not done: it depended on passing the gate.
- **Tests:** 30 pass (4 new `MultiCropTests`: boxes, agreement rule, vectorised = predictor logic, predictor with/without rule).

## Phases

| Phase | Status | Evidence |
|---|---|---|
| 0 Audit | done | README "Phase 0" history in this log; `DEPENDENCIES.md` |
| 1 Data discovery | done (public data); JH data pending | `data/manifest_report.json`, `data/inat/photos.jsonl`, `data/afzaal/images.jsonl` |
| 2 Labeling schema + QC | done; **proposed**, not JH-approved | `docs/TAXONOMY.md`, `sv/validate.py`, `data/review/*.csv` |
| 3 Leakage-safe split | done | `data/split_report.json`, `sv validate` (group + near-duplicate checks) |
| 4 Baseline CNN | done | `runs/20261024-135522_baseline/report.md` |
| 5 Transfer learning | done (ConvNeXt-Tiny 224/288, ConvNeXt-Small) | `runs/*/report.md`, `runs/benchmark.md` |
| 6 Fair comparison | done, same splits and fp32 evaluation path | `python -m sv compare …`, README results table |
| 7 Threshold + abstention | done; τ provisional until JH sets error costs; two-level photo gate | `runs/production/report.md`, `runs/production/ood_report.md` |
| 8 Inference | done (CLI + local HTTP for the RAG block) | `sv/predict.py`, `sv/serve.py` |
| 9 Testing | done | `tests/test_pipeline.py` |
| 10 Docs | done | `README.md`, `docs/TAXONOMY.md`, `DEPENDENCIES.md`, `CLAUDE.md`, this log |

## Blocked / needs someone else

| Item | Needs | Effect |
|---|---|---|
| JH photos (expected ~2026-10-31) | JH | Damage-symptom classes, cyclamen mite, the real test set |
| Official class list, labeling rules, error costs (τ), confirmation of the assistant's context review | JH agronomist | `docs/TAXONOMY.md` → "Decisions that need a JH agronomist" |
| Commercial use | `--commercial-only` retrain or JH photos; review of ImageNet weight terms | About 70% of training images are CC-BY-NC |

## Next action

When JH photos arrive:

```bash
.venv/bin/python -m sv import-folder DIR --source jh
.venv/bin/python -m sv manifest
.venv/bin/python -m sv split
.venv/bin/python -m sv validate
scripts/retrain.sh
```

Then set the RAG `diagnosis_min_confidence` to the new card's τ. `tests/test_pipeline.py` fails until they match.

## Session history (2026-10-24)

1. **Phase 0 audit:** no vision stack. Approvals D1–D4 (venv + CUDA torch, ConvNeXt weights, Kaggle disease set, iNaturalist), then blanket approval.
2. **Collection:**
   - iNaturalist: UC IPM species, larva filter for caterpillars, 16 download workers.
   - Kaggle import.
   - Fixed: `/dev/shm` is 64 MB, so workers return numpy batches.
3. **Visual review:**
   - Tarsonemidae top-up = reed-gall mite photos, excluded.
   - All 599 "description mentions strawberry" photos reviewed. Text matches came from species names and *Arbutus*.
4. **Training:** baseline 0.40 val macro recall; ConvNeXt-Tiny 224 0.91; ConvNeXt-Small 0.915; **Tiny-288 0.920 (chosen on validation)**.
5. **Fixes:**
   - Evaluation was moved to fp32 (bf16 differed between GPUs).
   - Abstention target raised from 90% to 95%: at 90%, the threshold never abstained.
6. **Integration:**
   - `/vision` service on CPU; RAG connected; five end-to-end paths checked through the public API.
   - Watchdog fixes: the PID was the subshell's; the watchdog now reloads on promotion and card change.
7. **Data fixes:**
   - The cutworm top-up (Noctuinae) contained armyworms and other moths. Restricted to cutworm genera; cutworm recall rose from 0.75 to 0.90.
   - Casual-grade observations excluded.
8. **Retrain gate checked twice.** A baseline challenger was rejected; a same-recipe challenger was rejected on test_context (−0.05).
9. **New brief (strict dependency gate):**
   - Added `target_type`, `cause_status` and `verified_by` columns, and `sv validate`.
   - Evaluation now reads original files, exactly like inference. The cache's JPEG re-encoding flipped 10/200 predictions. TF32 is off in evaluation.
   - Added the unsupported-photo report and threshold trade-off, the benchmark, the taxonomy doc, prediction `note`, and the D5 request.
10. **RAG side (the next three bullets).**
    - Diagnosis is framed as "possible X: an AI photo prediction, not a confirmed diagnosis".
    - Organism display names; the healthy message no longer claims health.
    - Prompt version `.4`; advice cache regenerated.
11. **"Lanjutkan semuanya yang kamu rekomendasikan" (D5 approved):**
    - Collected 2,606 other-invertebrate photos with a per-taxon quota (12 taxa, ≤ 100 each), plus 1,516 context photos. Unreviewed context photos are now in a separate `unreviewed` split: neither trained nor evaluated.
    - Manifest: new images that bridge old groups across splits are dropped; "old" = the last validated split snapshot.
    - Candidates (19 classes, 288 px), chosen on validation: Tiny 0.916, **Small 0.922**. A Tiny + Small ensemble added only +0.0007, so it was rejected.
    - The gate now compares on the classes both models share: recall 0.939 vs 0.936, context 0.788 vs 0.798 (within tolerance), unsupported confident 43% vs 52%. **Promoted.**
    - Photo gate: a whole-image blur threshold rejected 0.8% of valid test photos (spotted-wing drosophila 5.6%). Tiled sharpness alone didn't help. A two-level gate (hard limit from radius-3-blurred validation photos; soft zone kept only if confident) rejects 0.07% while catching 100% of radius ≥ 3 blur.
    - RAG: `strawberry_other_invertebrate` label with its own message; whitefly advice regenerated, so it has a supported chemical step again. Pillbugs have no chemical source in UC IPM, which is correct.
    - A clean venv install from `requirements.txt` passed the test suite.
12. **E2E brief, decision D1 (whiteflies): "train our own whitefly model, maximum accuracy".**
    - Found: whitefly test recall 0.88 overall, but **0.69 for *Trialeurodes vaporariorum*** (greenhouse whitefly, the strawberry species). Research-grade *T. vaporariorum* photos on iNaturalist had run out (123 observations). 16 whitefly test photos were labelled aphid/thrips/spider mite with confidence ≥ τ.
    - Collector: per-class `max_photos`, `needs_id_core` and `collect-inat --only LABEL`. Whiteflies: look-alike genera first (*Trialeurodes*, *Aleyrodes*, *Bemisia*), then needs-ID *T. vaporariorum*. The Aleyrodidae top-up (crown and giant whiteflies, which look different) is no longer collected. 797 new photos, visually spot-checked (96 thumbnails; almost all whitefly adults or nymphs, a few unclear).
    - `sv split`: needs-ID photos go to train only (others → `unreviewed`); `sv validate` enforces it. Bug fixed: an observer whose only earlier photos were unreviewed context photos sent new photos to `unreviewed`.
    - Challenger `20261024-195356_convnext_small_288` (same recipe), chosen on validation (best val macro recall 0.920):

      | On the current test split | Production | Challenger |
      |---|---|---|
      | Whitefly recall | 0.881 | **0.947** |
      | *T. vaporariorum* recall (36 photos) | 0.694 | **0.944** |
      | Whiteflies labelled as another pest with confidence ≥ τ | 21 | 9 |
      | Other pests labelled whitefly with confidence ≥ τ (test / test_context) | 3 / 7 | 14 / 12 |
      | Test macro recall (shared classes) | 0.9385 | 0.9371 |
      | test_context accuracy | 0.788 | 0.773 |
      | τ (val, 95% accepted accuracy) | 0.769 | 0.696 |
      | Unsupported photos labelled with confidence ≥ τ | 43.2% | **56.0%** |
      | … of which with a label that gets pest advice | 39.6% | 45.2% |

    - **Gate: not promoted** (unsupported-photo check failed). Most of the rise is reed-gall mite photos called leafrollers (24 → 44), from the lower τ: the larger, easier whitefly validation set lets the 95% target be met at a lower threshold. Choosing τ by the unsupported-photo set would be tuning on a test set, so it wasn't done.
    - Tried next (user request, 2026-10-24 evening): a **class-balanced τ rule** (`choose_threshold(..., balanced=True)`). On the stored validation predictions it **lowered** τ: production 0.769 → 0.738, challenger 0.696 → 0.681. So class mix was not the cause, and the rule was **not adopted** (the default stays plain; the option and its tests remain).
    - At the same τ (0.80, `ood_report.json → tradeoff`), the challenger itself is more confident on unsupported photos: A 55% → 72.5% (mostly cyclamen/broad mites called whiteflies), B 29% → 31%, C 74% → 77%. Its lower τ comes from being more accurate on validation.
    - **No retrain:** the data, recipe and seed are the same as for `20261024-195356` (manifest written 19:53:29, training started 19:53:56), so it would reproduce the same model. Retraining with other seeds until one passes the gate would be gaming the gate.
    - **Open decision (user):** whitefly-as-mite labels are harmless now that whiteflies are out of scope (expert referral). But labels that would get pest advice still rise: 39.6% → 45.2%, mostly reed-gall mites called leafrollers. JH photos (cyclamen mite as a class, real field images) are the real fix.
13. **Experiment round (2026-10-24 night → 25), user: "lakukan semua rencana dan tahap baru, termasuk yang experimen".** Approvals D7 (BioCLIP 2), D8 (timm, ImageNet-22k ConvNeXt), D9 (large photos, nymph top-up).
    - **Two sessions:** a second Claude session wrote the recipe code (`data.py`, `train.py`, `models.py`, flags), then handed over; this session ran everything else. They coordinated by message.
    - **Data (WP2):**
      - iNaturalist Life Stage annotation for 13,769 observations; +200 spittlebug nymphs; +106 *Lygus* nymphs (at genus level: species-level nymph IDs don't exist); +6 aphid nymphs; +17 host-plant-field context photos (8 reviewed into test_context); 1024 px copies of all 16,354 iNaturalist photos (integrity pass).
      - Then frozen for all experiments.
    - **Evaluation set (WP1):** per-photo review of the 198 (now 206) test_context photos (`data/review/context_visibility.csv`): pest visible 167, unsure 20, not visible 11, only spittle foam 8. Reports add `test_context_visible` and test accuracy by life stage.
    - **Runs:** same seed and data, chosen on validation macro recall only; test numbers read afterwards.

      | Run | Val | Test macro | test_context | context, pest visible |
      |---|---|---|---|---|
      | C0 control (ConvNeXt-Small IN-1k, 288) | 0.9172 | 0.9394 | 0.796 | 0.886 |
      | E1a pad + crop scale 0.6 | 0.8971 | 0.9136 | 0.786 | 0.862 |
      | E1b crop scale 0.6 | 0.9165 | 0.9308 | 0.825 | 0.904 |
      | E2 1024 px photos, 384 px input | 0.9256 | 0.9468 | 0.830 | 0.904 |
      | E3 aux heads (species, group, stage) | 0.9206 | 0.9392 | 0.840 | 0.928 |
      | E5 ConvNeXt-Small ImageNet-22k | 0.9365 | 0.9503 | 0.840 | 0.946 |
      | E6a BioCLIP 2 linear probe | 0.9504 | 0.9661 | 0.845 | 0.934 |
      | E6b BioCLIP 2 fine-tune | 0.9509 | 0.9715 | 0.840 | 0.940 |
      | K1 E5 + E2 | 0.9393 | 0.9507 | 0.840 | 0.928 |
      | K2 E6b + 1024 px photos | 0.9532 | 0.9720 | 0.874 | 0.964 |
      | **K3 K2 + aux heads (chosen)** | **0.9552** | **0.9738** | **0.874** | 0.940 |

    - **Rejected:**
      - E7 ensemble K2+K1 (val 0.9524 < 0.9532, twice the CPU cost);
      - E8 distillation (not needed: 0.5 s/photo on CPU is under the 1 s target);
      - E4 test-resolution (BioCLIP's ViT has a fixed 224 px input).
      - Rule set before K3's evaluation: a difference under 0.001 picks the simpler model. K3 won by 0.002.
      - After the choice: K2 scored higher on the pest-visible context subset (0.964 vs 0.940). Not switched, since that would be choosing on test.
    - **E6c familiarity gate:** kNN cosine similarity to training features; threshold keeps 95% of validation. On the old production model, BioCLIP features cut confidently labelled unsupported photos 43% → ~18%, its own ConvNeXt features → ~32%.
      - Built into `sv evaluate`/`sv predict` for every model with a feature layer (`unfamiliar` + `familiarity` in the response).
      - The RAG block sends `unfamiliar` photos to an expert.
      - Note: the unsupported sets were looked at when deciding to add the gate; the threshold itself comes from validation.
    - **Gate:** K3 promoted. On the same frozen data, with the familiarity gate for both:

      | | Old production | K3 |
      |---|---|---|
      | Test macro recall | 0.9275 | 0.9738 |
      | test_context | 0.791 | 0.874 |
      | Unsupported photos labelled confidently | 28.4% | 25.2% |
      | … of which with advice-giving pest labels | — | 18.4% (46/250) |
      | Cyclamen/broad mites | | 30% abstain; 15 called whiteflies → expert, 10 spider mite |
      | Reed-gall mites | | 94% abstain |
      | Look-alike caterpillars | | 23% abstain |

    - **Bugs found and fixed:**
      - the blur gate was calibrated on 1024 px photos, which raised its hard limit; false rejections went 0% → 1.3% → back to 0% after reverting to medium photos;
      - the inference-consistency test read medium photos while evaluation read large ones;
      - queue waiters used `kill -0`, which is true for zombies (the lesson already noted here); they now check the process state.
    - **Spittlebugs in strawberry context photos:** 12/13 correct (was 5/13). Test accuracy on nymph photos 0.92.
14. **Plan completion (2026-10-25), user: "evaluasi … itu udah semua dilakukan atau belum; kalau belum, lanjutkan sampai selesai".**
    - **Runs that were missing:**
      - E1a pad alone (val 0.9036, rejected);
      - K4 = ConvNeXt-22k + 384 + 1024 px + aux heads, the plan's E5 variant because E3 beat C0 by more than 0.003 (val 0.9442: the best ConvNeXt, still below BioCLIP).
    - **E4 multi-view TTA** at 224 px (validation only): adding a zoomed view gave +0.0028 for both K2 and K3. That is under 0.003, at twice the CPU cost, so it was not adopted.
    - **Per run:** every run re-evaluated with the familiarity gate, plus the unsupported-photo report and CPU latency (`sv benchmark`). The table is in README "Results".
    - **Tie rule (plan C16: under 0.003 = tie → cheaper):** K3 0.9552 vs K2 0.9532 is a tie. K2 is cheaper (499 vs 511 ms) and simpler (no aux heads). This session had used 0.001, which picked K3, and the plan's rule was applied now.
    - **`sv gate K2` vs production K3: promoted** (recall 0.972 vs 0.974 within tolerance; context 0.874 = 0.874; unsupported confident 21.2% vs 25.2%). τ 0.1981 copied to the RAG config; services restarted; `kb e2e` 14/14.
    - **E5 scenario:** no test or validation pest photo has confidence below τ = 0.198, so it now checks the familiarity-gate referral.
    - `sv serve --run RUN` was added for end-to-end comparisons of other runs.

