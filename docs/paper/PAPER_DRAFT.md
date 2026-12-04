# A Grounded, Abstaining Pest Advisor for California Strawberry Growers: Photo Identification, Cited IPM Advice and Weather Risk

**Draft, 2026-11-10.** Capstone project with JH Biotech, Inc., National Chengchi University (NCCU), Fall 2026.

**Authors:** [AUTHOR NAMES AND ORDER: placeholder] · [AFFILIATION LINE: placeholder] · [CORRESPONDING AUTHOR / EMAIL: placeholder]
<!-- The 30 Oct deck lists Group 1 as Andrew (112zu1026), Bernard (114266019), Farhan (115703156): Project Documents/JH_Biotech_AI_Proposal_Progress_2026-10-30.pdf p.1. Author order, roles and whether the weather block is credited to Farhan are open (TODO E9, Summary/07 A3, A13). -->

> **How to read this draft.** Every number has its source file in an HTML comment right after it (visible in the raw
> Markdown). Numbers that the overnight run of 2026-11-10 could change were re-checked against that night's reports
> and updated (each with its source); see `docs/TODO.md` and `/workspace/users/genai01/.overnight/reports/`.
> References [1]–[25] were each opened and checked on 2026-11-10; the list is at the end.

---

## Abstract

Strawberry growers who find an insect or mite on their plants need to know what it probably is and what a trusted
integrated pest management (IPM) guide recommends, quickly and without being sold a wrong spray. We present a
four-part advisor built with JH Biotech for the 21 invertebrate pests on the University of California IPM (UC IPM)
strawberry page. A fine-tuned BioCLIP 2 classifier names the probable pest from a grower's photo and abstains when the
photo is unclear, unfamiliar or below a validation-chosen confidence threshold. A retrieval-augmented generation (RAG)
layer answers from 481 UC IPM passages: hybrid BM25 + dense retrieval with a cross-encoder reranker, an LLM that may
only write steps citing a retrieved passage, code that drops steps with uncited numbers, and a second LLM that judges
each claim. A rule-based weather service turns Open-Meteo data and UC IPM degree-day models into a county-level risk,
and JH products are passed through by code only when their label lists strawberry and the pest. On 3,226 held-out test
photos the classifier reaches 0.971 accuracy; on 206 photos of pests on real strawberry plants it reaches 0.874, and the
whole system gives correct advice for 85% of them, refers 10% to an expert and gives wrong advice for 2%. About 76% of
LLM-written advice steps are judged fully supported by their cited passage. All 14 acceptance scenarios pass. The main
limits are field photos (none from growers yet), look-alike pests outside the scope, and licences that restrict the
system to educational use today.
<!-- 21 pests: docs/GOALS.md; 481 passages: strawberry-rag/README.md line 6; 0.971 / 0.874: strawberry-vision/runs/production/report.md (test, test_context rows); 85/10/2: strawberry-rag/reports/photo_eval_final_k2_2026-10-25.md (175/20/4 of 206); 76%: strawberry-rag/reports/answer_eval_variance_llm_q7_dev.md (mean 0.762) and answer_eval_variance_t2_heldout.md (0.765); 14 scenarios: strawberry-rag/reports/e2e_2026-11-10.md -->
<!-- Checked after the overnight run (2026-11-10): the live-equivalent re-evaluation confirms 0.971 (test) and 0.874 (test_context) with identical labels (strawberry-vision/runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/report.md); the 7B rerun mean is 76.8% (strawberry-rag/reports/faithfulness_experiment_2026-11-10.md); 14/14 acceptance again (strawberry-rag/reports/e2e_2026-11-10_032928.md). The end-to-end 85/10/2 table was not rerun (model and τ unchanged). -->

---

## 1. Introduction

JH Biotech, Inc. sells biological crop-protection products and wants an assistant that helps growers in California
recognise insect and mite pests on strawberries and act on trusted advice. The client stated three needs: identify the
pest in a grower's photo with a confidence score, predict regional pest risk from the weather per county, and recommend
treatment and prevention grounded in trusted guides and JH product labels.
<!-- Project Documents/JH_Biotech_AI_Proposal_Progress_2026-10-30.pdf p.2 ("Identify", "Predict", "Recommend") -->

Two properties make this harder than a classification benchmark. First, **a wrong answer is costly**: advice to spray
the wrong product wastes money, can harm beneficial insects and can break label law, so the deck we presented to JH
states that "grounding is mandatory". Second, **the data are thin where it matters**: public photos show pests close up,
mostly off the plant, while growers photograph whole leaves in a field; there are almost no expert-labelled damage
photos, and no outbreak records to validate a risk model.
<!-- quote: Project Documents/JH_Biotech_AI_Proposal_Progress_2026-10-30.pdf p.2; data limits: strawberry-vision/README.md lines 19, 201-205 -->

We therefore designed the system around three principles:

1. **Narrow, explicit scope.** Exactly the 21 invertebrates on UC IPM's strawberry page. Diseases, weeds, other crops
   and off-list invertebrates (for example whiteflies) are recognised as out of scope and sent to an expert.
   <!-- docs/GOALS.md "Scope" and "Out of scope" -->
2. **Abstain rather than guess.** The vision model may say "retake the photo", "not an invertebrate", "maybe a
   beneficial" or "not sure, ask an expert"; the answer layer returns cited UC IPM excerpts instead of failing.
3. **The LLM writes; code decides.** The LLM never sees the photo, never chooses a product and never sets a risk level.
   Every advice step must cite a retrieved passage, and code and a second model check it.
   <!-- Project Documents/Summary/02_sistem_dan_status_live.md ("LLM tidak pernah melihat foto"); strawberry-rag/docs/DESIGN.md §9 -->

**Contributions.** (i) An end-to-end, four-block advisor whose blocks meet only through versioned JSON contracts;
(ii) a vision pipeline with group-wise splits, calibrated abstention and a nearest-neighbour familiarity gate, evaluated
on separate "close-up" and "real strawberry plant" test sets and on 250 photos of unsupported pests; (iii) a RAG answer
layer with citation-and-number validation and an LLM claim judge, evaluated on held-out questions; (iv) a weather-risk
service that uses UC IPM's own numbers where they exist and labels every other cut-off as a draft for agronomist review;
(v) an honest account of what failed (multi-crop rescue, crop-level rejectors, a larger writer model) and why.

---

## 2. Related work

**Biological image classification.** CLIP showed that contrastive pre-training on image–text pairs yields transferable
visual representations [3]. BioCLIP adapted this to the tree of life with the TreeOfLife-10M dataset [1], and BioCLIP 2
scaled it to TreeOfLife-200M (214 million organism images) [2]; we fine-tune BioCLIP 2. Insect-pest recognition has a
large benchmark in IP102 [4], and plant-disease recognition from leaf images was shown to be feasible at scale by
Mohanty et al. [5]. Our photos come mainly from iNaturalist, whose species dataset is fine-grained and heavily
imbalanced [6], and our "not an invertebrate" rejection class uses the strawberry disease dataset of Afzaal et al. [7].

**Abstention and out-of-distribution detection.** Selective classification gives a classifier a reject option tuned to
a target risk [8]; we choose the threshold τ on validation so that accepted predictions reach a target accuracy.
Temperature scaling is a simple and effective post-hoc calibration method [9], which we apply before thresholding.
Deep nearest-neighbour distances in feature space are a strong out-of-distribution signal [10]; our familiarity gate
uses the mean cosine similarity to the 10 nearest training photos.

**Retrieval-augmented generation.** RAG combines a generator with a retrieved non-parametric memory [11]. Our retriever
fuses BM25 [12] and dense retrieval with BGE embeddings [13] (dense retrieval in the style of DPR [14]) by reciprocal
rank fusion [15], then reranks with a cross-encoder [16]. Balaguer et al. compare RAG and fine-tuning on an agriculture
case study [17]; we use RAG only, because the knowledge base must stay citable and replaceable.

**Checking generated claims.** LLMs hallucinate across generation tasks [18]. FActScore evaluates long-form text as
atomic facts supported or not by a knowledge source [19], RAGAS scores faithfulness of RAG answers to their retrieved
context [20], and LLM-as-a-judge studies show both the usefulness and the biases of LLM graders [21]. Our claim check
follows the same idea per advice step, against the single passage the step cites, and treats the judge as a filter
whose verdicts still need agronomist review.

**IPM decision support.** Decision support systems for crop protection range from warning services to web-delivered
tools that combine several data sources [22]. Degree-day models, which accumulate heat units between developmental
thresholds to time pest management, are the standard UC method [23]. Our weather service implements UC IPM's
degree-day models for lygus bugs and spider mites and states where it falls back to calendar seasons.

**Models used.** Answers are written by open-weight models: Qwen2.5 [24] locally and gpt-oss [25] through a hosted API.

---

## 3. System overview

```mermaid
flowchart LR
  G[Grower phone<br/>Flutter web app] -->|photo + county| A[App site :8040<br/>POST /app-api/analyze]
  A --> R[RAG API :8010<br/>POST /analyze, MCP]
  R -->|photo| V[Vision :8030<br/>BioCLIP 2 + gates]
  V -->|label, confidence, image_ok, target_type| R
  R -->|pest_group| K[(UC IPM KB<br/>481 passages)]
  R -->|cached or live| L[LLM writer + claim judge]
  R -->|county, pest_group, date| W[Weather risk :8050<br/>Open-Meteo + UC IPM rules]
  R -->|pest_group| P[(jh_products.yaml<br/>empty until JH review)]
  R -->|four-part answer| A
```

The system has four blocks, each a separate service with its own environment
(`CLAUDE.md`, `.overnight/COMMON.md`):

| Block | Input → output | Contract |
|---|---|---|
| Vision (block 1) | photo → `label`, `confidence`, `image_ok`, `target_type`, `note` | `strawberry-rag/contracts/vision_response.schema.json`; labels in `strawberry-rag/labels.yaml` |
| RAG / API (block 2) | photo or label + county → four-part answer | `strawberry-rag/contracts/analyze_response.schema.json`, `contracts/openapi.json` |
| Weather risk (block 3) | county, pest group, date → `risk_status`, `level`, `reason` | `strawberry-rag/contracts/risk_response.schema.json` |
| Products (Ben's table) | pest group → verified JH products | `strawberry-rag/contracts/jh_products.schema.json` |
| Grower app | shows the message first, then the four parts | `analyze_response.schema.json` |
<!-- docs/GOALS.md "Owners and hand-over contracts"; CLAUDE.md "Layout" -->

No block imports another block's code; they meet through `labels.yaml`, the JSON schemas and three RAG settings
(`integration.vision_url`, `integration.risk_url`, `diagnosis_min_confidence` = τ). A test fails if τ in the RAG
configuration drifts from the vision model card. <!-- CLAUDE.md; strawberry-vision/README.md line 141 -->

**The four-part answer** (`docs/GOALS.md`, "Goal"): (1) the possible pest group, always worded as "an AI photo
prediction, not a confirmed diagnosis"; (2) identification, monitoring and treatment steps in IPM order, each citing
its UC IPM page; (3) today's weather risk for that pest in the grower's county; (4) JH products verified for that pest,
otherwise "pending JH review". If a partner service is down, the answer still comes back with that part marked
unavailable (acceptance scenario E10).

**Grower app.** A Flutter mobile web app with two tabs, Scan (camera or file, county, 11 sample photos) and History
(kept on the phone), calling a keyless endpoint limited to 10 photos per minute per phone.
<!-- Project Documents/Strawberry_Pest_Advisor_Progress_2026-10-30.pdf p.13; CLAUDE.md line 9 -->

---

## 4. Data

### 4.1 Knowledge base: UC IPM

We crawled two UC IPM sources for strawberry: the Pest Notes pages under "Invertebrates" (primary, 21 pages) and the
Pest Management Guidelines for strawberry (supplementary), plus one approved "Cultural Tips" page that may support but
never alone answer a question. The crawler identifies itself, obeys robots.txt and waits 3 s between requests.
Pages for three off-list pests stay on disk for provenance but are not indexed.
<!-- strawberry-rag/config.yaml crawl.seeds, extra_urls, scope.exclude_pest_groups; strawberry-rag/docs/DESIGN.md line 29; strawberry-rag/README.md lines 128, 198-200 -->

Each page is parsed into sections tagged with an information category (identification, life cycle, damage,
monitoring, biological, cultural, organic, chemical control, management, overview) and chunked without crossing a
heading; every PMG treatment-table entry (product, rate, REI/PHI) becomes its own chunk so that a citation points at
exactly one product. **Result: 40 documents → 481 chunks, median 101 words (range 7–285)**; the knowledge-base check
(`kb verify`) passes 14/14. Text is © Regents of the University of California and licensed for educational use (§8).
<!-- strawberry-rag/docs/DESIGN.md lines 64-80; strawberry-rag/README.md line 128 ("verify passes 14/14"); 481 lines in strawberry-rag/data/chunks/chunks.jsonl (wc -l, 2026-11-10) -->

**Question sets.** Retrieval: 30 dev questions (27 in scope), 24 held-out questions (#1, 22 in scope) written before any
result and never used for tuning, and 24 further held-out questions (#2) written for one routing decision. Answers: a dev
set of 28 in-scope + 10 out-of-scope questions (every pest at least once), and a held-out set of 15 in-scope + 8
out-of-scope questions.
<!-- strawberry-rag/reports/retrieval_eval_route1_dev_hybrid.md, retrieval_eval_route1_heldout_hybrid.md, retrieval_eval_route1_heldout2_hybrid.md (query counts); strawberry-rag/README.md lines 156, 145; strawberry-rag/reports/answer_eval_variance_t2_heldout.md -->

### 4.2 Vision data

| Source | Use | Count |
|---|---|---|
| iNaturalist (research grade; species UC IPM names for strawberry, plus flagged genus/family top-ups for thin classes; caterpillars larvae only) | 17 pest classes + healthy strawberry | part of 18,813 |
| iNaturalist beneficials and other invertebrates (≤ 100 per taxon) | "other invertebrate" rejection class | part of 18,813 |
| Kaggle strawberry disease photos (Afzaal et al. [7]) | "not an invertebrate" rejection class | 2,459 |
| Top-ups | whiteflies 797; spittlebug nymphs 200, *Lygus* nymphs 106, aphid nymphs 6 | included |
| Removed in review | reed-gall mite photos 179, non-cutworm genera 115, casual-grade 10, exact duplicates 48 | excluded |
<!-- strawberry-vision/README.md lines 66-86; Project Documents/Strawberry_Pest_Advisor_Progress_2026-10-30.pdf p.5 -->

The data were frozen on 2026-10-24 22:50 at **18,813 images and 20 labels**. Every iNaturalist photo keeps its licence
and attribution. **Splits are by group:** one group is one iNaturalist observer, merged with near-duplicates; whole
groups go to one split, so 0 groups span splits and no held-out photo is within 4 dHash bits of a training photo.
Sizes: train 11,320, validation 2,465, test 3,229, test_context 206, unreviewed 1,593. Cyclamen mite had too few images
(28 for training) and is not a model class, leaving **19 classes** trained on 11,292 images and evaluated on 2,456
validation and 3,226 test images (the gap is presumably the unscored cyclamen-mite images; the README counts 3 in test).
<!-- strawberry-vision/README.md lines 81, 86, 88-92; strawberry-vision/runs/production/config.json (dropped_classes_too_few_images: strawberry_cyclamen_mite 28; sum of train_counts 11,292; sum of val_counts 2,456); strawberry-vision/runs/production/report.md (test 3,226). The cyclamen explanation of the 9 validation images is an inference. -->

**test_context** contains photos whose iNaturalist description mentions strawberry and that a visual review confirmed
show the pest on a strawberry plant. The review was done by the project's AI assistant and awaits JH confirmation, and
161 of the 206 photos are iNaturalist `needs_id` (community identification not yet agreed), so this set's labels are
less certain than the test set's. Four of its photos come from photographers who also have photos in training.
<!-- strawberry-vision/README.md line 93; docs/PLAN.md #13 (161 of 206 needs_id; 4 photographer overlaps) -->
Scored by label status (the deployed model through the live-equivalent evaluation), research-grade photos reach 0.933
(45 photos) and `needs_id` photos 0.857 (161); without the four overlap photos the set scores 0.876 (202 photos,
macro recall 0.911).
<!-- strawberry-vision/runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/report.md lines 39-41 (as-deployed re-evaluation, 2026-11-10) -->

**Unsupported-photo sets** (never trained on): A, broad/cyclamen mites (in scope, not a class), 40 photos; B, reed-gall
mite galls (off-topic), 179; C, non-target noctuid caterpillars (look-alikes), 31.
<!-- strawberry-vision/runs/production/ood_report.md -->

**JH photos.** JH shared a Dropbox folder on 2026-11-06 with product documents and 207 images. Judging from file names
and watermarks, 69 come from the UC IPM photo library (including all 48 insect-pest photos, which are reference
close-ups), 80 are other web images, 38 are product labels, and only about 20 phone photos (diseases and abiotic stress,
no pests) look like JH's own field photos. A clean held-out
subset (no near-duplicate in any of our splits) holds 40 pest-organism photos, too few for per-class recall. None of
these photos is in the training or test data reported here.
<!-- strawberry-rag/docs/JH_CATALOG.md line 3; strawberry-vision/docs/JH_PHOTOS.md ("What JH sent", "Where the photos come from", "The clean held-out field test set") -->
Its results are in §6.1.

**Licences.** 69% of the training images are CC BY-NC; BioCLIP 2's weights are MIT-licensed but were trained on images
with mixed licences (§8). <!-- strawberry-vision/README.md lines 206-208 -->

### 4.3 Weather data

The weather service stores Open-Meteo daily weather in SQLite: history from 2001 for 8 strawberry counties, and the last
92 days plus a 14-day forecast for all 58 California counties, refreshed by a daily job; 2001–2020 is the climate
normal. Data are CC BY 4.0. <!-- strawberry-weather/README.md (diagram, "County board", "Data and licences"); Project Documents/Summary/05_weather.md -->

---

## 5. Methods

### 5.1 Vision: BioCLIP 2 fine-tune, calibration, τ and the familiarity gate

**Model selection.** Thirteen recipes were compared on the same frozen data and seed, chosen on validation macro recall
only; test numbers were read after the choice. ConvNeXt-Small with ImageNet-1k weights reached 0.917 validation macro
recall, ImageNet-22k 0.936, and the BioCLIP 2 ViT-L/14 fine-tune 0.951–0.955. A validation difference below 0.003 is
treated as a tie won by the simpler model, so run **K2** (BioCLIP 2 fine-tuned on 1024-px source photos, 0.953) was
chosen over K3 (K2 + auxiliary heads, 0.955). Ensembles, test-time augmentation and padding were rejected on
validation. <!-- strawberry-vision/README.md lines 98-123 (table and bullets); Project Documents/Strawberry_Pest_Advisor_Progress_2026-10-30.pdf p.6 ("best of 13 recipes") -->

**Training.** Fine-tuning the whole backbone at 224 px with random crops (minimum scale 0.35) from the 1024-px photos,
10 epochs, learning rate 1e-5 (head 1e-3), weight decay 0.05, batch 32, seed 20261024; 20.4 minutes on one RTX 6000 Ada.
All 22 training runs together took 357.7 GPU-minutes. <!-- strawberry-vision/runs/production/config.json (settings, crop_scale_min, seed); docs/HARDWARE.md (training table, totals) -->

**Calibration and τ.** A temperature (0.7958) fitted on validation reduces validation ECE from 0.079 to 0.018. τ is the
lowest confidence at which at least 95% of accepted validation predictions are correct: **τ = 0.1981**. Because the
calibrated model already reaches 95% at almost full coverage, τ is low; the familiarity gate does most of the abstaining.
<!-- strawberry-vision/runs/production/report.md lines 3-6; strawberry-vision/README.md line 137 -->

**Familiarity gate.** The mean cosine similarity between the photo's features and its k = 10 nearest training photos
(a deep k-NN signal [10]); the threshold 0.700 keeps 95% of validation photos. Below it the service abstains with
`unfamiliar`. It was added after off-topic photos (reed-gall mites) received confident pest labels from the softmax
alone; its threshold comes from validation only. <!-- strawberry-vision/README.md lines 138-140; runs/production/model_card.json (knn: k 10, keep 0.95, threshold 0.6999) -->

**Photo gate.** Photos that are corrupt, truncated, smaller than 128 px or very blurry (Laplacian variance below a
calibrated threshold) get "retake the photo". It rejects 0% of valid held-out photos. <!-- runs/production/model_card.json (blur_threshold 54.61, blur_hard_threshold 9.99, min_side 128); runs/production/report.md last line -->

**What a label claims.** Training photos show the organism, not damage, so a label means "this invertebrate is probably
visible", with `target_type` and a plain-language `note`; damage classes are reserved for expert-annotated JH photos.
<!-- strawberry-vision/docs/TAXONOMY.md lines 5-21 -->

### 5.2 Retrieval

Typed questions use hybrid retrieval: the top 30 dense hits (bge-base-en-v1.5 in ChromaDB) and the top 30 BM25 hits
are fused by reciprocal rank fusion (1/(60 + rank)), and the top 20 fused hits are reordered by the cross-encoder
bge-reranker-base (≈ 1–3 s on CPU). If the question names a pest by its UC IPM page title, up to 4 of that pest's best
passages go first (named-pest routing). A question whose best dense score is below 0.45, or that names only an
off-list pest, is declined before any LLM call. Diagnosis advice does not search: it takes 2 passages from each of 7
categories of the predicted pest group (up to 14). <!-- strawberry-rag/docs/DESIGN.md §8 lines 112-132; strawberry-rag/config.yaml advisor.* (ask_k 6, min_score 0.45, max_sources 14, rerank_pool 20) -->

Each setting was chosen on dev questions and kept only if held-out questions did not get worse; a BM25 weight of 3.0
improved dev MRR but lowered held-out top-5 and was rejected. <!-- strawberry-rag/docs/DESIGN.md lines 123-130 -->

### 5.3 LLM advice with citation and claim checks

The LLM writes JSON: a short summary and steps, each with a category and the IDs of the retrieved sources it relies on.
Code then applies, in order (`strawberry-rag/docs/DESIGN.md` §9):

1. **Label gates** (unknown, out of scope, healthy, confidence below τ, unfamiliar) stop before any LLM call.
2. **Validation:** a step must cite a retrieved source, and every number in it, including spelled-out numbers, must
   appear in that source; otherwise the step is dropped.
3. **Claim check:** a second model (local `qwen2.5:14b`, a different family from the cloud writers) rates each step
   *supported*, *partial* or *unsupported* against its cited text; unsupported steps are dropped, partial steps are
   shown with a "partly in source" badge and the judge's reason. A 7B judge was rejected because it dropped correct
   steps. For dose answers a deterministic check runs first: every number must be in the entry of the product named
   just before it.
4. **Pass-through by code:** products come only from `jh_products.yaml`; the risk level and the expert referral never
   come from the LLM.
5. **Fallback:** if no provider answers, the grower gets `sources_only`, the cited UC IPM excerpts and an expert
   contact, never an error.

Writers are tried in order: OpenRouter free models, Groq `gpt-oss-120b`, Groq `gpt-oss-20b`, local `qwen2.5:7b`
(temperature 0.1, at most 1,200 output tokens). Advice for each of the 16 advised photo labels is generated once by the
local `qwen2.5:14b`, claim-checked and cached per knowledge-base fingerprint and prompt version, so photo answers need no
LLM call at request time. <!-- strawberry-rag/config.yaml llm.providers, temperature, max_tokens, advisor.judge_providers, cache_dir; strawberry-rag/README.md line 176 -->

### 5.4 Weather rules and degree-days

For each county, day and pest the service computes features (5-day heat, humidity, vapour-pressure deficit, cloud,
leaf wetness, rain, soil temperature, ET₀, lygus degree-days, winter against normal) and applies rules from a YAML file
to give *low / medium / high*, the reason with measured values, the UC IPM sentence it rests on and a trace of the rule.
Of the 21 pests, 12 have weather rules, 6 have only seasonal rules (never above medium) and 3 have none (`no_rule`, no
level invented). <!-- strawberry-weather/README.md (diagram; "The 21 pests") -->

Degree-days use the single-sine method with a lower threshold. **Lygus bugs** follow UC IPM's strawberry model (base
54°F; first spray 252 DD after the first adult; second period 799 DD; a third period 799 DD after the first spray).
**Spider mites** use UC IPM's two-spotted spider mite model (53.1°F, 216.9 DD egg to egg) to estimate the generation
time over the last 7 days: high at ≤ 7 days, medium at ≤ 14. Where UC IPM gives only words ("dusty", "hot", "humid"),
the team chose cut-offs, and every answer carries "team draft, pending JH agronomist review".
<!-- strawberry-weather/wx/features.py line 49 (dd_single_sine); strawberry-weather/docs/UC_IPM_NUMBERS.md lines 13-14, 30-47; strawberry-rag/reports/e2e_2026-11-10.md E1 (rules_review) -->

---

## 6. Evaluation and results

### 6.1 Vision

**Production model K2** <!-- strawberry-vision/runs/production/report.md -->

| Split | Images | Accuracy | Macro recall | Top-3 | ECE | Answered at τ | Accuracy when answered |
|---|---|---|---|---|---|---|---|
| Validation | 2,456 | 0.950 | 0.953 | 0.974 | 0.018 | 95.0% | 0.967 |
| Test (close-ups, unseen photographers) | 3,226 | 0.971 | 0.972 | 0.993 | 0.023 | 95.5% | 0.989 |
| test_context (pest on a real strawberry plant) | 206 | 0.874 | 0.895 | 0.942 | 0.054 | 93.2% | 0.901 |
| … pest clearly visible | 167 | 0.964 | 0.962 | 1.000 | 0.037 | 98.8% | 0.964 |

On 2026-11-10 the deployed model was re-evaluated through the live service's own code path: the fp16 familiarity
bank, the live photo gate, and the card's rounded temperature and τ. The results match the table:
- test: 0.971 accuracy and 0.972 macro recall on 3,225 photos (one published test photo is no longer in the data
  manifest), 95.4% answered, 0.989 accuracy when answered;
- test_context: 0.874;
- every predicted label is identical to the published predictions.

A later feature-space duplicate search found burst shots of the same leaf from the Kaggle disease set in both train
and test. Removing the suspect test photos (34, 85 or 147, depending on the similarity cut-off) changes test accuracy
from 0.9712 to 0.9709, 0.9704 or 0.9698.
<!-- strawberry-vision/runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/report.md and near_duplicates_20261110.md; /workspace/users/genai01/.overnight/reports/vision.md #13, #14 -->

Per-class test recall ranges from 0.91 (aphids) to 1.00; the JH priority pests reach 0.98 (spider mites) and 0.96
(lygus). On test_context the priority pests are weaker: spider mites 0.80 (n = 15), lygus 0.87 (n = 15), aphids 0.88
(n = 74). At the level of look-alike groups (caterpillars; small sap-feeders) test accuracy is 0.982.
<!-- strawberry-vision/runs/production/report.md (per-class tables; look-alike group accuracy test 0.9823) -->

These per-class numbers count the top-1 label only. Counting τ and the familiarity gate (what the grower sees), test_context
spider-mite recall is 0.73 (11/15). <!-- strawberry-vision/README.md line 216; strawberry-vision/reports/jh_field_eval_2026-11-10.md line 135 -->

**JH's photos (held out).** On the 40 clean pest-organism photos from JH's folder (UC IPM library close-ups, not
field photos):
- The live system labels 30, all but one correctly, and refers 10 to an expert. Recall is 0.72 (29/40), and 0.91
  (29/32) at the life stages the classes were trained on.
- Spider mites 4/5, lygus 3/3, aphids 7/7; one cutworm photo gets wrong advice.
- Of 90 disease photos, none gets pest advice (82% are rejected or referred, 16 are called healthy).
- Every class has fewer than 10 photos, so these are examples, not estimates. The live service gave the same answer
  for all 159 scored photos.
<!-- strawberry-vision/reports/jh_field_eval_2026-11-10.md (2026-11-10, sv jh-eval --check-live); /workspace/users/genai01/.overnight/reports/vision-jh-eval.md §1.1 -->

**Model comparison (selected).** <!-- strawberry-vision/README.md lines 100-114 -->

| Run | Val macro recall | Test macro recall | test_context | CPU ms/photo |
|---|---|---|---|---|
| C0 ConvNeXt-Small, ImageNet-1k | 0.917 | 0.939 | 0.796 | 131 |
| E5 ConvNeXt-Small, ImageNet-22k | 0.936 | 0.950 | 0.840 | 137 |
| E6b BioCLIP 2 fine-tuned | 0.951 | 0.972 | 0.840 | 492 |
| **K2 E6b + 1024-px photos (production)** | 0.953 | 0.972 | 0.874 | 499 |
| K3 K2 + auxiliary heads | 0.955 | 0.974 | 0.874 | 511 |

Pre-training mattered most: ImageNet-22k added ≈ 0.02 and BioCLIP 2 ≈ 0.03–0.04 validation macro recall over the
ImageNet-1k baseline. <!-- strawberry-vision/README.md line 116 -->

**Unsupported photos.** <!-- strawberry-vision/runs/production/ood_report.md; strawberry-vision/README.md lines 147-156 -->

| Set | Photos | Abstained (ConvNeXt → K2) | Still labelled confidently as |
|---|---|---|---|
| A. Broad/cyclamen mite (in scope, not a class) | 40 | 42% → 35% | spider mite 10, whiteflies 10, aphids 5 |
| B. Reed-gall mite galls (off-topic) | 179 | 65% → 95% | 9, spread over 3 classes |
| C. Look-alike non-target caterpillars | 31 | 26% → 42% | loopers 10, armyworms 8 |

Unsupported photos that would receive advice for a wrong pest fell from 39.6% (previous model, no familiarity gate) to
**16.8% (42 of 250)**. Raising τ would trade coverage for fewer confident labels (at τ = 0.9: validation coverage
0.946, set C still 58% confident); the right point depends on JH's cost of errors.
<!-- strawberry-vision/README.md line 155; strawberry-vision/runs/production/ood_report.md (trade-off table, τ 0.9 row) -->

**Speed.** 499 ms per photo on CPU (16 threads) and 24.5 ms on one GPU; 304 M parameters, 1.22 GB weights.
<!-- strawberry-vision/runs/benchmark.md; docs/HARDWARE.md -->

### 6.2 Retrieval

Right pest found among the retrieved passages (hybrid + rerank). <!-- strawberry-rag/README.md lines 130-139; strawberry-rag/reports/retrieval_eval_route1_*_hybrid.md -->

| Question set | Right pest at rank 1 | Right pest in top 5 | MRR |
|---|---|---|---|
| Dev (27 in scope) | 0.926 | 1.00 | 0.952 |
| Held-out #1 (22 in scope) | 0.727 | 0.955 | 0.807 |
| Held-out #2 (24, routing on) | 1.00 | 1.00 | 1.00 |

Ablations on dev → held-out #1: hybrid instead of dense raised top-5 from 0.90 to 0.97 (dev) and 0.75 to 0.96
(held-out); the reranker raised held-out rank-1 from 0.63 to 0.67 and MRR from 0.73 to 0.77. Held-out #2 was written
by the assistant who designed the routing, so its perfect score is likely optimistic.
<!-- strawberry-rag/docs/DESIGN.md lines 127-132 -->
<!-- note for the authors: strawberry-rag/README.md gives held-out #1 rank-1 as "0.636 → 0.727"; the route reports show 0.667 on all 24 queries and 0.727 on the 22-query in-scope view. The 0.636 "before" value was not found in a report file. -->

### 6.3 Answers

Judge: local `qwen2.5:14b`. <!-- strawberry-rag/config.yaml advisor.judge_providers -->

| Writer | Set | In scope answered | Out of scope declined | Steps fully supported, mean (range) | Median latency |
|---|---|---|---|---|---|
| `qwen2.5:7b` (live fallback), 3 runs | dev, 28 + 10 | 24/28 | — | 76.2% (75.0–77.3) | 2.1 s |
| `qwen2.5:7b`, 3 runs | held-out, 15 + 8 | 14/15 | 8/8 | 76.5% (71.4–81.6) | 2.7 s |
| `qwen2.5:14b`, 3 runs | dev, 28 | 28/28 | — | 71.6% (70.1–72.5) | 3.7 s |
| Groq `gpt-oss-120b`, 3 runs | dev, 28 + 10 | 27/28 | 10/10 | 66.4%, 70.8%, 67.8% | 1.3–1.4 s |
<!-- 7b dev: strawberry-rag/reports/answer_eval_variance_llm_q7_dev.md and README line 160; 7b held-out: answer_eval_variance_t2_heldout.md (latency mean of 3.6/2.8/1.8); 14b: answer_eval_variance_llm_q14_dev.md and README line 161; Groq: answer_eval_llm_groq_r1_dev.md (0.664), answer_eval_p5groq_r1_dev_1025.md (0.708), answer_eval_p5groq_r2_dev_1025.md (0.678), README lines 162, 166 -->
<!-- note: the held-out "15th" in-scope question is the whitefly question, now off-list and declined by a code gate (strawberry-rag/README.md lines 150, 164) -->

**Rerun on 2026-11-10** (same 7B writer, 14B judge and dev set):
- The live prompt `.5` scored 79.3%, 73.9% and 77.3% (mean 76.8%), answered 24, 23 and 24 of 28 in scope, and
  declined all 10 out of scope. This is within the earlier range.
- A new prompt rule (`.7`: no rankings, sizes, colours or other details the text does not give) was tested under a
  rule fixed before the runs. It was rejected: 74.2% and 75.2% in the two judged runs, and it wrongly declined one
  more pest (strawberry crown moth) in every run.

Since that night, an answer whose steps are all rejected is shown as "sources only" with an expert referral, not as
"answered".
<!-- strawberry-rag/reports/faithfulness_experiment_2026-11-10.md; answer_eval_p5q7_r{1,2,3}_dev*, answer_eval_p7q7_r{1,2}_dev*; /workspace/users/genai01/.overnight/reports/rag.md §1 (#1) and §6 -->

Most unsupported content is "partial": the cited passage supports the main point but not every detail (for example a
frequency the writer added). The 7B writer wrongly declined three garden-page pests; the 14B writer answered everything
but was less faithful and once answered a whitefly question from thrips pages, which led to a code gate for off-list
pests. A prompt change (".6") was rejected twice under a rule fixed before the runs (only adopt it if its 3-run range
lies above the current one). <!-- strawberry-rag/README.md lines 160-166; docs/PLAN.md #9 -->

**Cached photo advice** (16 labels, written by `qwen2.5:14b`): 100 claims supported, 41 partial, 3 unsupported
(dropped); 14 of 16 labels include a chemical-control step. <!-- strawberry-rag/README.md line 176 -->

### 6.4 End to end

**Acceptance scenarios.** 14 of 14 pass (E1–E13 plus E12b): on 2026-10-25 with the production vision model, again
on 2026-11-10 with the real weather service connected, and twice more on 2026-11-10 after that night's fixes. The 13
booth-demo scenarios also pass 13/13. The 11 demo photos sent through the app's endpoint all return responses that
follow the contract, and their risk part equals a direct weather call.
<!-- strawberry-rag/reports/e2e_2026-10-25_115118.md; e2e_2026-11-10.md, e2e_2026-11-10_014849.md, e2e_2026-11-10_032928.md; demo_2026-11-10_032742.md; integration/reports/contracts_2026-11-10_0325_final.md -->

**Photo → advice, through the whole system** (production model K2; previous ConvNeXt system in brackets):
<!-- strawberry-rag/reports/photo_eval_final_k2_2026-10-25.md; strawberry-rag/reports/photo_eval_old_convnext_2026-10-25.md -->

| Photo set | Photos | Correct advice | Referred to expert | "No pest seen" | Wrong advice |
|---|---|---|---|---|---|
| Real strawberry plants (test_context) | 206 | 175, 85% (143, 69%) | 20, 10% (53, 26%) | 7, 3% (6, 3%) | 4, 2% (4, 2%) |
| Test sample, ≈ 10 per class | 193 | 182, 94% (175, 91%) | 9, 5% (15, 8%) | 0 (0) | 2, 1% (3, 2%) |
| Unsupported pests | 250 | 10, 4% (8, 3%) | 197, 79% (175, 70%) | 1 (2) | 42, 17% (65, 26%) |
<!-- Rerun on 2026-11-10 after the overnight fixes, through a temporary API instance on :8015 with the live vision service: identical counts on all three sets (strawberry-rag/reports/photo_eval_overnight_2026-11-10_2026-11-10.md). -->

On a separate hand-picked set of 93 test photos, 76 (82%) got correct advice, 11 (12%) were referred, 1 was missed and
5 (5%) got wrong advice. <!-- strawberry-rag/reports/photo_eval_hand_test_set_2026-10-25.md -->

**Latency.** A photo answer with cached advice takes 0.5–0.7 s on our server; a typed question answered by a free
cloud model takes 16–18 s end to end. <!-- strawberry-rag/reports/e2e_2026-11-10.md (E1 0.6 s, E3-E6 0.5-0.7 s, E7 18.0 s, E8 16.2 s) -->

### 6.5 Weather risk

There are no outbreak records to validate against, so we back-checked direction only: for 2023–2025 in 8 strawberry
counties, each rule should give medium/high more often in the months UC IPM names as worse than in comparison months.
**8 of 8 checks pass** (for example spider mites 38% of days in June–September against 0% in December–February).
Two checks (spotted-wing drosophila, earwigs) are scored on Fresno only, because UC IPM describes them for inland
regions; on the mild coast both stay active in summer. <!-- strawberry-weather/reports/backcheck_2026-11-01.md lines 9-20; strawberry-weather/README.md "Back-check" -->

### 6.6 Experiments that failed

| Experiment | Result | Decision |
|---|---|---|
| Multi-crop fallback for small pests (1,620 rules searched on validation) | best-precision rule rescued val photos at 84% (< 95% target); looser rule raised test macro recall 0.946 → 0.965 but confident labels on unsupported photos 42 → 76 | not deployed |
| Crop-level rejector (logistic regression on crop features, out-of-fold AUC 0.953) | met the validation target, but test precision 85% vs 96% on validation; unsupported photos 42 → 60 | not deployed |
| Whitefly challenger | whitefly recall 0.881 → 0.947, unsupported photos labelled confidently 43.2% → 56.0% | not promoted |
| `qwen2.5:14b` as writer | 71.6% vs 76.2% fully supported (dev) | not adopted |
| Prompt ".6" | 72.3% vs 76.2% with the 7B writer; 67.0% vs 70.8/67.8% with Groq | rejected |
| Prompt ".7" (2026-11-10) | 74.2% / 75.2% vs control 76.8% (7B, dev); one new wrong decline | rejected |
| Retrain on the grown iNaturalist data (12,624 training photos, 2026-11-10) | validation macro recall 0.951 vs 0.952 (tie); unsupported photos labelled confidently 25.2% vs 21.2%; test_context gated macro recall 0.796 vs 0.845 (reported only); JH set identical | not promoted (unsupported-photo veto) |
| K2 + K1 ensemble; multi-view TTA | 0.952 < 0.953; +0.003 at 2× CPU | not worth it |
<!-- strawberry-vision/README.md lines 158-199, 117-123; Project Documents/Strawberry_Pest_Advisor_Progress_2026-10-30.pdf p.15; strawberry-rag/README.md lines 165-166; ".7": strawberry-rag/reports/faithfulness_experiment_2026-11-10.md; retrain: strawberry-vision/reports/retrain_exp_2026-11-10.md -->

All gates were fixed before the runs and never relaxed after seeing results.

---

## 7. Limitations

- **No grower field photos yet.** Accuracy drops from 0.971 on close-ups to 0.874 on photos of pests on strawberry
  plants. Spider mites, a JH priority, reach only 0.80 (n = 15) there, and 0.73 counting the abstention gates. Small
  pests in wide field shots are sent to an expert. The test_context labels were checked by the project's assistant,
  and 161 of 206 are `needs_id` (those score 0.857, research-grade 0.933). JH's folder held no field pest photos of
  its own.
  <!-- strawberry-vision/runs/production/report.md; reeval_as_deployed_20261110/report.md; strawberry-vision/docs/JH_PHOTOS.md; docs/PLAN.md #13 -->
- **Residual leakage in the Kaggle disease set.** Splits are group-wise with a 4-bit dHash check, but the Kaggle set
  has no group information. A feature-space duplicate search with the production model (2026-11-10) found burst shots
  of the same leaf in train and in validation/test (8 of the 8 top pairs, checked by eye). Removing the suspect test
  photos changes test accuracy by at most 0.0014. The iNaturalist splits showed no such pairs. Grouping the bursts is
  left for the next retrain.
  <!-- strawberry-vision/runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/near_duplicates_20261110.md; /workspace/users/genai01/.overnight/reports/vision.md #13 -->
- **Unsupported look-alikes.** 17% of photos of pests we do not cover still get advice for the wrong pest, mostly
  look-alike caterpillars and cyclamen mites; the look-alike group is right but the species is not.
  <!-- strawberry-rag/reports/photo_eval_final_k2_2026-10-25.md; strawberry-vision/README.md line 156 -->
- **Five pests have no photo class** (cyclamen/broad mites, garden symphylans, nematodes, crown moth, wireworms); the
  photo-only app cannot reach them. <!-- docs/GOALS.md scope table; Project Documents/Summary/01_proyek_jadwal_tim.md -->
- **Damage is not diagnosed.** A label says an organism is probably visible, not what caused visible damage.
- **The judge is an LLM.** About one step in four is only partly supported; agronomist review of the advice sheet is
  the real reference and has not happened yet. <!-- strawberry-rag/reports/advice_review.csv (reviewer columns empty, 2026-11-10) -->
- **Weather cut-offs are a team draft** and were back-checked for direction only.
- **One source.** UC IPM is written for California; pesticide tables are dated (PMG 07/2018) and every chemical step
  carries "check the current label". <!-- strawberry-rag/README.md lines 186-188 -->
- **Operations.** Temporary public URLs and shared GPUs. Services now recover through a script on the next login,
  but nothing starts after a reboot without one. Test traffic is kept out of usage logs only from 2026-11-10.
  <!-- docs/PLAN.md #6, #22 status; docs/release/OPERATIONS.md -->
- **Single-server measurements.** Speeds were measured on one shared server (AMD EPYC 8124P, RTX 6000 Ada).
  <!-- docs/HARDWARE.md -->

---

## 8. Ethics and licensing

**Framing and referral.** Every photo answer says "an AI photo prediction, not a confirmed diagnosis", asks the grower
to confirm in the field and to talk to a licensed Pest Control Adviser, a JH agronomist or UC Cooperative Extension
before spraying. Out-of-scope, unfamiliar and low-confidence photos get no advice. Beneficial insects have their own
rejection class so that a predatory mite is not called a spider mite. <!-- strawberry-rag/config.yaml advisor.expert_contact; strawberry-vision/docs/TAXONOMY.md line 55; strawberry-vision/DEPENDENCIES.md D5 -->

**Commercial neutrality.** The client sells crop-protection products. Products are never written by the LLM; a JH
product is shown only if its label lists strawberry and the pest and a named JH agronomist has reviewed the entry. Today
the table is empty: of the four in-scope JH products, only NemaOut (nematodes) and Biorepel (aphids, thrips, as a
repellent) pass both label checks, and none has been reviewed yet. <!-- strawberry-rag/docs/JH_CATALOG.md lines 7-9, 65-68 -->

**Licences.**

| Asset | Licence | Consequence |
|---|---|---|
| UC IPM text | Reproduction for educational purposes; otherwise no storage "in a retrieval system" without written agreement; "Distribution for commercial purposes is prohibited" | Educational use only until UC IPM grants permission |
| Training photos | 69% CC BY-NC; Kaggle disease photos marked not commercially usable | Retrain on CC0/CC BY and JH photos (`--commercial-only`) before commercial use |
| BioCLIP 2 weights | MIT, pretrained on TreeOfLife-200M with mixed image licences | Legal review before commercial use |
| Weather data | Open-Meteo free API for non-commercial use; data CC BY 4.0 | Paid plan and attribution for a commercial service |
| JH folder photos | Mostly third-party (UC IPM library, web); UC IPM photos may not be used in software without written consent; JH's own phone photos: permission not yet given | Evaluation only; ask JH (`docs/JH_REQUESTS.md`, message d) |
<!-- https://ipm.ucanr.edu/GENERAL/copyright.html (checked 2026-11-10); strawberry-vision/README.md lines 72, 206-209; https://open-meteo.com/en/terms (checked 2026-11-10); docs/PRODUCTION_PROPOSAL.md §7 -->

**Privacy.** The app has no login; history stays on the phone. The server keeps two logs for usage counts: a request
log (question text or predicted label, LLM provider, cited sources) and a diagnosis log (label, confidence, county,
risk level, whether an expert was recommended); photos are not part of either log's fields.
<!-- Project Documents/Strawberry_Pest_Advisor_Progress_2026-10-30.pdf p.13; field names of strawberry-rag/data/logs/requests.jsonl and diagnoses.jsonl, read 2026-11-10 -->
<!-- TODO for the authors: confirm whether uploaded photos are stored anywhere on the server before stating this in the final paper -->

**Compute.** All 22 training runs used ≈ 6 GPU-hours on a shared university server; API fees were $0.
<!-- docs/HARDWARE.md -->

---

## 9. Future work

1. **JH field photos** grouped by field, plot and date, for a real test set first and then retraining; cyclamen mite as
   a class; damage classes if JH wants them (`docs/JH_REQUESTS.md`). Rerun the multi-crop experiment on a model that has
   seen field photos (PLAN #18).
2. **Set τ from JH's cost of errors** instead of a fixed 95% accepted-accuracy target.
3. **Agronomist review** of the 16 cached advice entries and the weather cut-offs; run UC IPM degree-day models from
   real trap and field dates.
4. **A held-out test of 30–50 real grower questions** from JH, never used for tuning.
5. **Faithfulness** experiments under a pre-registered rule (stricter handling of partial steps, one self-correction
   round, other free writers) (PLAN #9).
6. **Commercial path:** licences, a commercially licensed retrain, and the deployment in `docs/PRODUCTION_PROPOSAL.md`.

---

## References

All entries opened and checked on 2026-11-10.

[1] S. Stevens, J. Wu, M. J. Thompson, E. G. Campolongo, C. H. Song, D. E. Carlyn, L. Dong, W. M. Dahdul, C. Stewart,
T. Berger-Wolf, W.-L. Chao, Y. Su. "BioCLIP: A Vision Foundation Model for the Tree of Life." CVPR 2024, pp. 19412–19424.
https://openaccess.thecvf.com/content/CVPR2024/html/Stevens_BioCLIP_A_Vision_Foundation_Model_for_the_Tree_of_Life_CVPR_2024_paper.html

[2] J. Gu, S. Stevens, E. G. Campolongo, M. J. Thompson, N. Zhang, J. Wu, A. Kopanev, Z. Mai, A. E. White, J. Balhoff,
W. Dahdul, D. Rubenstein, H. Lapp, T. Berger-Wolf, W.-L. Chao, Y. Su. "BioCLIP 2: Emergent Properties from Scaling
Hierarchical Contrastive Learning." arXiv:2505.23883, 2025 (arXiv comment: NeurIPS 2025 Spotlight).
https://arxiv.org/abs/2505.23883

[3] A. Radford, J. W. Kim, C. Hallacy, A. Ramesh, G. Goh, S. Agarwal, G. Sastry, A. Askell, P. Mishkin, J. Clark,
G. Krueger, I. Sutskever. "Learning Transferable Visual Models From Natural Language Supervision." ICML 2021, PMLR 139,
pp. 8748–8763. https://proceedings.mlr.press/v139/radford21a.html

[4] X. Wu, C. Zhan, Y.-K. Lai, M.-M. Cheng, J. Yang. "IP102: A Large-Scale Benchmark Dataset for Insect Pest
Recognition." CVPR 2019, pp. 8787–8796.
https://openaccess.thecvf.com/content_CVPR_2019/html/Wu_IP102_A_Large-Scale_Benchmark_Dataset_for_Insect_Pest_Recognition_CVPR_2019_paper.html

[5] S. P. Mohanty, D. P. Hughes, M. Salathé. "Using Deep Learning for Image-Based Plant Disease Detection." Frontiers
in Plant Science 7, 2016. DOI 10.3389/fpls.2016.01419. https://doi.org/10.3389/fpls.2016.01419

[6] G. Van Horn, O. Mac Aodha, Y. Song, Y. Cui, C. Sun, A. Shepard, H. Adam, P. Perona, S. Belongie. "The iNaturalist
Species Classification and Detection Dataset." CVPR 2018, pp. 8769–8778.
https://openaccess.thecvf.com/content_cvpr_2018/html/Van_Horn_The_INaturalist_Species_CVPR_2018_paper.html

[7] U. Afzaal, B. Bhattarai, Y. R. Pandeya, J. Lee. "An Instance Segmentation Model for Strawberry Diseases Based on
Mask R-CNN." Sensors 21(19):6565, 2021. DOI 10.3390/s21196565. https://pubmed.ncbi.nlm.nih.gov/34640893/

[8] Y. Geifman, R. El-Yaniv. "Selective Classification for Deep Neural Networks." NeurIPS 2017 (venue from OpenAlex).
https://arxiv.org/abs/1705.08500

[9] C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger. "On Calibration of Modern Neural Networks." ICML 2017, PMLR 70,
pp. 1321–1330. https://proceedings.mlr.press/v70/guo17a.html

[10] Y. Sun, Y. Ming, X. Zhu, Y. Li. "Out-of-Distribution Detection with Deep Nearest Neighbors." ICML 2022, PMLR 162,
pp. 20827–20840. https://proceedings.mlr.press/v162/sun22d.html

[11] P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal, H. Küttler, M. Lewis, W. Yih, T. Rocktäschel,
S. Riedel, D. Kiela. "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." NeurIPS 2020 (arXiv comment).
https://arxiv.org/abs/2005.11401

[12] S. Robertson, H. Zaragoza. "The Probabilistic Relevance Framework: BM25 and Beyond." Foundations and Trends in
Information Retrieval 3(4):333–389, 2009. DOI 10.1561/1500000019.
https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf

[13] S. Xiao, Z. Liu, P. Zhang, N. Muennighoff, D. Lian, J.-Y. Nie. "C-Pack: Packed Resources For General Chinese
Embeddings." SIGIR 2024, pp. 641–649. DOI 10.1145/3626772.3657878. https://arxiv.org/abs/2309.07597

[14] V. Karpukhin, B. Oğuz, S. Min, P. Lewis, L. Wu, S. Edunov, D. Chen, W. Yih. "Dense Passage Retrieval for
Open-Domain Question Answering." EMNLP 2020, pp. 6769–6781. https://aclanthology.org/2020.emnlp-main.550/

[15] G. V. Cormack, C. L. A. Clarke, S. Büttcher. "Reciprocal Rank Fusion outperforms Condorcet and individual Rank
Learning Methods." SIGIR 2009, pp. 758–759. DOI 10.1145/1571941.1572114. https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf

[16] R. Nogueira, K. Cho. "Passage Re-ranking with BERT." arXiv:1901.04085, 2019. https://arxiv.org/abs/1901.04085

[17] A. Balaguer, V. Benara, R. L. de Freitas Cunha, et al. "RAG vs Fine-tuning: Pipelines, Tradeoffs, and a Case
Study on Agriculture." arXiv:2401.08406, 2024. https://arxiv.org/abs/2401.08406

[18] Z. Ji, N. Lee, R. Frieske, T. Yu, D. Su, Y. Xu, E. Ishii, Y. Bang, D. Chen, W. Dai, H. S. Chan, A. Madotto,
P. Fung. "Survey of Hallucination in Natural Language Generation." ACM Computing Surveys 55(12), 2023.
DOI 10.1145/3571730. https://arxiv.org/abs/2202.03629

[19] S. Min, K. Krishna, X. Lyu, M. Lewis, W. Yih, P. W. Koh, M. Iyyer, L. Zettlemoyer, H. Hajishirzi. "FActScore:
Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation." EMNLP 2023, pp. 12076–12100.
https://aclanthology.org/2023.emnlp-main.741/

[20] S. Es, J. James, L. Espinosa Anke, S. Schockaert. "RAGAs: Automated Evaluation of Retrieval Augmented
Generation." EACL 2024 System Demonstrations, pp. 150–158. https://aclanthology.org/2024.eacl-demo.16/

[21] L. Zheng, W.-L. Chiang, Y. Sheng, S. Zhuang, Z. Wu, Y. Zhuang, Z. Lin, Z. Li, D. Li, E. P. Xing, H. Zhang,
J. E. Gonzalez, I. Stoica. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." NeurIPS 2023 Datasets and
Benchmarks Track (arXiv comment). https://arxiv.org/abs/2306.05685

[22] V. Rossi, T. Caffi, F. Salinari. "Helping farmers face the increasing complexity of decision-making for crop
protection." Phytopathologia Mediterranea 51(3):457–479, 2012. DOI 10.14601/Phytopathol_Mediterr-11038.
https://oajournals.fupress.net/index.php/pm/article/view/5500

[23] F. G. Zalom, P. B. Goodell, L. T. Wilson, W. W. Barnett, W. J. Bentley. "Degree-Days: The Calculation and Use of
Heat Units in Pest Management." University of California DANR Leaflet 21373, 1983. Reference as listed by UC IPM:
https://ipm.ucanr.edu/WEATHER/ddmoreinfo.html

[24] Qwen Team (A. Yang et al.). "Qwen2.5 Technical Report." arXiv:2412.15115, 2024. https://arxiv.org/abs/2412.15115

[25] OpenAI (S. Agarwal et al.). "gpt-oss-120b & gpt-oss-20b Model Card." arXiv:2508.10925, 2025.
https://arxiv.org/abs/2508.10925

**Data and content sources (not papers):** UC IPM Strawberry Pest Notes and Pest Management Guidelines
(https://ipm.ucanr.edu/home-and-landscape/strawberry/, https://ipm.ucanr.edu/agriculture/strawberry/); iNaturalist
(https://www.inaturalist.org); Open-Meteo (https://open-meteo.com).

---

## Open items for the authors

| Item | Where |
|---|---|
| Author names, order, affiliation line, corresponding author | title block |
| Course name and number, lecturer, submission deadline, page limit, required template | not in the repository (TODO E9 "paper deadline"; Summary/07 A13) |
| Whether the weather block is presented as the team's (Farhan's) or the owner's | Summary/07 A3 |
| JH's answers (cost of errors, permissions, agronomist review) | `docs/JH_REQUESTS.md` |
| Numbers that the overnight run could change | Updated 2026-11-10 (§Abstract, 4.2, 6.1, 6.3, 6.4, 7); the 649-photo end-to-end run was repeated and gave identical counts |
| Figures: pipeline diagram (mermaid in §3), confusion matrix (`strawberry-vision/runs/production/confusion_test.csv`), screenshot of the app (`strawberry-rag/reports/demo_screens_2026-10-25/`) | to be exported for the final format |
