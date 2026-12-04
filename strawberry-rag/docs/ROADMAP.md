# Roadmap: column 2 "Recommend a solution" (JH Biotech capstone, Fall 2026)

Last updated 2026-10-25. Remaining time: November–December 2026.

## Status by workflow box

| Workflow box | What exists | Evidence |
|---|---|---|
| 2.1 Collect documents | UC IPM pages for the 21 strawberry invertebrate pests (21 Pest Notes + 18 PMG), plus the "Cultural Tips for Growing Strawberry" page; 3 off-list PMG pages kept in raw/clean but not indexed | `data/raw/`, `reports/validation.json` |
| 2.2 Convert to text | Template-aware HTML parser; PMG treatment tables kept as structured rows | `data/clean/docs/` |
| 2.3 Chunk + tags | 481 section-bounded chunks tagged with pest group, category, source and date; one chunk per pesticide entry; scope filter (`config.yaml → scope`) | `data/chunks/chunks.jsonl` |
| 2.4 Embed + store | bge-base-en-v1.5 + ChromaDB, incremental sync; questions use BM25 + dense + cross-encoder rerank | `vectordb/`, `kb/hybrid.py` |
| 2.5 Test | Retrieval and answer evals on dev and held-out sets; claim check; review sheets for JH | `reports/`, results below |
| Retrieve → "JH guidance found?" → LLM writes advice | Gates, per-category retrieval, citation + number validation, claim check (14B), cache, human fallback | `kb/advisor.py`, `docs/DESIGN.md` §9 |
| Free LLM with fallback | OpenRouter free → Groq gpt-oss-120b → Groq gpt-oss-20b → own Ollama → sources only; limits taken from the providers' docs | `config.yaml`, `kb/llm.py`, `docs/DEPLOY.md` |
| Integration | `/analyze`, `/advise`, `/diagnoses`, MCP (5 tools), JSON contracts (incl. the JH product table), mock partners, merge guide; e2e acceptance run 14/14 | `docs/INTEGRATION.md`, `contracts/`, `docs/TEAM_MERGE.md`, `reports/e2e_2026-10-24_211044.md` |
| Online | API + test page behind a Cloudflare quick tunnel (API key, rate limit), watchdog | `scripts/`, `docs/DEPLOY.md` |

## Current results (2026-10-24, after aligning to the 21 pests)

| What | Dev | Held-out #1 | Held-out #2 (new) |
|---|---|---|---|
| Retrieval, 21-pest view: right pest at rank 1 / in top 5 / MRR | 0.93 / 1.00 / 0.95 | 0.73 / 0.96 / 0.81 | 1.00 / 1.00 / 1.00 |
| Answers (3 runs): in scope answered with right pest | 19/19 | 14/14 | — |
| Answers: expected category present | 10/10 | 10/11 (slug "organic" question, see README) | — |
| Answers: out of scope declined (whitefly questions too) | 10/10 (+1) | 8/8 (+1) | — |
| Answers: steps fully supported, mean (range) | 77.1% (75.0–79.7) | 76.5% (71.4–81.6) | — |
| End-to-end acceptance (E1–E13) | 14/14 pass | | |

Cached advice for 16 labels: 100 claims supported, 41 partial, 3 unsupported (dropped). 14/16 labels have a chemical-control step; spittlebugs and pillbugs/sowbugs have no pesticide table in UC IPM.

## Iteration log

### 2026-10-25 (evening: demo kit and experiments)

| Item | Outcome |
|---|---|
| Demo | ✅ Test page redesigned (sample tray, checks strip, specimen label, four parts); `scripts/demo_check.sh` READY with demo scenarios 13/13; screenshot backup; English deck (9 slides) |
| Hand-test photos | ✅ 93 real test-split photos in `../test_photos/` with an answer key; live system: on-strawberry 36/43 right, close-ups 38/38, unsupported 4/12 wrong advice (`reports/photo_eval_hand_test_set_2026-10-25.md`) |
| Prompt ".6" with Groq | ❌ Rejected again: ".5" 70.8% / 67.8%, ".6" 67.0% supported; Groq's 200k tokens/day ended the series |
| Multi-crop fallback + crop rejectors (vision block) | ❌ Not deployed: recall up (test 0.946 → 0.963 with the best rule) but more confident pest labels on unsupported photos (gate tolerance 0) |
| Grower app | ✅ `../app/` (Flutter mobile web) on `POST /app-api/analyze` (keyless, photo only) |

### 2026-10-25 (experiment round: vision model, answer writers)

| Item | Outcome |
|---|---|
| Vision model | ✅ BioCLIP 2 fine-tuned, promoted by the vision gate: run K3, then run K2 by the plan's tie rule. Test macro recall 0.928 → 0.972; strawberry context photos 0.791 → 0.874. `diagnosis_min_confidence` = 0.1981. End to end on real strawberry photos: correct 69% → 85%, wrong advice 1.9% (unchanged) |
| Familiarity gate | ✅ The vision response carries `unfamiliar` (photo unlike every training photo). `/analyze` answers `low_confidence` → expert, with no advice and no risk call. Unsupported photos that would get advice for a wrong pest: 39.6% → 18.4% |
| Off-list pest questions | ✅ Declined in code before the LLM (`scope.exclude_names`); a 14B writer had answered "control whiteflies" from thrips pages |
| Answer writer | ⚠️ No change. 7B is the most faithful (76%) but declines 4 valid questions; 14B answers all but at 72%; Groq 66% (1 run). Prompt ".6" rejected on dev (7B 76% → 72%) |
| Eval | ✅ Dev answer set covers all 21 pests (28 questions); judge reasons stored per step |
| End-to-end | ✅ 14/14 with the new vision model (`reports/e2e_2026-10-25.md`) |
| Scope gap | ✅ The cultural-tips page alone made Groq and 14B answer irrigation and runner questions; it is now `supporting_only` (never the only cited source) |
| 14B writer on held-out | ❌ Not adopted: out-of-scope declined 6/8 vs 8/8 for 7B |
| Partial steps (slug, thrips) | ⚠️ Analysed: widened claims and unnamed products (slug); thresholds without their sampling method (thrips). A prompt change is suggested, not applied |


### 2026-10-24 (E2E brief: 21-pest scope, products format, acceptance run)

| Item | Outcome |
|---|---|
| Scope = the 21 UC IPM pests (D2) | ✅ Whiteflies, saltmarsh caterpillar and vinegar fly PMG pages are no longer indexed (514 → 481 chunks). Retrieval, 21-pest view, before → after: dev rank 1 0.889 → 0.926 (MRR 0.924 → 0.952); held-out rank 1 0.636 → 0.727 (MRR 0.752 → 0.807); top 5 unchanged. Answer evals (3 runs): in-scope answered and declined counts unchanged; the 2 whitefly questions are now declined; supported-rate ranges overlap (noise) |
| Cultural tips page (D3) | ✅ Added through `crawl.extra_urls` (`pest_group: general`); weed, fertilizing, planting-date and harvest sections excluded. Prompt `.5`: off-list pests, diseases and weeds stay out of answers |
| Whiteflies from a photo (D1) | ✅ `labels.yaml`: `out_of_scope` with its own message → expert. The vision block trained a whitefly challenger (whitefly recall 0.88 → 0.95), but its gate rejected it on unsupported photos (43% → 56% labelled confidently); production unchanged |
| JH product table format (D4, format only) | ✅ `contracts/jh_products.schema.json`, `kb/products.py` validation (unknown pest group, missing source/review, label not listing strawberry/pest → rejected with a message), `kb check-products`, `docs/JH_PRODUCTS.md`; `products: {}` stays empty |
| E2E acceptance run | ✅ `python -m kb e2e`: first run 10/14 (E7 wireworm question got no wireworm text; 3 runner issues: stale process on :8011, API rate limit). Second run **14/14** |
| Named-pest routing | ✅ Questions naming a pest's UC IPM page title get its passages first. Dev and held-out #1 unchanged; fresh held-out #2 rank 1 0.79 → 1.00 (written by the assistant, likely optimistic) |
| Reports | ⚠️ `review-advice` overwrote `reports/advice_review.csv` once; the earlier sheet was rebuilt from the cache as `advice_review_2026-10-24_before_t2.csv`. It now always writes a dated copy too |


### 2026-10-24 (vision model v2)

| Item | Outcome |
|---|---|
| New vision model | ✅ ConvNeXt-Small 288 px with a new `strawberry_other_invertebrate` rejection class (beneficials, pollinators). Promoted by the vision gate: on shared classes, test macro recall 0.939 vs 0.936; unsupported photos labelled confidently 43% vs 52% |
| Labels | ✅ `strawberry_other_invertebrate` (`out_of_scope: true`, own `message:` read by the advisor; status stays `unknown_label`) |
| Threshold | ✅ `diagnosis_min_confidence` = 0.7692 (the new model's τ) |
| Advice cache | ✅ Whitefly advice regenerated and has a supported chemical step again; pillbugs/sowbugs have no chemical source in UC IPM (correct) |

### 2026-10-24 (prediction framing)

| Item | Outcome |
|---|---|
| Diagnosis framing | ✅ The answer starts with "Possible X: an AI photo prediction, not a confirmed diagnosis" (set by code). The prompt forbids "identified/confirmed". `PROMPT_VERSION` `.4`; advice cache regenerated: 103 supported / 48 partial / 4 unsupported (dropped); whiteflies and pillbugs have no chemical step in this generation |
| Organism display names | ✅ "Lygus bugs", "Slugs or snails", "Earwigs" (keys unchanged). The healthy message no longer claims the plant is healthy |
| Threshold | ✅ `diagnosis_min_confidence` = 0.7251, after the vision model's fp32 re-evaluation from original files |

### 2026-10-24 (vision block connected)

| Item | Outcome |
|---|---|
| Repository layout | ✅ This block moved to `strawberry-project/strawberry-rag/`, next to `strawberry-vision/` (block 1, same owner). Services restarted; the public URL did not change |
| Vision connected | ✅ `integration.vision_url` → `http://127.0.0.1:8030/vision`. `diagnosis_min_confidence` 0.6 → 0.7251, the vision model's validation threshold (updated with each vision re-evaluation). End-to-end through the public API: pest photo → `answered`; disease photo → `unknown_label` with the new "not an invertebrate" message; healthy → `healthy`; low confidence → `low_confidence`; blurry → `retake_photo` |
| Labels | ✅ `strawberry_spittlebugs`, `strawberry_pillbugs_sowbugs`, `strawberry_not_invertebrate` (`out_of_scope: true`, status stays `unknown_label`, so the contract is unchanged). A test checks that every label resolves |
| Contracts | ✅ A recorded real vision response is validated against `vision_response.schema.json` |

### 2026-10-24 (second pass)

| Item | Outcome |
|---|---|
| Rank-1 retrieval on new wording | ✅ **Cross-encoder rerank** (`bge-reranker-base`). Chosen on dev (rank 1 0.86 → 0.90), confirmed once on held-out (0.63 → 0.67, MRR 0.73 → 0.77, top-5 unchanged). Costs 1–3 s per question on CPU. A synonym list was rejected because its examples came from held-out misses |
| "Partial" claims | ✅ Each partial step now carries the judge's reason (`support_note`), shown on the test page under "partly in source". The number of partial claims is not reduced, but the reader sees what to check |
| Answer variance | ✅ 3 runs each on dev and held-out, reported as mean and range (`reports/answer_eval_variance_*.md`). Answered/declined counts were identical across runs; supported rate varied by up to 9 points (held-out 76.8–85.5%) |
| Reranker side effect | ⚠️ Held-out "expected category" is 11/12 in all 3 runs (was 12/12). "Organic growers vs slugs" now gets iron-phosphate bait filed as chemical control, because the organic passage drops out of the top 6. Kept the reranker (rank-1 retrieval is the bigger problem); not tuned away, because that would be tuning on held-out. `KB_RERANKER=none` reverts it |
| Cached advice regenerated | ✅ 104 supported / 33 partial / 2 unsupported claims. Thrips lost its chemical step: the model cited the wrong source for "10 thrips per blossom", and the validator dropped it. Aphids had the same issue in the previous generation; it is generation variance |
| Ready to merge with the team | ✅ `contracts/` (JSON Schemas for vision, risk and `/analyze`; `openapi.json`; recorded real responses) with tests that fail on drift. `docs/TEAM_MERGE.md` covers repo layout, `git subtree`, what not to commit and runtime wiring. Checked that the folder works unchanged as `team/knowledge/`. On 2026-10-24 the folder moved into `strawberry-project/strawberry-rag/`, next to `strawberry-vision/`. `.env.example` added |
| Bugs found | ✅ The service scripts treated a zombie process as running, so a crashed API would never have been restarted by the watchdog. A judge verdict outside the expected words is now "unverified" |
| Docs | ✅ README shortened for teammates. Design of retrieval, the answer layer and the technology choices moved to `docs/DESIGN.md`. Stale numbers removed |

### 2026-10-24 (first pass)

| Item | Outcome |
|---|---|
| Held-out sets (`eval/*_heldout.yaml`, written before any result) | ✅ They showed dense retrieval collapses on new wording (top-5 0.90 → 0.75), while hybrid holds (0.96) |
| "Thrips threshold" regression | ✅ Not reproducible (variance of the 7B model) |
| Fewer "partial" claims via a stricter prompt | ⚠️ No measurable effect |
| Faster dose answers | ✅ Deterministic product ↔ rate check: median 26.6 s → 8.3 s |
| BM25 weight 3.0 | ⚠️ Won on dev, lost top-5 on held-out, so not adopted |
| Usage view | ✅ `kb usage`, `GET /usage`, test-page panel; eval runs excluded |
| Test page | ✅ Redesigned; checked in headless Chromium (light/dark, desktop/mobile) |
| Bugs | ✅ `max_sources` 12 < 14 silently dropped chemical advice; the 7B judge rejected correct steps (now 14B); species mixing now counts as unsupported |

### 2026-10-23

- Hybrid retrieval.
- LLM claim check, added because a dose from a *different* product passed the number check.
- One chunk per pesticide entry, because a model attached flonicamid's timing to bifenthrin.
- Cached advice generated locally with 14B, because Groq's daily token budget ran out on day 1.
- Cloud-first router built from the providers' docs. Pollinations was removed: the shared campus IP makes its anonymous tier unusable.
- Watchdog.

## Next — doable without anyone else

1. **JH document pipeline (when asked):** PDF → text with page numbers → tier `jh`, cited like UC IPM.
2. **Option B deployment:** build and test the Hugging Face Space (`Dockerfile` untested; no Docker here).
3. **Rank-1 retrieval for questions that don't name the pest** is still the weakest number (held-out #1 0.73 in the 21-pest view). The next candidate is a larger reranker (`bge-reranker-v2-m3`), but it is slower on CPU. Any change needs a **new** held-out set, ideally written with JH.
4. **Partial steps:** if JH's review shows they matter, route partial diagnosis steps to human review before they are cached.

## Blocked — needs someone else

| Item | Waiting for | Why it matters |
|---|---|---|
| Human review of `reports/advice_review.csv` and the `answer_review_*.csv` sheets | JH mentor / agronomist | The only real check of usefulness and of "partial" claims; approvals can become a "reviewed by JH" badge |
| JH confirmation of the label list | JH agronomist | `labels.yaml` now matches the `strawberry-vision` classes (2 added: spittlebugs, pillbugs/sowbugs; plus `strawberry_not_invertebrate`). Cyclamen mite has no usable public photos |
| Real `risk_url` | Weather team's service | Contract, schema and mock are ready (`contracts/`); e2e E10/E11 prove the answer survives an unreachable risk service and passes a level through unchanged. Vision is connected (`../strawberry-vision`, BioCLIP 2 model (run K2) since 2026-10-25, `diagnosis_min_confidence` = its τ 0.1981) |
| Real risk service | Farhan (weather, `strawberry-risk/`) | Same as "Real `risk_url`" above. The UI is now `../app/` (Flutter mobile web, repository owner), already connected to `POST /analyze` |
| Stale API process on :8011 | You (the assistant's attempt to stop it was blocked) | An old e2e instance from an earlier session still listens on 127.0.0.1:8011. Harmless (local only), but it holds memory; stop it with `kill <pid>` after checking `ps` |
| A team repository and its visibility | Team decision (see `docs/TEAM_MERGE.md`) | Must be private because of the UC IPM terms |
| First commit of the repository (`strawberry-project/`) | You | Needed before teammates' folders are added with `git subtree add` |
| JH documents → tier `jh` | JH Biotech crop documents and product labels | The "JH guidance found?" box and citations to JH pages |
| `jh_products.yaml` content | Ben (JHB product labels) + JH agronomist review | Output 4, "recommended JH product". Format, validation and guide are ready (`docs/JH_PRODUCTS.md`); the LLM must never pick products |
| 30–50 test questions written with JH | Mentor meeting | A fresh, realistic held-out set |
| Stable public URL | A Cloudflare account + domain (named tunnel), or a Hugging Face account (Option B) | The quick-tunnel URL changes when the tunnel restarts |
| Auto-start after a server reboot | Server admin (cron/systemd), or someone running `scripts/start_all.sh` | The watchdog survives disconnects and crashes, not reboots |
| Permission to use UC IPM text in a commercial or public product | UC IPM (ask via JH) | UC IPM terms allow educational use only |
| Disease knowledge (powdery mildew, gray mold) | Team decision on who owns it | Out of this project's scope; answered with `not_found` / `unknown_label` |
| Rotate the OpenRouter API key before going public | You (OpenRouter dashboard) | The key was printed into a session log on 2026-10-23 |

## Known risks

- **Free cloud tiers change.** Free models and limits change without notice, and Groq's daily token budget is small.
- **Shared GPUs.** Our models need about 6 GB (7B) and 10 GB (14B); other users' jobs can fill the GPU.
- **Dated pesticide tables.** PMG tables are from 07/2018. Every chemical step carries a "check the current label" warning.
- **LLM judge bias.** The claim judge is an LLM of the same family as the generator, so it may favour it. Human review remains the reference.
- **The held-out sets are wearing out.** Each confirmation leaks a little. They have been used for the hybrid, BM25-weight and reranker decisions.
