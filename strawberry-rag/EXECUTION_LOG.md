# Execution log — strawberry-rag

The log for resuming work: what changed, the tests run with their actual results, and the next step. Newest first. Detailed numbers live in the reports it points to; history before this log is in `docs/ROADMAP.md` → "Iteration log".

## Current state (2026-11-10, overnight fixes PLAN #1–#8, #10 live)

- **Scope:** the 21 UC IPM strawberry invertebrates.
  - Off-list pest questions are declined in code.
  - The cultural-tips page is `supporting_only` (never the only cited source).
- **Knowledge base:** 40 documents → 481 chunks (fingerprint `1ef72288e513f459`). `verify` 14/14.
- **Live:** API :8010 (restarted 2026-11-10 ~01:40 with PLAN #1–#8, #10) + tunnel + watchdog. Prompt `.5`; the advice cache is valid (no prompt bump, no re-index).
- **Tests:** 170 pytest passed; ruff clean. Hermetic: in a copy without `data/`, `vectordb/`, `.env` → 165 passed, 5 skipped (real-KB checks).
- **#9 faithfulness:** option (b) "one self-check round" passed dev and held-out (2026-11-10, experiment 2) but is **not live** (`KB_STEP_REPAIR` unset); owner decision.
- **Acceptance:** `reports/e2e_2026-11-10_014849.md`, 14/14 pass; `scripts/demo_check.sh` READY, demo 13/13 (`reports/demo_2026-11-10_014434.md`).
- **Prompt:** `.5` (live). `.6` retested with Groq 2026-10-25 and rejected again.
- **Demo:** `scripts/demo_check.sh` READY, demo scenarios 13/13 (`reports/demo_2026-11-10_014434.md`, after the overnight restart); deck https://claude.ai/artifact/2WbX96FYF96u5aW3G9Yovz.
- **End-to-end photos, final system** (`reports/photo_eval_final_k2_2026-10-25.md`):
  - test_context (206): correct 85%, referred 10%, said healthy 3% (all photos where the pest is not visible), wrong advice 4 (1.9%);
  - pest visible (167): correct 95%, wrong advice 2.4%;
  - test sample: 94% correct;
  - unsupported photos: wrong advice 17%.

## 2026-11-10 — overnight: PLAN #9 options (a), (b), (c) (worker "rag-faithfulness-2")

Request: coordinator task (pre-registered rule, 3 judged dev runs and a verdict per option; local Ollama; Groq only
for (c) within the #7 brake; no promotion). Full report: `reports/faithfulness_experiment_2_2026-11-10.md`; worker
report `/workspace/users/genai01/.overnight/reports/rag-faithfulness-2.md`.

- **Code, opt-in only:** `KB_STEP_REPAIR=rewrite|selfcheck` (env; suffixes `PROMPT_VERSION`) → `Advisor._check` =
  `_judge` + one `repair_steps` writer call over flagged steps + a second `_judge`. Off: `_check` is `_judge`
  (the live API was not restarted and has neither switch). `kb repair-answers --base-tag --tag --mode` applies the
  same pass to a judged answer-eval report (never overwrites). `_summary`, `_section_texts`, `_row_sources` factored
  out of `answer_eval.py`.
- **Tests:** `tests/test_step_repair.py` (7): switch off → no repair call; rewrite replaces a partial step and is
  judged again; a repaired step the second check rejects is dropped; empty fix drops, invalid number/missing id keeps
  the original; rewrite never sends unsupported steps and an outage changes nothing; verdicts mapped back to steps;
  `repair-answers` turns a row without steps into `sources_only` and refuses to overwrite. `pytest -q` 170 passed,
  ruff clean.
- **Results (dev, paired with tonight's `.5` 7B runs, mean 0.768; judge 14B):** (a) rewrite 0.798/0.796/0.807 →
  **rejected** (rule 4 by 0.00001: one more unsupported step per run); (b) selfcheck 0.860/0.850/0.877 → passed,
  **held-out 0.732 → 0.793** passed; (c) Groq `qwen/qwen3.8-27b` writer 0.811/0.831, 26/28 answered, 0 unsupported,
  **inconclusive** (brake refused run 3 at 139 953/200 000 tokens). Judge-noise control (same answers re-judged):
  0.793/0.739/0.764 vs 0.793/0.739/0.773.
- **Found:** Groq's account limit for qwen3.8-27b has OTPM 1 000 (not in the docs table): ~1.8 answers/min. The 14B
  judge's "token repeat limit" loop cost one noise-control run (rerun as `_noisectl2`).
- **Next:** owner decides on (b) (repair writer, `verify_claims`, spot-read, then bump the prompt version and
  regenerate the cache); (c) run 3 after the token window frees.

## 2026-11-10 — overnight: PLAN #1–#8, #10, contract fixtures (worker "rag")

Request: coordinator task (PLAN §2 #1, #2, #3, #10, #4, #5, #6, #7, #8, contract tests; #9 as a stretch experiment). Full
report: `/workspace/users/genai01/.overnight/reports/rag.md`.

- **#1** `advisor._generate`: no surviving step (validation or claim check) → `sources_only` (`invalid_llm_output`),
  summary dropped, expert on, never cached; `_read_cache` ignores cached advice without steps. Tests:
  `tests/test_decisions.py::test_all_steps_rejected_is_sources_only_not_answered_and_not_cached`, `…dropped_by_the_claim_check…`,
  `…question_answer_without_steps_is_not_answered`.
- **#2** `advisor._as_object` (one-item list unwrapped, other shapes invalid), defensive `_validate`/`_judge` (verdicts without
  a string `id` skipped → unverified), `llm.chat` non-text content → `empty_output`. The FastAPI 422 handler stringifies NaN
  (the default one gave HTTP 500 on `{"confidence": NaN}`). Tests: `test_decisions.py` (broken shapes, malformed judge),
  `test_llm_router.py`, `test_api.py::test_broken_llm_output_never_gives_500`.
- **#3** `integration.check_inputs` (confidence required with a label, finite 0–1; county ≤ 60) → 422 / MCP tool error;
  uploads read at most 10 MB + 1 byte, `Content-Length` pre-check (413); `/analyze` non-image type → 415; `/ask` unknown
  `pest_group` → 422; MCP question/query/pest_group/category checks. Vision `confidence` NaN → `vision_unavailable`.
- **#4** `api.client_id`: `cf-connecting-ip` only with `X-Proxy-Secret` = `KB_PROXY_SECRET` (the app site sends it since
  01:27); `hmac.compare_digest` for key and secret; every request counted before the key check; 5 wrong keys / 15 min →
  15 min lockout (429 + Retry-After); idle counters swept each minute. Honest limits in `docs/INTEGRATION.md`.
- **#5** per-router HTTP pools, timeout from call start, queue timeout = `busy` without cooldown (`test_llm_router.py`).
- **#6** `via` on every diagnosis line (parameter, not shared state); `X-KB-Via: eval` with the key; `/usage`, `/diagnoses`
  exclude eval unless `include_eval=true`; `kb e2e`/`photo-eval` send the header. Live check: `kb usage` → diagnoses
  `{'untagged': 57, 'eval': 24, 'api': 14}`, total 71 (eval left out).
- **#7** Groq token ledger (`data/logs/llm_tokens.json`, rolling 24 h), skip at limit − 5000 without a request, TPD-429
  block, `/health` + test page "tokens used today", `kb eval-answers` estimate/refusal (`--force`) and TPM pacing.
- **#8** `tests/conftest.py` hermetic root + `ScriptedRouter`; `tests/test_decisions.py` (every `_generate` branch, cache
  hit/miss/bad entries, gates, real advisor in the integration flow); `test_api.py` hermetic.
- **#10** `demo_check.sh` OpenRouter check in Python; `demo_screens.py` free port + profile deleted; `ensure_running.sh`
  `--max-time`, second 30 s check, stale PID stopped before a restart; `api.py` header corrected.
- **Contract fixtures:** real `/risk` responses (rated spider_mites, no_rule loopers, no_data nematodes 2026-11-20) in
  `tests/fixtures/risk/`, `tests/test_live_contracts.py`.
- **Extra (integration-ops):** `sources[].updated` was `null` for undated pages (spittlebug) against the schema → `""`,
  also for advice cached earlier. Test: `test_contracts.py::test_a_source_without_a_date_has_updated_as_empty_string`.
- `kb contracts` regenerated (`X-KB-Via` header, `include_eval` query params; additive).
- **#9 experiment (not promoted):** prompt `.7` (env `KB_PROMPT_VARIANT=.7` only) rejected by the pre-registered rule: 7B
  dev supported 0.742 / 0.752 on 2 judged runs (run 3 unjudgeable: the 14B judge hit Ollama's "token repeat limit") vs
  baseline 0.762 (0.750–0.773), and one extra wrong decline (crown moth) in every run. Same-night `.5` control: mean 0.768
  (0.739–0.793). Report `reports/faithfulness_experiment_2026-11-10.md`; tags `p7q7_r{1,2,3}_dev`, `p5q7_r{1,2,3}_dev`.
- **Next:** owner review of the overnight decisions (rag report §4); #9 options (a) stricter partial handling and (b) one
  self-check round are untried.

## 2026-10-25 — prompt ".6" retest with Groq (experiment)

Request: "kerjakan nomor 4 dan 5 langsung end-to-end" (4 = retest prompt ".6" with Groq; the demo freeze was lifted).

- **Wording recovered** from the 2026-10-24 transcript: rule 6 adds "Sources about the same pest count even when they are
  written for home gardens or do not mention strawberry." `kb/advisor.py`: `RULE6_V5/RULE6_V6`; `KB_PROMPT_VARIANT=.6`
  switches the system prompt and `PROMPT_VERSION` (so the cache is separate) in an eval process only. The API stays `.5`.
- **Protocol fixed before the runs:** Groq gpt-oss-120b, dev set (28 in scope + 10 out of scope), 3 interleaved runs per
  variant, judge local qwen2.5:14b; adopt `.6` only if its supported-steps range lies above `.5`'s and answered/declined
  don't drop.
- **Runs:** `.5` r1 70.8%, r2 67.8%; `.6` r1 67.0%. All 27/28 answered, 10/10 declined, 0 unavailable.
  During `.6` r2 Groq returned HTTP 429 "tokens per day: limit 200000"; the script was stopped (the remaining runs would
  only record failures). With `.6`'s minimum already below `.5`'s maximum, the criterion cannot be met: **rejected**.
- **Lesson (measured afterwards, 2 requests via groq-alt):** one question ≈ 1.7–2.6k Groq tokens, so a dev eval ≈ 60–75k;
  the free tier allows about 3 eval runs per day per model, shared with live traffic, and TPM 8k needs `--pace 20`+.
  The runs were launched without this budget check (the token limits were in CLAUDE.md, but only requests were counted).
  Plan multi-run Groq evals across days, or keep them to 1–2 runs.
- **Checks:** 65 pytest passed, ruff clean, `demo_check.sh --quick` READY.

## 2026-10-25 — demo for the presentation (test page, pre-flight, deck, screenshots)

Request: "lanjutkan semuanya sampai selesai yang bisa dikerjakan, sekaligus /frontend-design update itu website testingnya".
Demo plan: about 10 minutes, for the lecturer, JH and the team; live, slides and a backup all have to work.
**Model and prompt freeze until the presentation.**

- **Test page redesigned** (`kb/static/index.html`):
  - same endpoints and behaviour as before: ask, analyze by photo or by label + confidence, API key, usage,
    writer chain, citation chips;
  - new: a tray of 11 sample photos (`/demo`, `kb/static/demo/demo.json` with license and attribution per photo),
    drag and drop, a strip showing the checks a request passed or stopped at, a specimen label on photo results,
    and the four numbered parts;
  - a guess rejected by the familiarity or confidence gate is shown as "best guess, not used";
  - on a phone the page scrolls to the answer.
  - `api.py` mounts `/demo` as static files.
- **`eval/demo_scenarios.yaml`** (D1–D13: the 11 sample photos + 2 questions). It runs with
  `kb e2e --scenarios …`; the report prefix now follows the scenario file (`reports/demo_<date>`).
- **`scripts/demo_check.sh`** checks:
  - vision, API, Ollama and the tunnel;
  - τ against the model card;
  - writer cooldowns and OpenRouter's free quota;
  - the demo scenarios.
  - Result: **READY, 13/13 pass** (`reports/demo_2026-10-25.md`).
- **`scripts/demo_screens.py`** takes headless Chrome screenshots of every step at 1440 px and 390 px into
  `reports/demo_screens_2026-10-25/{desktop,mobile}` (git-ignored, 16 MB). All 13 steps showed the expected verdict.
- **Deck** (English, 9 slides, private claude.ai artifact): https://claude.ai/artifact/2WbX96FYF96u5aW3G9Yovz.
  - The numbers come from `reports/photo_eval_final_k2_2026-10-25.md`, `photo_eval_old_convnext_2026-10-25.md` and the
    vision CLAUDE.md backbone round.
  - The demo slide uses three screenshots as backup.
  - The cover has a `[Presenter name]` placeholder.
- **Checks:** 64 pytest passed (`test_public_endpoints` needed the `<title>` to keep "Strawberry Pest Advisor"); ruff clean.

## 2026-10-25 — completing the plan (D2, D4, scope gap)

- **D4, `qwen2.5:14b` as the answer writer, held-out (1 run, `reports/answer_eval_llm_q14_r1_heldout.md`):**
  - in-scope answered 14/15 (7B: 14/15); expected category 10/11 (same);
  - **out-of-scope declined 6/8** (7B: 8/8): it answered "How often should I irrigate…" and "…produce more runners?";
  - supported 94.9%, but the judge is the same model;
  - latency 1.8× 7B.
  - **Not adopted:** held-out got worse, which is the plan's rule.
- **Scope gap found that way:** Groq (the production writer after OpenRouter) also answered both questions, from the cultural-tips page alone.
  - **Fix:** `crawl.extra_urls[].supporting_only: true` + `Advisor._only_supporting_cited`. An answer whose cited sources are all supporting-only pages becomes `not_found`. Test added.
  - **Checked with 3 Groq calls:** irrigation → not_found, runners → not_found, "How can I prevent slugs?" → answered from the slug pages.
  - This was found through held-out questions. The fix is a general scope rule (a general page never answers alone), not a held-out-specific list.
- **D2, re-judged t2 runs** (copies `*_rejudge`, originals untouched) + 7B dev runs: why slug and thrips steps are "partial".

  | Pest | Partial steps | Causes |
  |---|---|---|
  | Slug | 17 (14 unique) | 6 widened claims (copper "around the planting area" vs "around the planter box"); 4 a product named that the cited text doesn't name (metaldehyde, "all formulations"); 3 an added purpose or condition; about 3 judge over-strictness |
  | Thrips | 7 (5 unique) | Almost all the "10 thrips per blossom" threshold: the source gives two sampling methods with different thresholds, and the answer gives one without saying which. A real incompleteness |

  - Suggested next prompt change, not applied (needs its own dev → held-out cycle): "state the sampling method when a threshold depends on it; don't widen locations or name products the cited text doesn't name".

## 2026-10-25 — end-to-end photo evaluation (new vs previous vision model)

- **New command:** `kb photo-eval --api URL --sets eval/photo_sets/*.csv --tag T`. Every photo goes through `/analyze`; the outcome is what the grower gets (correct / referred / missed / wrong_advice). It is reusable for JH photos (CSV: image_id, path, label).
- **Sets** (`eval/photo_sets/`): `test_context` (206 real strawberry photos), `test_sample` (10 test photos per class, fixed hash order, 193), `unsupported` (250 unsupported-pest photos).
- **Setup:** temporary API instances (:8015 new model through the live vision :8030; :8016 previous model through a temporary vision :8031 with its τ 0.822). Logs went to the scratchpad, so the dashboard log stayed clean. Both models had the familiarity gate.

  | Set | Model | Correct | Referred | Missed (said healthy) | Wrong advice |
  |---|---|---|---|---|---|
  | test_context (206) | new BioCLIP 2 | **84%** | 10% | 3% | 6 (2.9%) |
  | | previous ConvNeXt | 69% | 26% | 3% | 4 (1.9%) |
  | … pest visible (167) | new | **92%** | 5% | 0% | 6 (3.6%) |
  | | previous | 81% | 17% | 0% | 4 (2.4%) |
  | test_sample (193) | new | **95%** | 5% | 0% | 1 |
  | | previous | 91% | 8% | 0% | 3 |
  | unsupported (250) | new | 7% | 75% | 0% | **46 (18%)** |
  | | previous | 3% | 70% | 1% | 65 (26%) |

- **What the misses and wrong answers are:**
  - All 7 "missed" photos of the new model are photos where the reviewer could not see the pest (`context_visibility.csv`).
  - Wrong advice on real photos: 5 caterpillar look-alikes (3 photos of one corn-earworm observation called loopers, cutworm→armyworm, leafroller→corn earworm) and 1 lygus nymph→aphid. The previous model had 4 of the same kind.
- **End-to-end median:** 0.85 s per photo (previous model 0.29 s).
- **Reports:** `reports/photo_eval_new_bioclip2_2026-10-25.md`, `reports/photo_eval_old_convnext_2026-10-25.md`.

## 2026-10-25 — experiment round ("lakukan semua rencana dan tahap baru, termasuk yang experimen")

- **WP4 (this block):**
  - **Judge reasons:** `judge-answers` stores `judged_steps` (verdict + reason per step) and lists partial steps.
  - **Dev set:** +8 dev questions for pillbugs/sowbugs, spittlebugs, strawberry crown moth and wireworms.
  - **Answer-writer comparison on dev** (judge 14B):

    | Writer | Runs | In scope answered (28) | Supported |
    |---|---|---|---|
    | 7B | 3 | 24 | 76.2% |
    | 14B | 3 | 28 | 71.6% (answered the whitefly question from thrips pages) |
    | Groq gpt-oss-120b | 1 | 27 | 66.4% |

    OpenRouter was not evaluated, to keep its last daily free requests for the live API.
  - **Diagnosis of 7B's declines:** retrieval is correct (the pest's own passages are in the 6 sources), but 7B states the sources lack what they contain.
  - **Adopted:** `scope.exclude_names` gate (decline off-list pest questions in code). Test added.
  - **Rejected:** prompt ".6" ("same-pest garden pages count"): 7B 76.2% → 72.3% (3 runs each, ranges don't overlap), wrong declines unchanged. Groq 66.4% → 79.8% on 1 run: retest when there is quota. `PROMPT_VERSION` back to `.5`, so the cache stays valid.
- **Vision side** (`../strawberry-vision/EXECUTION_LOG.md`, item 13):
  - **Promotion:** BioCLIP 2 (K3) promoted. τ 0.7692 → 0.2461, copied to `diagnosis_min_confidence`.
  - **Familiarity gate:** the response field `unfamiliar` is handled in `integration.analyze` (→ `low_confidence`, expert, no advice, no risk). Test added.
  - **New contract example:** `contracts/examples/vision_response_bioclip2_spider_mite_photo.json`.
- **E2E:**
  - photos re-selected by the documented rule for the new model (E3 and E5 changed);
  - **14/14 pass** (`reports/e2e_2026-10-25.md`); E13 is declined by the gate in 0.0 s.

## 2026-10-24 — E2E brief ("Strawberry E2E Prompt.md"), user's own blocks only

Decisions from the user:
- **D1:** keep a whitefly class "trained by us, maximum accuracy".
- **D2, D3:** the defaults.
- **D4:** "later, but keep the format scalable": format and validation only.

### T1 · `docs/GOALS.md` (repository root)
- **Changed:** new one-page goals document: the four-part answer, the 21-pest table, out-of-scope list, MVP and not-MVP, owners and contracts, acceptance scenarios E1–E12 as testable statements, open questions for JH. Linked from the root `README.md`.
- **Tests:** none needed (document).

### T2 · Align to the 21 pests
- **D2:**
  - `config.yaml → scope` (pest groups, `exclude_pest_groups: [whiteflies, saltmarsh_caterpillar, vinegar_fly]`, `exclude_sections`);
  - `chunk.in_scope` drops excluded documents and sections at chunking;
  - `verify` checks that no excluded group is indexed;
  - `kb eval` reports a "21-pest view".
- **D3:** one page fetched on a Saturday (Pacific time), within UC IPM's robots.txt request: `crawl` = 2 seed pages unchanged + 1 new page. Weed, fertilizing, planting-date and harvest sections excluded.
- **Prompt `.5`:** off-list pests, diseases and weeds stay out of answers. Advice cache regenerated with `qwen2.5:14b`: 16 labels answered, 3 `unknown_label`; 100 supported / 41 partial / 3 unsupported (dropped) claims.
- **D1:** `labels.yaml → strawberry_whiteflies: out_of_scope` with its own message. Test: whitefly → `unknown_label`, expert, no steps.
- **Retrieval, 21-pest view** (hybrid + rerank, k = 5), before → after:

  | Set | Rank 1 | Top 5 | MRR | Reports |
  |---|---|---|---|---|
  | Dev | 0.889 → 0.926 | 1.00 → 1.00 | 0.924 → 0.952 | `reports/retrieval_eval_{before,after}_t2_dev_hybrid.*` |
  | Held-out | 0.636 → 0.727 | 0.955 → 0.955 | 0.752 → 0.807 | `reports/retrieval_eval_{before,after}_t2_heldout_hybrid.*` |

  No drop. On the full sets, hit@5 falls (dev 1.00 → 0.93, held-out 0.96 → 0.88) only because the whitefly and saltmarsh queries now find nothing, which is correct.
- **Answers** (3 runs each, `qwen2.5:7b`, judge 14B; `reports/answer_eval_variance_t2_*.md`):
  - in-scope answered and right pest: dev 19/19, held-out 14/14 in every run;
  - out-of-scope declined: 10/10 and 8/8;
  - the whitefly question is now declined in every run;
  - supported steps: 77.1% (75.0–79.7) vs 75.7% before; held-out 76.5% (71.4–81.6) vs 79.7% before. The ranges overlap, so this is run-to-run noise.
- **Vision side of D1 (`../strawberry-vision/EXECUTION_LOG.md`):**
  - a whitefly challenger raised whitefly recall from 0.88 to 0.95 (*T. vaporariorum* 0.69 → 0.94);
  - it failed the unsupported-photo gate (43% → 56%), so it was **not promoted**;
  - τ is unchanged, so this block's threshold is unchanged.
- **Live service:** restarted with `scripts/stop.sh api` + `scripts/start_api.sh`. Health: 481 chunks, 20 labels, τ 0.7692. Public URL healthy.
- **Process note:** `review-advice` overwrote `reports/advice_review.csv` once. The earlier sheet was rebuilt from the cache as `reports/advice_review_2026-10-24_before_t2.csv`, and `review-advice` now also writes a dated copy.

### T3 · JH product table: format only (D4: "later, but scalable")
- **Changed:**
  - `contracts/jh_products.schema.json` (product fields per D4; optional `supporting` list, never shown as a treatment; extra fields pass through);
  - `kb/products.py` (schema + scope validation; bad entries dropped with a message, counted in `/health → jh_products_rejected`);
  - `kb check-products`;
  - the commented example in `jh_products.yaml` (`products: {}` stays empty);
  - `docs/JH_PRODUCTS.md` for Ben, with one fake example clearly marked;
  - `analyze_response.schema.json`: `jh_products` description only.
- **Tests:** `tests/test_products.py`, 5 tests: shipped table valid and empty; a valid entry kept with extra fields; missing review or source, label not listing the pest, source without url/file, and unknown or disease pest groups all rejected with clear messages; `supporting` kept separately; the advisor shows only validated products.

### T4 · End-to-end acceptance run
- **Changed:**
  - `eval/e2e_scenarios.yaml`: E1–E12 + E12b (truncated JPEG) + E13 (whitefly question, D2). Real test-split photos; the selection rule is written in the file.
  - `kb/e2e.py` + `kb e2e`: calls the running API; starts separate API instances for the risk scenarios on :8013 (unreachable) and :8014 (mock on :8020); refuses an occupied port; waits and retries on HTTP 429.
  - `tests/test_e2e.py`, 4 offline tests of the checks.
- **Run 1** (`reports/e2e_2026-10-24.md`): 10 pass / 4 fail.
  - **E7, a real finding:** "How do I control wireworms in strawberries?" got `not_found`. The cross-encoder ranked cutworm and corn-earworm passages above the wireworm page (rank 7 of 6 kept); without the reranker it was rank 2. The LLM rightly declined.
  - **E10:** HTTP 401, a stale uvicorn of an earlier session on :8011 answered instead of the new instance. Stopping it was blocked by the permission system, so the runner moved to free ports and checks them.
  - **E12b, E13:** HTTP 429 from the API's 10 requests/minute limit; the runner now retries.
- **Fix for E7:** named-pest routing (`hybrid.routed_search`, `advisor.route_named_pests: true`).
  - Retrieval: dev unchanged; held-out #1 unchanged; fresh held-out #2 (`eval/queries_heldout2.yaml`, 24 queries written before the run) rank 1 0.792 → 1.00, top 5 0.958 → 1.00, MRR 0.875 → 1.00. Held-out #2 was written by the assistant knowing the mechanism, so the gain is likely optimistic.
  - Answer eval, 1 run each with routing: dev and held-out counts identical to without.
  - Tests: `tests/test_hybrid.py` +2.
- **Run 2** (`reports/e2e_2026-10-24_211044.md`): **14/14 pass, 0 degraded.**
  - Photo scenarios used cached 14B advice; E7 and E8 were answered by OpenRouter `nvidia/nemotron-3.5-super-vl:free`.
  - E10: risk `unavailable`, answer still given. E11: mock level and reason passed through unchanged, marked `[test data]`.

### T5 · Docs and final check
- **Docs updated:**
  - `README.md`, `docs/DESIGN.md`, `docs/ROADMAP.md`, `docs/INTEGRATION.md`, `docs/TEAM_MERGE.md`, `CLAUDE.md`;
  - `../strawberry-vision/docs/TAXONOMY.md`, `README.md`, `EXECUTION_LOG.md`, `DEPENDENCIES.md` (D6);
  - root `README.md`, root `CLAUDE.md`, `../docs/GOALS.md`.
- **README commands checked** (2026-10-24, about 21:20):
  - every documented `kb` and `sv` subcommand answers `--help`;
  - ran: `kb index --dry-run` (0 to embed, 0 to delete), `kb query`, `kb stats` (481 chunks / 40 documents), `kb check-products`, `kb usage`, `kb advise` (cached, 6 steps), `kb ask` (answered, 9 steps, OpenRouter gemma-4-26b free), `import kb.mcp_server`, `sv predict` on the README example (Lygus 0.94, `pest_observed`), `sv validate` (exit 0), both `scripts/status.sh`.
  - Not re-run, on purpose: `kb run`/`crawl` (UC IPM etiquette), training, and long evals already run above.
- **Final tests:** strawberry-rag 61 passed, ruff clean; strawberry-vision 17 tests OK, ruff clean. Public `/health`: ok, 481 chunks, 20 labels, τ 0.7692, 0 rejected products; vision `/health`: ok, production model unchanged.

### 2026-10-25 · Grower app (`../app`, Flutter mobile web)
- The app (Scan → take/choose photo → recommendation) is served at `/app/` from `../app/build/web` (`KB_APP_DIR` overrides).
- User request: the app must not ask for the key, the test page may. Added `POST /app-api/analyze`: photo-only, no key, same per-IP rate limit; `/analyze` (label path), `/ask`, `/usage`, `/diagnoses` and MCP keep the key. `KB_APP_PUBLIC=0` turns it off. Later the same day the app moved to its own site and URL (`../app/server/site.py` + its own tunnel), so the `/app/` mount was removed from this API. Checked through the public URL: `/app-api/analyze` without key → answered (spider mite 0.974, 6 steps); `/analyze` and `/ask` without key → 401. Tests 65 pass; `contracts/openapi.json` regenerated.

### 2026-10-25 · App redesign ("field scanner")
- The user approved the redesign reviewed as mockups (Claude Design canvas, shown through a temporary tunnel because the artifact link is tied to this server's account). `../app` was rewritten to it: Scan / Ask / History tabs, the IPM ladder, share with a PCA, on-device history.
- Added `POST /app-api/ask` (keyless, `app_ask_guard`: per-IP rate limit plus `KB_APP_ASK_DAILY`=20 questions per IP per 24 h). `tests/test_api.py` +1 (the cap answers before any LLM call). `contracts/openapi.json` regenerated. Tests 66 pass. One live question through the app's site: answered, 6 steps (OpenRouter).

- Same evening the user removed Ask from the app ("for the grower: photo input only"), so `/app-api/ask` and its daily cap were removed again; `/app-api/analyze` is the only keyless endpoint. Tests 65 pass. `scripts/stop.sh` now waits until a process has exited: right after a restart the dying API still answered (one `/app-api/ask` request reached it and used one OpenRouter call during the check).

## Next step

- Ben fills `jh_products.yaml`, then `kb check-products` and an API restart.
- When the weather teammate's service exists: set `integration.risk_url`, then `kb e2e`.
- The UI connects to `POST /analyze`: done by `../app/` (Flutter mobile web, 2026-10-25). Farhan builds the weather/risk service.
