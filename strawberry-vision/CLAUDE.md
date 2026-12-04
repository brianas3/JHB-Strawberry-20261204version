# CLAUDE.md — strawberry-vision

Workflow block 1, "Identify pest from a photo": a fine-tuned vision model for **strawberry, Pests and Disorders → Invertebrates** (UC IPM). It is the user's own block, kept separate from `../strawberry-rag/`. The two meet only through:
- `../strawberry-rag/labels.yaml`, for the label names (a test checks that every class is a label there);
- `../strawberry-rag/contracts/vision_response.schema.json`, for the output format;
- the RAG config: `integration.vision_url` = `http://127.0.0.1:8030/vision`, and `advisor.diagnosis_min_confidence` = this model's τ.

Never import code across blocks.

## Commands

Run from this folder with its own venv (`.venv/`, torch 2.11 cu128). See README for the full pipeline.

```bash
.venv/bin/python -m sv collect-inat [--update]     # iNaturalist (taxa from config.json), downloads photos
.venv/bin/python -m sv import-kaggle               # Afzaal disease zip → strawberry_not_invertebrate
.venv/bin/python -m sv import-folder DIR --source jh   # JH / grower photos (<label>/<group>/*.jpg or labels.csv with group_id or field,plot,date; refuses ungrouped photos)
.venv/bin/python -m sv manifest && .venv/bin/python -m sv split && .venv/bin/python -m sv validate
.venv/bin/python -m sv contact-sheet LABEL [--context] # grid for visual review → data/review/
nohup .venv/bin/python -m sv train --model bioclip2 --image-size 224 --photo-size large --aux taxon,group,life_stage --gpu 1 > logs/train.log 2>&1 &   # production recipe
.venv/bin/python -m sv evaluate RUN && .venv/bin/python -m sv compare RUN… && .venv/bin/python -m sv promote RUN
.venv/bin/python -m sv evaluate RUN --out DIR [--as-deployed]   # re-evaluate without touching RUN; --as-deployed = its own card + bank on its published photos
.venv/bin/python -m sv jh-eval [--check-live http://127.0.0.1:8030/vision]   # live card on the clean JH photos (data/jh_dropbox) → reports/jh_field_eval_<date>.*
.venv/bin/python -m sv ood && .venv/bin/python -m sv benchmark RUN…   # unsupported photos + threshold trade-off; speed
scripts/retrain.sh                                 # production recipe; champion/challenger; promotes only if not worse
CUDA_VISIBLE_DEVICES=0 nohup .venv/bin/python -m sv retrain --no-promote --tag exp_NAME --gpu 0 > logs/retrain_exp_NAME.log 2>&1 &   # experiment: gate runs + logs, never promotes; production's re-evaluation kept in RUN/champion_reeval
.venv/bin/python -m sv retrain-report RUN          # side-by-side challenger vs champion → reports/retrain_exp_<date>.* (run `sv jh-eval --run RUN --tag RUN` and `--run RUN/champion_reeval --tag champion_reeval` first)
.venv/bin/python -m sv collect-host · fetch-annotations · download-inat --size large --manifest-only   # context, life stage, 1024 px
scripts/start_vision.sh | start_watchdog.sh | status.sh | stop.sh | start_weekly_collect.sh
.venv/bin/python -m sv multicrop RUN collect|collect-features|select|report · sv croprej RUN   # crop experiments (sv/experiments/, not deployed)
.venv/bin/python -m unittest discover -s tests     # offline (tests by topic; tests/helpers.py = sandbox + tiny model)
```

## Things learned the hard way (2026-10-24)

- **`/dev/shm` is only 64 MB here.** DataLoader workers must not return tensors: they return uint8 numpy batches (`collate_numpy`), and `data.to_device` normalises on the GPU. If a crash leaves `/dev/shm/torch_*` files owned by genai01, delete only those.
- **Capture the right PID:** `cd "$ROOT" && nohup python … &` stores the subshell's PID, and killing it leaves Python holding the port. Put `cd` on its own line. `ensure_running.sh` also frees the port and reloads when `/health` doesn't show the production run.
- **`pgrep -f "sv collect-inat"` inside a wait loop matches the loop's own command line.** Use `[s]v …` or wait on a log line.
- **Evaluation must use the inference path:**
  - it reads the original files (`ManifestDataset(from_original=True)`) in full fp32 with TF32 off;
  - the JPEG cache flipped 10/200 predictions, and bf16/TF32 differed between GPU and CPU;
  - training uses the cache with bf16 autocast;
  - since 2026-11-10 (PLAN #14) evaluation decodes and gates every photo with the service's own code (`sv/photo.py`: `decode`, `photo_gate`, `outcome`), scores familiarity against the stored fp16 bank and applies the card's rounded T/τ; `predictions_*.csv` carry `familiarity` and `outcome`;
  - `tests/test_production.py::ProductionModelTests` checks label, confidence, familiarity and outcome against the newest `reeval_as_deployed_*` predictions (140 real photos).
- **Serve on CPU** (BioCLIP 2: about 0.5 s per photo; `SV_DEVICE` overrides). The GPUs are shared and busy.
- **iNaturalist "description mentions strawberry" is only a hint:** it also matches species names ("strawberry root weevil") and *Arbutus* ("strawberry tree"). Only visually reviewed photos (`data/review/context_review.csv`) form `test_context`.
- **Top-up taxa can bring junk:** Tarsonemidae brought 179 reed-gall photos. Check a contact sheet of every class, especially extended taxa, and list bad taxa in `config.json → exclude_taxa`.
- **Caterpillar classes need the Larva annotation filter.** Most moth observations are adults.

- **Unreviewed context photos are kept in split `unreviewed`** (never trained, never evaluated). Review them with `contact-sheet --context` + `data/review/context_review.csv` before they count.
- **The photo gate has two levels** (`blur_hard_threshold`, `blur_threshold` in the model card): a soft photo is kept only if the model is confident. A single whole-image threshold rejected sharp macro photos of small insects.
- **Promotion compares on shared classes** (`sv gate`), so adding a class is judged fairly. Since 2026-11-10 (PLAN #12) it decides on **validation** macro recall only; the unsupported-photo test is a veto; test and test_context are logged, never used. Production is re-evaluated in a temporary `runs/.gate-*` copy, so a losing or failed retrain leaves the live card, bank and τ byte-for-byte unchanged. Cards, banks and reports are written atomically.
- **The manifest moved after the production evaluation:** the 2026-10-31 weekly collection added 1,904 photos (308 test, 251 val, 1,334 train). A plain `sv evaluate` of production on today's manifest gives τ 0.2004 instead of 0.1981. To measure the live model, use `--as-deployed` (its own card and bank on its published photos); never re-evaluate production in place.
- **Live inputs are limited** (`sv/photo.py`, PLAN #11): any decoding error → "not a readable image"; > 40 MP decoded → "too large"; JPEGs over 16 MP are decoded at reduced scale (draft), so photos up to 16 MP decode exactly as before. The server answers 400/411/413 for bad requests, 503 when 2 photos are already being analysed for 30 s, 500 if the model fails, and has a 30 s socket timeout.
- **After every re-evaluation of the production run its τ can change.** Copy it to the RAG `diagnosis_min_confidence` (a test fails otherwise). The watchdog reloads the service when the card's threshold changes. After a code change, restart the service yourself (`scripts/stop.sh vision && scripts/start_vision.sh`).

- **Recipe per run** (`data.recipe_of`): image size, crop/pad, crop scale, photo size (medium/large), test size, aux heads, normalisation (`model.norm`). It lives in `config.json` / `model_card.json`, so evaluation and inference reproduce the training preprocessing. Old cards get the original defaults.
- **The backbone matters most** (2026-10-25 round, same data and seed): ConvNeXt IN-1k 0.917 → IN-22k 0.937 (0.944 with 1024 px, 384 px, aux heads) → BioCLIP 2 fine-tuned 0.951–0.955 val macro recall. Production = K2 (BioCLIP 2 + 1024 px photos), chosen over K3 (+ aux heads) by the plan's tie rule: under 0.003 = tie → simpler or cheaper. Padding hurt (−0.02); a gentler crop did nothing.
- **Familiarity gate** (`sv/knn.py`): a photo whose features are unlike the 10 nearest training photos (threshold keeps 95% of val) gets `abstain` + `unfamiliar`, even with a confident softmax. `sv evaluate` writes `knn_bank.pt` and the card's `knn`, for any model with a feature layer.
- **Very accurate models get a very low τ** (BioCLIP K2: 0.20), because 95% accepted accuracy is reached without softmax abstention. Unsupported photos are then handled by the familiarity gate, not by τ.
- **Calibrate the blur gate on the medium (500 px) photos**, whatever the model reads. On 1024 px photos the radius-3 reference blur is too mild after the 512 px downscale, and 1.3% of valid photos were rejected.
- **A waiter must check for zombies:** `while kill -0 PID` never ends here. Use `ps -o stat= -p PID | grep -qv Z`.
- **Lygus nymphs exist only at genus level on iNaturalist** (0 research-grade at species level), so `stage_topup` also uses the extended taxa.
- **BioCLIP 2 loads through `hf-hub:imageomics/bioclip-2`** (cached in ~/.cache/huggingface). On CPU it takes about 0.5 s/photo; the service is restarted with `scripts/stop.sh vision && scripts/start_vision.sh`.

- **Multi-crop fallback (`sv/experiments/multicrop.py`) and crop rejectors (`sv/experiments/croprej.py`) failed their gates (2026-10-25):** crops
  raise recall but also give confident pest labels to off-topic photos (reed galls). A crop-correctness classifier
  (R2) reached ≥ 95% rescued precision on val, not on test (85%), and still added unsupported labels. Not in
  production. Small pests on whole field photos need field training photos, not cleverer cropping.
- **Compare float32 values with a tolerance:** a `np.isin` on rounded float32 crop scales silently matched nothing.

## Working rules

- **Dependencies (strict gate again since the 2026-10-24 brief):**
  - D1–D4 are approved; D2b and CC-BY-NC were approved under the earlier blanket approval.
  - Any **new** package, download, API, dataset or new data purpose needs explicit approval first. D5 (beneficial/other-invertebrate photos), D6 (whitefly top-up), D7 (BioCLIP 2), D8 (timm, ImageNet-22k) and D9 (1024 px photos, nymph top-up) were approved and used (2026-10-24).
  - Record everything in `DEPENDENCIES.md`.
- **Claims:**
  - Labels name the organism visible (`target_type: pest_observed`), never the cause of damage.
  - Every prediction carries `note`.
  - `damage_*` and `healthy_verified` only come from expert-annotated data (`docs/TAXONOMY.md`, enforced by `sv validate`).
  - The taxonomy is proposed until JH approves it.
- **Make technical decisions yourself.** Choose on validation only, and report test numbers after the choice. Never tune on test or test_context.
- **Splits are stable and group-aware.** Never reassign existing rows. New data joins its group's split or gets a hash-based one.
- **Data honesty:**
  - Never invent classes, labels or results.
  - The assistant's visual review is "to be confirmed by JH".
  - Synthetic images only for interface tests, labeled as such.
- **Keep license and attribution per image.** `commercial_ok` marks CC0/CC-BY (and JH's own photos). Train with `--commercial-only` before any commercial use.
- **Abstain when unsure:** blurry or small photo → `image_ok: false`; confidence < τ → `abstain` (the RAG block sends the grower to an expert). A prediction is not a diagnosis.
- **Long jobs** (training, collection) run under `nohup … &` with a log in `logs/`. Check `nvidia-smi` first and pick the freer GPU with `--gpu`.
- **Report to the user in Indonesian.**
