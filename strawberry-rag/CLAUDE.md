# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

The JH Biotech capstone (NCCU, Fall 2026) knowledge base and answer layer for **invertebrate pests of strawberry**. It builds a vector database from UC IPM content, and an answer layer has an LLM write cited advice for a question or a vision-model diagnosis, served over HTTP. Keep the domain strictly to the 21 invertebrate pests on UC IPM's strawberry page (`config.yaml → scope`, `../docs/GOALS.md`): no plant diseases, weeds, other crops, or off-list pests such as whiteflies, vinegar fly and saltmarsh caterpillar.

This folder is one block of the repository `strawberry-project/` (see `../CLAUDE.md`). The vision model in `../strawberry-vision/` is a separate block owned by the same user. Keep the two independent: they talk only through `labels.yaml` and `contracts/vision_response.schema.json`. The weather/risk module and the UI belong to other team members: **never edit their code or folders.** This block only receives:
- their outputs: a diagnosis `label` + `confidence` (mapped via `labels.yaml`) and a `risk` dict, passed through;
- JH product data (`jh_products.yaml`).

The interfaces with them are in `contracts/` (JSON Schemas, `openapi.json`, recorded examples), described in `docs/INTEGRATION.md`. How this folder goes into a team repository is in `docs/TEAM_MERGE.md`.

## Commands

Run commands from this folder (`strawberry-rag/`) with its own venv (`.venv/`, Python 3.12, CPU torch). `/workspace/users/genai01/.venv` is an unrelated venv; don't use it. If this folder is moved, rewrite the old path in the `.venv/bin` script headers (`sed`), or `uvicorn`/`pytest`/`ruff` stop working.

```bash
.venv/bin/python -m kb run                 # crawl → clean → chunk → index (incremental)
.venv/bin/python -m kb clean               # re-parse raw HTML only (no network)
.venv/bin/python -m kb chunk && .venv/bin/python -m kb index   # rebuild chunks, sync vectors
.venv/bin/python -m kb index --dry-run     # show what would be embedded/deleted
.venv/bin/python -m kb verify              # 14 end-to-end checks → reports/validation.json
.venv/bin/python -m kb eval                # 30-query retrieval test → reports/retrieval_eval.{json,md}
.venv/bin/python -m kb query "text" -k 5 --pest-group lygus_bugs --category monitoring
.venv/bin/python -m kb stats | export
.venv/bin/python -m kb ask "how do I monitor thrips?"         # answer layer (needs an LLM provider)
.venv/bin/python -m kb advise strawberry_spider_mite --confidence 0.9 [--no-cache]
scripts/start_all.sh | scripts/status.sh | scripts/stop.sh      # own Ollama :11435 + API :8010 + tunnel + watchdog
.venv/bin/python -m kb eval --mode hybrid                      # retrieval eval with BM25+dense fusion
.venv/bin/python -m kb eval --mode hybrid --queries eval/queries_heldout.yaml --tag heldout
.venv/bin/python -m kb usage [--days 7]                        # requests/day, providers, quota (evals excluded)
.venv/bin/python -m kb eval-answers --providers local-ollama --tag run1_dev   # answer eval (local: no quota; refuses if a Groq model's token budget is too small, --force overrides)
.venv/bin/python -m kb judge-answers --tag run1_dev                         # claim check of that report
.venv/bin/python -m kb repair-answers --base-tag run1_dev --tag run1_dev_repB --mode selfcheck   # PLAN #9 experiment: one repair pass over a judged report (then judge-answers on the new tag)
.venv/bin/python -m kb answer-variance --tags run1_dev,run2_dev,run3_dev --name dev   # mean + range
.venv/bin/python -m kb contracts                               # regenerate contracts/openapi.json after API changes
.venv/bin/python -m kb check-products                          # validate jh_products.yaml (exit 1 on problems)
nohup .venv/bin/python -m kb e2e > logs/e2e.log 2>&1 &          # acceptance E1–E13 vs the running API → reports/e2e_<date>.md
.venv/bin/python -m kb review-advice [--provider groq]         # advice per label → reports/advice_review.csv
.venv/bin/python -m kb.mcp_server                              # MCP server, stdio (also mounted at API /mcp/)
.venv/bin/uvicorn --app-dir scripts mock_partners:app --port 8020   # MOCK vision/risk for e2e tests only
.venv/bin/python -m pytest -q                                   # offline: no network, no model
.venv/bin/ruff check kb tests scripts                          # lint (rules in pyproject.toml)
.venv/bin/python -m pytest tests/test_parse.py::test_pmg_page_treatments_metadata_and_categories
```

After changing `parse.py` or `chunk.py`, run `clean → chunk → index → verify → eval`; none of these hit the network.

## Architecture

Each stage reads only the previous stage's files, so stages can be re-run and inspected on their own:

`crawl.py` → `data/raw/` (untouched HTML + `manifest.json` + append-only `fetch_log.jsonl`) → `clean.py`/`parse.py` → `data/clean/docs/<doc_id>.json|.md` → `chunk.py` → `data/chunks/chunks.jsonl` → `store.py` → `vectordb/` (ChromaDB). All settings live in `config.yaml`, loaded by `kb/config.py`. `KB_EMBEDDING_MODEL` overrides the model.

Key cross-file behaviour:
- **Crawl scope** comes from `config.yaml` seeds. Only anchors under the named headings of each seed page are followed (`crawl.section_links`), one level deep, on `allowed_domains` only, with robots.txt checked. Links found inside pest pages are recorded in `data/clean/discovered_links.json`, never fetched. Extra pages go in `crawl.extra_urls`.
- **`doc_id` = `<seed name>__<url slug>`** (e.g. `pmg__lygus-bug`). It keys the raw file, the cleaned file and the `pest_groups` mapping in `config.yaml`, which links the same pest across the two sources (`pestnotes` = primary tier, `pmg` = supplementary). Renaming a seed changes every doc_id and chunk_id.
- **`parse.py` handles two UC IPM templates** (Pest Notes: `div.content-body`; PMG: `div.col-md-12.col-lg-10`) plus a generic `<main>` fallback.
  - PMG `table-treatment-legacy` tables have their own row-pattern parser, covering lettered options, `PLUS`/`or` connectors, group labels like "ORGANIC OPTIONS", mode-of-action and comments.
  - Information categories come from the page's own headings via `CATEGORY_RULES`, deepest heading first. Rule order matters.
  - References, the publication box, captions and disclaimers are kept out of embedded text.
- **Chunking is section-bounded**: one heading path and one category per chunk, with sizes from `config.yaml → chunking`. `table_note` blocks (PMG table intros and footnotes) are always standalone chunks so that cross-document dedup can collapse them. Identical bodies across docs are stored once, with `also_found_in` and `n_sources`, and get `pest_group="multiple"` when the sources are different pests.
- **Incremental sync relies on deterministic IDs**: `chunk_id = sha256(doc_id|section_path|body_hash)[:24]`, plus a `text_hash` of the embedded text (context header + body). `store.sync` embeds only new or changed chunks, deletes stale ones and updates metadata-only changes in place. Re-running on unchanged data must report `embed_new_or_changed: 0`, and `verify` checks this.
- **The collection name includes the model slug** (`strawberry_invertebrates__baai-bge-base-en-v1-5`), so changing the model builds a new collection. Queries must use the same model plus the BGE `query_instruction` prefix, which is stored in the collection metadata. Chroma metadata must be scalars; lists are stored as delimited strings.
- **Answer layer** (`llm.py`, `advisor.py`, `api.py`):
  - The LLM only writes. Gates in code decide unknown/healthy/low-confidence labels, `min_score`, the LLM's own `answerable` flag, and products (`jh_products.yaml` only).
  - `_validate` drops steps without a valid citation or with numbers absent from the cited source; spelled-out numbers count.
  - When no provider answers, the response is `sources_only`, never an error. When no step survives `_validate` or the claim check, it is also `sources_only` (`invalid_llm_output`): a summary alone is never "answered" and never cached (PLAN #1, 2026-11-10).
  - Model output is read defensively (`advisor._as_object` unwraps `[{…}]`; non-object JSON, non-list `steps`, judge verdicts without a string `id` are skipped or retried; `llm.chat` treats non-text `content` as `empty_output`). No output shape may give HTTP 500 (PLAN #2; `tests/test_decisions.py`, `tests/test_llm_router.py`).
  - Diagnosis advice is cached per label in `data/cache/advice/`, keyed by KB fingerprint + `PROMPT_VERSION`. Bump `PROMPT_VERSION` when the prompt changes.
  - Providers are OpenAI-compatible and tried in `config.yaml` order: **openrouter → groq → groq-alt → local-ollama** (the user's choice: cloud first).
    - `KB_LLM_PROVIDERS` / `LLMRouter(only=[...])` select and order providers; "name@model" swaps the model.
    - Per-provider options: `fallback_models` (sent as OpenRouter's `models` array), `quota_check: openrouter` (pre-check `GET /key`), `extra_body` (reasoning settings), `cooldown_seconds`.
    - The judge has its own list (`advisor.judge_providers`, local first).
  - Secrets live in `.env` (template: `.env.example`, comments on their own lines): `KB_API_KEY`, cloud keys.
- **Integration** (`integration.py`): `/analyze` and the MCP `diagnose` tool run photo → vision service (`integration.vision_url` = `http://127.0.0.1:8030/vision`, the `../strawberry-vision` block; `advisor.diagnosis_min_confidence` must equal its model card's `threshold`) or a given label → `advisor.advise` → risk service (`integration.risk_url`). The final `message` is assembled by code (no extra LLM call). Each request appends to `data/logs/diagnoses.jsonl`, which `/diagnoses` serves to the dashboard. Partner contracts are in `docs/INTEGRATION.md`. Never point the public API (:8010) at `mock_partners`. `kb e2e` starts its own instances on :8013/:8014 and refuses a port that is already in use. A stale uvicorn from an earlier session listens on :8011 (its own config); don't use that port.
- **Grower app endpoint** (`/app-api/analyze`, used by `../app` through its own site): photo only, no API key, per-client rate limit; `KB_APP_PUBLIC=0` puts it behind the key. The app is photo-only on purpose (the user removed its Ask tab, 2026-10-25): don't add keyless LLM endpoints.
- **Client address and key guessing** (`api.client_id`, `api._check`; PLAN #4, 2026-11-10): `cf-connecting-ip` is trusted only when `X-Proxy-Secret` equals `KB_PROXY_SECRET` (`.env`, same value in `../app/.env`; the app site sends both headers). Otherwise the client is the TCP peer. Every request counts toward the rate limit before the key check; 5 wrong keys in 15 min lock a client out for 15 min (429 + `Retry-After`); idle counters are swept every minute. Everything through the API's own quick tunnel shares the `127.0.0.1` bucket (documented in `docs/INTEGRATION.md`).
- **Input checks** (PLAN #3): `/analyze` and MCP `diagnose` need `confidence` 0–1 (finite) with a `label` (`integration.check_inputs` → `InvalidInput` → 422 / tool error); county ≤ 60 characters; uploads are read at most 10 MB + 1 byte (413) and rejected early from `Content-Length`; `/analyze` rejects non-image content types (415). The 422 handler stringifies NaN so the error itself can't 500.
- **MCP** tools are defined once in `mcp_server.build_server()`. `api.py` mounts them at `/mcp/` (stateless streamable HTTP; host check off; API key + rate limit + lockout enforced by the `guard_mcp` middleware), and the API lifespan runs `mcp.session_manager`. Tools log `via: mcp`.
- **mcp 2.x API:** `from mcp.server.mcpserver import MCPServer` (FastMCP was renamed); client results use snake_case (`structured_content`, `server_info`).
- **Scope filter at chunking** (`chunk.in_scope`): `scope.exclude_pest_groups` documents and `scope.exclude_sections` are never chunked or indexed; raw/clean files stay. `verify` fails if an excluded group has chunks. The question prompt names the excluded pests as out of scope.
- **Off-list pest gate** (`Advisor._names_only_excluded_pest`, `scope.exclude_names`): a question naming whiteflies, vinegar fly or saltmarsh caterpillar and no in-scope pest gets `not_found` without an LLM call. A 14B writer had answered the whitefly question from thrips pages.
- **Supporting-only pages** (`crawl.extra_urls[].supporting_only`, `Advisor._only_supporting_cited`): the cultural-tips page may support a pest answer but never answer alone. Groq and 14B answered irrigation and runner questions from it (found 2026-10-25).
- **Vision familiarity gate:** a vision response with `unfamiliar: true` → `low_confidence` (expert), no advice, no risk. The current vision model (BioCLIP 2, run K2) has τ 0.1981, so this gate, not τ, catches odd photos.
- **Answer writers on dev (2026-10-25):** 7B is the most faithful (76% supported) but wrongly declines some garden-page pests. 14B answers everything (72%). Groq gpt-oss-120b scored 66–71% (3 runs). Prompt ".6" was rejected for 7B and, on retest, for Groq (`KB_PROMPT_VARIANT=.6` selects it in an eval process only; the API never sets it). Prompt ".7" (2026-11-10, rule 3 + "no rankings/judgements, sizes, colours, species names or 'especially' details the text doesn't give") was rejected for 7B: 74.7% supported on 2 judged dev runs vs 76.2%, plus one more wrong decline (crown moth); `reports/faithfulness_experiment_2026-11-10.md`. The 14B judge loops on one .7 lygus answer (Ollama "token repeat limit"). `judge-answers` stores per-step verdicts and reasons (`judged_steps`).
- **Repair pass after the claim judge** (PLAN #9 a/b, 2026-11-10, experiment, not live): `KB_STEP_REPAIR=rewrite|selfcheck` (eval processes only; the API never sets it; it suffixes `PROMPT_VERSION` so the advice cache is separate) makes `Advisor._check` send flagged steps back to the writer once (`repair_steps`) and judge the result again. `kb repair-answers` applies the same pass to a judged answer-eval report. On dev (paired with tonight's 3 `.5` 7B runs, 76.8%): `rewrite` (partial steps, cited text only) 80.0%, rejected (one more unsupported step per run, rule 4); `selfcheck` (partial + unsupported, with the judge's reasons) 86.2%, held-out 73.2% → 79.3%, passed but not promoted. The repair call goes to `self.router` (the live writer chain), so turning it on live would spend cloud requests. PLAN #9 (c), Groq `qwen/qwen3.8-27b` as writer (`logs/f2_groq_qwen.py`, in-memory provider with `reasoning_effort: none`; not in `config.yaml`): 81.1% / 83.1%, 26/28 answered, inconclusive (the brake allowed 2 of 3 runs; its account limit includes 1 000 output tokens/minute). `reports/faithfulness_experiment_2_2026-11-10.md`.
- **Named-pest routing** (`hybrid.routed_search`, `advisor.route_named_pests`, env `KB_ROUTE_NAMED_PESTS`): a question containing a pest's UC IPM page title gets up to 4 of that pest's passages first. Added after e2e E7: the reranker ranked cutworm/corn-earworm above the wireworm page. Names come only from page titles; single generic words (mite, bug, beetle, moth) never route.
- **JH products** (`kb/products.py`): validated against `contracts/jh_products.schema.json` plus the scope; invalid entries are dropped and counted in `/health → jh_products_rejected`; the table stays empty until Ben fills it.
- **Retrieval for free-text questions is hybrid** (`hybrid.py`): BM25 over `chunks.jsonl` (built in memory) fused with dense results by RRF. The top `rerank_pool` (20) are re-ordered by the cross-encoder `advisor.reranker` (`BAAI/bge-reranker-base`, about 1–3 s on CPU; `KB_RERANKER=none` disables it, and tests never load it). `score` stays the dense cosine (None for keyword-only hits), and `min_score` gates on the best dense score. Diagnosis retrieval (`_diagnosis_hits`) stays dense + category filters.
- **Claim check** (`Advisor._judge`, `advisor.verify_claims: diagnosis|all|off`): a second LLM call rates each step against its cited text (claim IDs C1..Cn, including summary and confirm).
  - Unsupported steps are dropped, partial ones are marked `support: partial` with the judge's reason in `support_note` (clipped at a word boundary), and a summary judged partial or unsupported is removed (unverified text is kept). A verdict outside supported/partial/unsupported counts as unverified.
  - It runs on diagnosis advice and on any live answer with chemical/organic steps containing numbers.
  - `kb judge-answers` applies it to the answer-eval report.
- **Questions get a balanced context** (`Advisor._balance`): at most `MAX_TREATMENTS` (2) pesticide entries unless `PRODUCT_INTENT` matches (spray, insecticide, rate, dose…). Without this, one-product-per-chunk entries crowd out monitoring/cultural text.
- **Diagnosis retrieval** takes `per_category` (2) sources for each of the 7 `DIAGNOSIS_CATEGORIES`, so `max_sources` must be ≥ 14. At 12, chemical_control (last) was silently cut.
- **The claim judge must be 14B** (`judge_providers: local-ollama@qwen2.5:14b`). A 7B judge dropped correct steps while quoting the source that supports them. The judge prompt treats each product *and each species* as separate: a trait or rate moved to another one is "unsupported".
- **Live dose answers use a deterministic attribution check** (`_attribution_ok`): when every dose step cites only treatment entries, each number must be in the entry of the product named nearest before it. The LLM judge runs only when that returns None/False. Cached diagnosis advice always gets the LLM judge.
- **Every log line carries `via`** (api | cli | eval | mcp), in `requests.jsonl` and, since 2026-11-10, in `diagnoses.jsonl`. It is a parameter (`advise(..., via=)`, `ask(..., via=)`, `Integrator.analyze(..., via=)`), not shared state. Test runners send `X-KB-Via: eval` with the key (`api.via_of`); `/usage` and `/diagnoses` leave eval out unless `include_eval=true` (PLAN #6). Logs written before 2026-10-24 are archived in `data/logs/archive/`.
- **Retry-After** is parsed as decimal seconds (`llm._seconds`); per-provider `cooldown_seconds` is the fallback.
- **LLM HTTP pools** (PLAN #5): each `LLMRouter` (writer, judge) has its own pool (`llm.max_concurrent`, 8). The wall-clock limit (timeout + `llm.WALL_CLOCK_GRACE` 5 s) starts when the call starts; a call that can't start within it is `busy` (no cooldown, `LLMUnavailable` at once).
- **Groq token brake** (`llm.TokenLedger`, PLAN #7): providers with `daily_token_limit` (groq, groq-alt: 200000; `tokens_per_minute` 8000) count `usage.total_tokens` per host+model over a rolling 24 h in `data/logs/llm_tokens.json` (`llm.token_log`). The chain skips the model (`token_budget`, no HTTP call) when used + `token_reserve` (5000) > limit; a 429 on "tokens per day" blocks it in the file until Retry-After (1 h fallback). Groq's docs don't say how TPD resets; our 2026-10-25 429s show a rolling window. Only this server's own calls are counted, so the 429 block stays the backstop.
- **Similarity scores do not separate in-scope from out-of-scope questions** ("powdery mildew" scores 0.67 vs in-scope minimum 0.58). Don't raise `min_score` to reject off-topic questions; that is the job of the `answerable` check.
- **Tests are hermetic** (`tests/conftest.py`, PLAN #8): `kb_root` builds a throwaway project root (config copy, a 3-page KB indexed with `FakeEmbedder`, temp logs/cache, no `.env`); `make_advisor(writer=[…], judge=[…])` gives a real `Advisor` with a scripted `ScriptedRouter`; `api_module` imports `kb.api` against that root. `labels.yaml`, `jh_products.yaml` and `contracts/` are only read. Checks of the real built KB use the `real_kb` fixture and are skipped where it is not built (170 tests here; in a copy without `data/`, `vectordb/` or `.env`: 165 passed, 5 skipped). `tests/test_live_contracts.py` validates real recorded `/risk` responses (`tests/fixtures/risk/`).
- **Contracts:** `tests/test_contracts.py` checks the mock partners against `contracts/*_response.schema.json`, every `/analyze` outcome and `contracts/examples/*.json` against `analyze_response.schema.json`, and that `contracts/openapi.json` equals `app.openapi()`. Change a contract by **adding** optional fields only; the consuming team reviews.
- **Service scripts** (`scripts/_common.sh → is_running`) treat zombies as dead: PID 1 here never reaps children, and `kill -0` succeeds on a zombie. `ensure_running.sh` health checks use `curl --max-time 10`; if the PID in `run/api.pid` is alive but unhealthy it is stopped (TERM, 15 s, then KILL) before a new API starts, so two copies never run. `demo_check.sh` reads OpenRouter's `/key` from Python (key from the environment, never on a command line). `demo_screens.py` uses a free Chrome debugging port and deletes its temporary profile (it holds the API key). (PLAN #10, 2026-11-10.)

## Rules for this project

- **Use our own Ollama, not the shared one.** The Ollama on port 11434 belongs to another user (`genai09`). Ours is `~/.local/ollama` on port 11435; never pull models into theirs. The GPUs are shared, so keep `OLLAMA_KEEP_ALIVE` short.
- **Never let the LLM pick or invent JH products, rates or timings.**
- **Long jobs (review-advice, evals) must run under `nohup … &` with a log in `logs/`.** The user's SSH connection drops sometimes, and jobs tied to the session die with it.
- **Don't run `pkill -f <pattern>`** when the pattern also appears in the shell command itself; it kills the shell. Use `scripts/stop.sh` or kill by PID.
- **Free tiers:**
  - Limits are documented in `config.yaml` and `docs/DEPLOY.md`: OpenRouter free = **50 requests/day**, 20/min; Groq per model = 1000 req/day, 8000 tokens/min, **200k tokens/day**.
  - **Measured 2026-10-25:** one question to Groq gpt-oss ≈ 1.7–2.6k tokens (prompt 1.2–2.1k + completion ≈ 0.5k, `usage` field).
    A dev answer eval (~35 LLM calls) ≈ 60–75k tokens: at most ~3 runs per day per model, shared with the live API (TPD hit
    2026-10-25). TPM 8k allows only ~3–4 questions/min, so use `--pace 20` or more. TPD is not in Groq's headers
    (docs: `x-ratelimit-*` = requests/day and tokens/minute only), so the router keeps its own count (`data/logs/llm_tokens.json`, see "Groq token brake").
  - **Research the provider's docs before changing how we call it**, and test with 1–3 requests, not a full eval (`kb eval-answers` through the cloud chain uses about 30 OpenRouter requests).
  - Check remaining quota without spending it: `GET https://openrouter.ai/api/v1/key` → `free_model_daily_requests`; Groq `x-ratelimit-*` headers (e.g. from `GET /openai/v1/models`).
  - Reasoning models: OpenRouter `reasoning: {effort: none}`; Groq gpt-oss `reasoning_effort: low` + `include_reasoning: false`. Otherwise they can spend `max_tokens` thinking and return empty content.
- **Diagnosis advice is generated locally with `qwen2.5:14b` and cached:** `nohup .venv/bin/python -m kb review-advice --provider local-ollama@qwen2.5:14b --pace 0 > logs/review_advice.log 2>&1 &` (about 6 min for 15 labels, generation + claim check).
  - Groq's free daily token budget (200k/day for gpt-oss-120b) is too small for bulk work.
  - Bumping `PROMPT_VERSION` or re-indexing (new KB fingerprint) invalidates the cache, so regenerate it, then restart the API (`kill $(cat run/api.pid)`; the watchdog restarts it, or run `scripts/start_api.sh`).
- **PMG treatment entries are one chunk each** (`chunk.STANDALONE`) and are deduplicated only within a pest. Packing several products in one chunk let models attach one product's timing to another. Don't revert this.
- See `docs/ROADMAP.md` for what is blocked on other teams or on JH.
- **Don't re-crawl casually.**
  - UC IPM's robots.txt asks crawlers to avoid weekday daytime (Pacific time). Keep the 3 s delay.
  - `kb run` always re-requests the 2 seed pages; detail pages are reused for 7 days unless `--refresh` is passed. Prefer `clean`/`chunk`/`index`, which work on saved raw HTML.
- **Never fabricate data.**
  - Missing dates and scientific names stay empty.
  - Scientific names come only from the structured Pest Notes header.
  - Don't merge similar but non-identical recommendations.
- **Dev vs held-out evaluation:**
  - `eval/queries.yaml` and `eval/answer_queries.yaml` are the dev sets (used while developing). `eval/*_heldout.yaml` are held-out sets written 2026-10-24 before any result.
  - Choose settings on dev, confirm **once** on held-out, and keep a change only if held-out doesn't get worse. Example: `bm25_weight` 3.0 won on dev but lost hit@5 on held-out, so it stays 1.0; the reranker passed.
- Don't derive fixes from held-out misses (e.g. a synonym list built from them).
- Held-out #1 (`*_heldout.yaml`) has been used for four decisions (hybrid, BM25 weight, reranker, routing as a no-regression check). Held-out #2 (`eval/queries_heldout2.yaml`, written by the assistant 2026-10-24) has been used once (routing). The next retrieval change needs a fresh set, ideally written with JH.
- Eval reports carry a "21-pest view" (`in_scope`): queries judged only on in-scope groups, so runs before and after the scope change compare fairly. Never edit the eval sets to drop off-list queries.
- **Don't overwrite reports:** use new `--tag`s; `review-advice` writes `advice_review.csv` plus a dated copy. The API allows 10 requests/minute per client, so `kb e2e` waits and retries on HTTP 429.
  - Never tune on held-out, never edit either set to make results pass, and report misses honestly.
  - Answer evals are noisy run to run (7B at temperature 0.1): don't treat a single-item change as a regression without re-running. Report 3 runs with `kb answer-variance`.
- **Content is © UC Regents.** UC IPM allows personal/educational use with credit kept, and forbids commercial distribution or storage in a retrieval system without permission. Keep provenance metadata on every chunk, and don't download images.
- When changing parsing or chunking, check `reports/validation.json` and update any numbers quoted in `README.md` / `docs/DESIGN.md` (chunk counts, eval metrics) to match the new run.
