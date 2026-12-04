# Strawberry Pest Advisor: knowledge base and answer layer

Column 2 of the JH Biotech capstone (NCCU, Fall 2026), **"Build RAG storage to recommend a knowledge and solution"**. It covers **the 21 invertebrate pests on UC IPM's strawberry page** only (scope table: [`../docs/GOALS.md`](../docs/GOALS.md); `config.yaml → scope`). Plant diseases, weeds, other crops and pests not on the list (whiteflies, vinegar fly, saltmarsh caterpillar) are out of scope.

What it does:
1. **Knowledge base.** A reproducible pipeline collects the UC IPM pages for these pests, cleans and chunks them, and stores them in a vector database: 40 pages → 481 chunks, the 20 pest groups of the 21 pests plus general pages, ChromaDB + `BAAI/bge-base-en-v1.5`.
2. **Answer layer.** A free LLM writes cited advice, for a grower's question or for the vision model's diagnosis. Code decides what is allowed in an answer. The LLM only writes.
3. **API.** `/analyze` takes a photo or label plus a county and returns the diagnosis, the advice and the regional risk. It is served over HTTP and MCP, and the other teams' vision and risk services plug in by URL.

This folder is one block of `strawberry-project/`. The photo model lives next to it in `../strawberry-vision/`.

| If you are… | Read |
|---|---|
| a teammate integrating with this (vision, weather, UI) | [`docs/INTEGRATION.md`](docs/INTEGRATION.md), [`contracts/`](contracts/), [`docs/TEAM_MERGE.md`](docs/TEAM_MERGE.md) |
| running or deploying it | [`docs/DEPLOY.md`](docs/DEPLOY.md) |
| curious how it works | [`docs/DESIGN.md`](docs/DESIGN.md) |
| checking status, next steps and blockers | [`docs/ROADMAP.md`](docs/ROADMAP.md) |

## Quick start

```bash
cd strawberry-project/strawberry-rag
python3 -m venv .venv
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu   # CPU-only torch
.venv/bin/pip install -r requirements.txt          # or requirements.lock.txt for exact versions
cp .env.example .env                               # optional: API key, free LLM keys

.venv/bin/python -m kb query "cat-faced strawberries with hollow seeds"   # retrieval only, no LLM
.venv/bin/python -m kb ask "how do I monitor thrips?"                    # cited answer (needs an LLM)
.venv/bin/python -m pytest -q                                             # offline tests
```

The folder already contains the collected pages, the chunks and a built `vectordb/`, so nothing needs to be crawled. The first run downloads about 1.5 GB of model weights from Hugging Face: the embedding model and the reranker.

**Run the API locally** with `.venv/bin/uvicorn kb.api:app --port 8010`, then open `http://localhost:8010/` (test page) or `/docs`. The grower app (`../app`) has its own site and public URL (`../app/scripts/start_all.sh`). On the lab server, `scripts/start_all.sh` starts our own Ollama, the API, a public Cloudflare URL and a watchdog (see `docs/DEPLOY.md`).

**Without any LLM**, `query`, `/health`, `/labels` and the MCP `search_knowledge` tool still work. `ask`/`analyze` then return `sources_only`: the relevant UC IPM excerpts and an expert contact.

## How it works in one picture

```
UC IPM pages ─crawl─► data/raw ─clean─► data/clean ─chunk─► data/chunks ─index─► vectordb (ChromaDB)
                                                                                    │
question ──► hybrid retrieval (BM25 + dense → rerank; named pest's passages first) ──┤
diagnosis label ──► per-category retrieval (identification … chemical control) ─────┘
        │
        ▼
gates in code (unknown / healthy / low confidence / off-topic) → LLM writes JSON with citations
        → drop steps without a valid citation or with numbers not in the source
        → claim check (14B judge, or a deterministic product↔rate check for dose answers)
        → answer + sources + "talk to an expert"      (no LLM available → sources_only)
```

LLM providers are tried in order: **OpenRouter free → Groq free (2 models) → our own Ollama** on the lab server. Limits and settings are in `config.yaml` and `docs/DEPLOY.md`.

## Commands

All commands are `.venv/bin/python -m kb <command>`:

| Command | What it does |
|---|---|
| `run [--refresh]` | crawl → clean → chunk → index, incremental. **Crawls UC IPM**: avoid weekday daytime, Pacific time |
| `clean` · `chunk` · `index [--dry-run]` | Single stages, with no network. After changing `parse.py`/`chunk.py`, run all three, then `verify` and `eval` |
| `query TEXT [-k N] [--pest-group G] [--category C] [--strawberry-only] [--json]` | Dense search with metadata filters, no LLM |
| `stats` · `export` | Counts by tier/category/pest · portable JSONL + NumPy dump |
| `verify` | 14 end-to-end checks → `reports/validation.json` |
| `eval [--mode dense\|hybrid] [--queries F --tag T]` | Retrieval hit@1/hit@5/MRR → `reports/retrieval_eval*.md` |
| `ask "QUESTION"` · `advise LABEL [--confidence C] [--no-cache]` | Answer layer |
| `eval-answers [--providers P] [--queries F --tag T]` · `judge-answers --tag T` | Answer-layer eval and claim check. Use `local-ollama`: a cloud run uses about 30 of the 50 daily OpenRouter requests |
| `answer-variance --tags T1,T2,T3 --name N` | Mean and range over repeated answer evals |
| `review-advice [--provider P] [--refresh]` | Generates and claim-checks the advice for every label → cache + `reports/advice_review.csv` |
| `usage [--days 7]` | Requests per day, providers used, quota left (eval runs excluded) |
| `contracts` | Regenerates `contracts/openapi.json` |
| `check-products` | Validates `jh_products.yaml` against `contracts/jh_products.schema.json` (exit 1 on problems); see `docs/JH_PRODUCTS.md` |
| `photo-eval --api URL --sets CSV,… --tag T` | Photos (CSV: image_id,path,label; `eval/photo_sets/`) through `/analyze`; outcome per photo (correct / referred / missed / wrong advice) → `reports/photo_eval_*` |
| `e2e [--only E1,E10]` | Acceptance scenarios E1–E13 against the running API → `reports/e2e_<date>.{json,md}` (starts its own API instances on :8013/:8014 for the risk scenarios) |
| `e2e --scenarios eval/demo_scenarios.yaml` | The 11 sample photos and 2 example questions of the demo → `reports/demo_<date>.{json,md}` |

Also: `python -m kb.mcp_server` (MCP over stdio), `ruff check kb tests scripts` (lint), and `scripts/start_all.sh | status.sh | stop.sh`.

### Demo

- **Test page** (`/`, `kb/static/index.html`): photo or question in, the four-part answer out. A sample tray loads the
  demo photos from `/demo/demo.json` (`kb/static/demo/`: real test-split photos with license and attribution, plus one
  blurred copy made for the photo check). A strip shows which checks the request passed or stopped at; a photo result
  carries a specimen label ("det. AI photo model — not confirmed"). A guess rejected by a gate is shown as
  "best guess, not used", never as the identification.
- **Pre-flight:** `scripts/demo_check.sh [--quick]` checks vision, API, local Ollama, tunnel, τ against the model card,
  AI-writer cooldowns and OpenRouter's free requests left, then runs the demo scenarios (about 3 min, rate limit 10/min).
  It prints READY or NOT READY.
- **Hand-test photos:** `../test_photos/` (93 real test-split photos, `answer_key.csv` with what the live system answered;
  git-ignored, third-party licenses). Run through the API with `kb photo-eval` → `reports/photo_eval_hand_test_set_2026-10-25.md`.
- **Screenshot backup:** `CHROME=… scripts/demo_screens.py [--width 390]` clicks every sample in headless Chrome
  (DevTools protocol) → `reports/demo_screens_<date>/`. Chrome here needs `LD_LIBRARY_PATH` with libnss3 and friends
  (not installed system-wide).

## Project layout

```
config.yaml           every setting: sources, pest groups, chunking, model, LLM providers, advisor
labels.yaml           vision label → pest_group (matches ../strawberry-vision classes; JH to confirm)
jh_products.yaml      pest_group → JH products (empty on purpose until Ben fills it and JH reviews it; docs/JH_PRODUCTS.md)
.env.example          names of the secrets and overrides (.env itself is never committed)
kb/                   the Python package
  crawl, parse, clean, chunk, store     pipeline stages
  hybrid                                BM25 + dense fusion + cross-encoder rerank
  llm                                   provider router (order, quotas, cooldowns, fallback)
  advisor                               answer layer: gates → retrieval → LLM → checks → cache
  integration                           /analyze: vision → advice → risk; diagnosis log
  api, mcp_server, static/index.html    HTTP API, MCP tools, test page (static/demo/: sample photos)
  products                              jh_products.yaml loader + validation
  e2e                                   acceptance scenarios against the running API
  validate, evaluate, answer_eval, usage, cli
contracts/            JSON Schemas + OpenAPI + recorded examples shared with the other teams
eval/                 test questions: dev sets, held-out sets (*_heldout*.yaml), e2e_scenarios.yaml, demo_scenarios.yaml
tests/                pytest, offline (fake embedder, stub LLMs)
scripts/              start/stop/status, watchdog, demo_check.sh, demo_screens.py, mock partner services (tests only)
data/                 raw HTML → clean docs → chunks (+ logs and cache, not committed)
vectordb/             ChromaDB store
reports/              validation, retrieval and answer evals, review sheets for JH (old runs in archive/)
docs/                 DESIGN, DEPLOY, INTEGRATION, TEAM_MERGE, ROADMAP, JH_PRODUCTS
EXECUTION_LOG.md      what changed, tests run with results, next step
Dockerfile            Option B (Hugging Face Space), not yet built
```

## Results (2026-10-24, after aligning to the 21 pests)

**Knowledge base:** `verify` passes 14/14 checks. Re-running the pipeline on unchanged sources re-embeds 0 chunks. The 3 off-list PMG pages stay in `data/raw` and `data/clean` (provenance) but are not indexed.

**Retrieval** (right pest found, k = 5, hybrid + rerank). Dev = questions used while developing; held-out = written before any result and never used for tuning. "21-pest view" = queries with an in-scope pest, judged only on in-scope groups, so before and after compare fairly. The full sets also contain 2–3 whitefly/saltmarsh queries, which now correctly find nothing.

| | dev, before → after | held-out #1, before → after | held-out #2 (new), routing off → on |
|---|---|---|---|
| right pest at rank 1 | 0.889 → 0.926 | 0.636 → 0.727 | 0.792 → **1.00** |
| right pest in top 5 | 1.00 → 1.00 | 0.955 → 0.955 | 0.958 → 1.00 |
| MRR | 0.924 → 0.952 | 0.752 → 0.807 | 0.875 → 1.00 |

- "Before → after" = removing the off-list pages and adding the cultural-tips page (27 dev / 22 held-out queries).
- Sources: `reports/retrieval_eval_{before,after}_t2_{dev,heldout}_hybrid.md` (line 12, "21-pest scope view") and `reports/retrieval_eval_route{0,1}_heldout2_hybrid.md`. Held-out #1 rank 1 is 0.636 → 0.727 on the 22 in-scope queries; on all 24 queries (including the 2 off-list ones) it is 0.667 before and after, which is the headline `pest_hit@1` in those reports and in the `route{0,1}_heldout` reports. The dev "before" values 0.889 / 0.924 are not in any report file: `retrieval_eval_before_t2_dev_hybrid.md` gives 0.923 / 0.94 on its 26 in-scope queries (30 in total: rank 1 0.897, MRR 0.932). Checked 2026-11-10.
- Named-pest routing (a question naming a pest by its UC IPM page title gets that pest's passages first) changed nothing on dev or held-out #1. Held-out #2 was written for this decision by the assistant, who knew the mechanism, so its gain is probably optimistic.

**Answers:**
- Local `qwen2.5:7b`, 3 runs each. Claim judge `qwen2.5:14b`.
- Full tables are in `reports/answer_eval_variance_t2_{dev,heldout}.md`.

| | dev (19 in scope + 10 out of scope) | held-out (14 + 8) |
|---|---|---|
| in scope: answered, right pest cited | 19/19 in every run | 14/14 in every run |
| expected category in the answer | 10/10 | 10/11 in every run (*) |
| out of scope declined | 10/10 | 8/8 |
| whitefly question (now off-list) declined | 3/3 runs | 3/3 runs |
| steps fully supported, mean (range) | 77.1% (75.0–79.7); before 75.7% | 76.5% (71.4–81.6); before 79.7% |
| unsupported steps per run | 0–2 | 1–2 |

The supported-rate ranges before and after overlap, so the difference is within run-to-run noise.

**Which LLM writes the answers** (2026-10-25). Dev set extended to 28 in-scope questions, so all 21 pests have at least one. Judge `qwen2.5:14b`; `reports/answer_eval_llm_*`:

| Writer | In scope answered (28) | Steps fully supported | Median latency | Note |
|---|---|---|---|---|
| `qwen2.5:7b` local (3 runs) | 24 | 76.2% (75.0–77.3) | 2.1 s | Wrongly declines garden-page pests (spittlebug damage, crown moth, wireworms) although those pages are in its sources |
| `qwen2.5:14b` local (3 runs) | 28 | 71.6% (70.1–72.5) | 3.7 s | Also answered the whitefly question from thrips pages |
| Groq `gpt-oss-120b` (1 run 2026-10-24; 2 runs 2026-10-25) | 27 | 66.4%; 70.8%, 67.8% | 1.4 s | Declined whiteflies correctly |

- **Adopted: a code gate.** A question that names an off-list pest (`scope.exclude_names`: whiteflies, vinegar fly, saltmarsh caterpillar) and no in-scope pest gets `not_found` before any LLM call.
- **Rejected: prompt wording ".6"** ("same-pest garden pages count"). It lowered 7B's supported steps to 72.3% (3 runs; the ranges don't overlap with ".5") and did not fix its wrong declines. Groq scored 79.8% with it on 1 run (2026-10-24).
- **Retest with Groq (2026-10-25, `reports/answer_eval_p{5,6}groq_r*_dev_1025.md`):** ".5" 70.8% and 67.8%, ".6" 67.0%; answered 27/28 and declined 10/10 in every run. The rule fixed beforehand (".6" only if its 3-run range sits above ".5"'s) can no longer be met, so ".6" stays rejected; yesterday's 79.8% was run-to-run noise. Groq's 200k tokens/day ran out after about 3.5 runs (one question ≈ 1.7–2.6k tokens, measured; a dev run ≈ 60–75k), so the last runs were not made. `KB_PROMPT_VARIANT=.6` selects the variant in an eval process only.
- `kb judge-answers` now stores each step's verdict and the judge's reason (`judged_steps`), and lists partial steps in the report.

(*) The reranker's one cost. For "What should organic growers use against slugs?" it pushes the organic-control passage out of the 6 sources. The answer still recommends iron phosphate bait, a product organic growers can use, but it is filed under chemical control. It was not tuned away, because that would mean tuning on the held-out set.

**End-to-end acceptance** (`python -m kb e2e`, real test-split photos through the vision service):
- **14/14 pass with the BioCLIP 2 vision model**: run K3 (`reports/e2e_2026-10-25.md`), then the production run K2 (`reports/e2e_2026-10-25_115118.md`), and again after the 2026-11-10 fixes (`reports/e2e_2026-11-10_014849.md`). Photos were re-selected by the rule written in `eval/e2e_scenarios.yaml`; E13 (whiteflies) is now declined by the code gate.
- **End-to-end photo evaluation** (`kb photo-eval`, final system): on 206 real strawberry photos, 85% get correct advice or answers, 10% are referred, and 1.9% get wrong advice. On 250 unsupported-pest photos, 17% get wrong advice (previous ConvNeXt model: 69% / 26% / 1.9% / 26%). Reports: `reports/photo_eval_*_2026-10-25.md`.
- Earlier runs are kept: `reports/e2e_2026-10-24.md` (10/14, which found the wireworm retrieval gap) and `reports/e2e_2026-10-24_211044.md` (14/14, ConvNeXt model).

**Cached diagnosis advice** for the 16 advised labels (local `qwen2.5:14b`, claim-checked by the 14B judge): 100 claims supported, 41 partial, 3 unsupported (dropped). 14 of 16 labels have a chemical-control step; spittlebugs and pillbugs/sowbugs have only a Pest Notes page with no pesticide table, which is correct. The sheet is `reports/advice_review.csv` (dated copies `advice_review_*.csv`), ready for JH review. Whiteflies, the disease class and the beneficial class get an expert referral instead of advice.

The **known weak spots** are:
- rank-1 retrieval for new wording;
- "partial" steps, where the source supports the main point but not every detail. They are shown with a "partly in source" badge and the judge's reason.

The claim judge is itself an LLM, so the JH review of the CSVs is the real reference. See `docs/ROADMAP.md`.

## Limitations

- **Sources are UC IPM only, California-oriented.** PMG thresholds, timings and products are written for California commercial production.
- **Many Pest Notes pages cover many host plants.** Chunks carry `strawberry_specific` (page level) and `mentions_strawberry` (chunk level), and `--strawberry-only` filters on them.
- **Pesticide tables are dated** (PMG 07/2018, Aphids 04/2024). Every chemical step carries a "check the current label" warning.
- **Missing data stays missing.** 13 of 21 Pest Notes pages show no update date, and scientific names are taken only from the structured header (5 pages). Nothing is guessed.
- **Depth-1 crawl.** The 417 links found inside pest pages are recorded in `data/clean/discovered_links.json`, not fetched. Approved pages can be added via `crawl.extra_urls`.
- **The parser is tuned to the current UC IPM templates.** If the site layout changes, `verify` will flag empty documents.

## Terms of use for the collected content

All text is © Regents of the University of California (UC Statewide IPM Program). UC IPM's [Legal Notices](https://ipm.ucanr.edu/GENERAL/copyright.html) allow downloading for personal use and reproducing for educational purposes, with credit lines kept. Otherwise, no part may be "stored in a retrieval system" without written permission, and commercial distribution is prohibited.

What this project does about it:
- Every chunk keeps its source URL, publication and authors, so answers cite UC IPM.
- Images are not downloaded.
- The crawler identifies itself, obeys robots.txt, waits 3 s between requests, and runs outside the site's weekday working hours.

**Before a commercial product, a public deployment or a public repository, request permission from UC IPM** (via JH).
