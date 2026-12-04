# Answer layer and deployment

## What runs where

```
grower / UI ──HTTPS──► Cloudflare tunnel ──► FastAPI (kb/api.py, :8010)
                                               │  retrieval: ChromaDB + bge-base, BM25, bge-reranker-base (all CPU)
                                               │  advisor:   gates → prompt → validation → claim check → cache
                                               ▼
                                  LLM router (kb/llm.py), tried in order (cloud first):
                                  1. openrouter    gemma-4-31b → gemma-4-26b → nemotron-3.5-super-vl (all :free,
                                                   one request with OpenRouter's `models` fallback array)
                                  2. groq          openai/gpt-oss-120b (reasoning_effort low)
                                  3. groq-alt      openai/gpt-oss-20b  (separate per-model quota)
                                  4. local-ollama  qwen2.5:7b on this server (:11435, own instance), no limits
                                  claim check (judge): local qwen2.5:14b (a 7B judge rejected correct steps), no cloud quota
                                  none available → "sources_only": UC IPM excerpts + talk to an expert
```

Only the LLM needs a GPU. Retrieval, embeddings, reranking and the API run on CPU (about 2 GB RAM for the API process once the embedding model and reranker are loaded).

## API

| Endpoint | Body | Notes |
|---|---|---|
| `GET /` | | Test page: photo (sample tray, upload, or a label + confidence) or a question; the four-part answer |
| `GET /demo/*` | | Sample photos of the test page and the app (`kb/static/demo/demo.json`: license and attribution per photo) |
| `GET /health` | | KB size, LLM providers with cooldowns, remaining free quota and (Groq) `tokens_today` / `daily_token_limit`, judge |
| `GET /usage` | `?days=7&include_eval=false` | Requests per day, providers used, diagnoses per county; eval runs (`via: eval`) excluded unless `include_eval=true`; needs `X-API-Key` |
| `GET /labels` | | `labels.yaml` (vision label → pest group) |
| `POST /ask` | `{"question": "...", "pest_group": null}` | Needs `X-API-Key` |
| `POST /advise` | `{"label": "strawberry_spider_mite", "confidence": 0.92, "county": "Ventura", "risk": {...}}` | Needs `X-API-Key`; `risk` comes from the weather team and is passed through unchanged |
| `POST /analyze` | multipart `county` + `photo` or `label` (+ `confidence`) | End-to-end flow; see `docs/INTEGRATION.md` |
| `POST /app-api/analyze` | multipart `county` + `photo` | The grower app's keyless, photo-only twin of `/analyze` (10/min per phone; `KB_APP_PUBLIC=0` turns it off); see `docs/INTEGRATION.md` |
| `GET /diagnoses` | `?limit=&county=&include_eval=false` | Diagnosis log for the dashboard (eval runs excluded by default); needs `X-API-Key` |
| `/mcp/` | MCP streamable HTTP | Same tools as `python -m kb.mcp_server`; needs the API key |

Interactive docs are at `/docs`.

Every response has:
- `status`: `answered`, `sources_only`, `not_found`, `low_confidence`, `healthy` or `unknown_label`;
- `message`: one friendly sentence to show first;
- `talk_to_expert`: `{recommended, reason, contact}`;
- `sources` (with URLs).

`answered` responses also carry:
- `steps`: `[{category, text, citations}]`;
- `confirm_in_field`;
- `warnings` (pesticide label/date notice);
- `jh_products`: empty until `jh_products.yaml` is filled and reviewed by JH.

**Guarantees from the advisor:**
- Every step cites a retrieved source, and every number in it appears in that source. Steps that fail either check are dropped and listed in `validation.issues`. If no step survives (validation or claim check), the answer is `sources_only`, never `answered` with an unchecked summary, and it is never cached.
- Malformed LLM output (not JSON, a list instead of an object, non-text content, judge verdicts without an `id`) never gives HTTP 500: it is retried once or degrades to `sources_only`; a malformed verdict counts as unverified.
- The LLM must state whether the sources answer the question (`answerable`). Questions outside the KB (e.g. powdery mildew) return `not_found`.
- Diagnosis advice is cached per label until the KB, prompt or labels change (`data/cache/advice/`). Only the weather `risk` part changes daily.
- Every `ask`/`advise` is appended to `data/logs/requests.jsonl`, and every `/analyze` to `data/logs/diagnoses.jsonl` (served by `/diagnoses`). Since 2026-11-10 lines in both files carry `via` (api, cli, eval, mcp; MCP over HTTP is `mcp`). Diagnosis lines written before that have no `via` and count as real use. Test runners mark their requests with `X-KB-Via: eval` (accepted only with the API key).

## Option A — this server (running now)

```bash
scripts/start_all.sh       # own Ollama (+ pull model) → API → Cloudflare quick tunnel
scripts/status.sh          # what is running + public URL + /health
scripts/stop.sh            # stop all (or: scripts/stop.sh tunnel)
```

Secrets are in `.env` (copy `.env.example`; never commit it). Logs go to `logs/`, PIDs to `run/`.

### Capacity, measured 2026-10-23

| Item | Value |
|---|---|
| GPUs | 2 × RTX 6000 Ada (48 GB), **shared with other users**: 30–36 GB were already in use |
| Our models | `qwen2.5:7b` (Q4, about 6 GB VRAM) answers live questions. `qwen2.5:14b` (Q4, about 10 GB) is used offline to generate and claim-check the cached diagnosis advice. Ollama loads either on demand. The start script picks the GPU with the most free memory |
| Latency (warm) | About 4–22 s per question, depending on which provider answers; 1–3 s of it is the CPU reranker (`KB_RERANKER=none` turns it off). Dose answers are checked deterministically (product ↔ rate), so they are no longer slowed by a second LLM call: median 8.3 s vs 26.6 s before, local model. The 14B LLM judge runs only when that check can't decide. Cached diagnosis advice comes back in under 1 s |
| Latency (cold) | about 55 s for the very first load. The model unloads after 30 min idle (`OLLAMA_KEEP_ALIVE`) to free the shared GPU, so the first request after a quiet period is slower |
| Concurrency | 2 parallel generations (`OLLAMA_NUM_PARALLEL=2`); further requests queue. Rate limit is 10 requests/min per client (`KB_RATE_LIMIT`); the client is the app user's address only for requests from the app's own site (`X-Proxy-Secret`), otherwise the TCP peer, so everything through the API's own tunnel shares one `127.0.0.1` bucket (`docs/INTEGRATION.md` → "Access") |

This is enough for a capstone demo and class or mentor testing. It is not meant for many simultaneous growers.

### Option A limitations

- **The quick-tunnel URL changes every time the tunnel restarts.** For a fixed URL, use a named Cloudflare tunnel (needs a Cloudflare account and a domain) or Option B.
- **Crashes are healed, reboots are not.** `scripts/start_watchdog.sh` (started by `start_all.sh`) runs `scripts/ensure_running.sh` every 5 min under `nohup`, so it survives SSH disconnects and restarts a dead Ollama, API or tunnel (log: `logs/watchdog.log`). This server has no `crontab` and no systemd user services, so **after a reboot run `scripts/start_all.sh` once**. A restarted tunnel gets a new URL, written to `run/public_url`.
- **Uptime depends on the lab server and the shared GPU.** If Ollama is down or slow, requests roll to the cloud providers (when keys are set), then to `sources_only`.
- **Another user runs an Ollama on the default port 11434.** Ours runs separately on 11435 from `~/.local/ollama`; don't use theirs.

## Free-tier limits and how the router respects them

Limits come from the providers' docs (checked 2026-10-24) and were confirmed with response headers:

| Provider | Free limits | What the router does |
|---|---|---|
| OpenRouter `:free` models | 20 req/min; **50 req/day** (1000/day once $10 of credits were ever bought) | Before each call it reads `free_model_daily_requests.remaining` from `GET /api/v1/key` (cached 60 s, costs no quota). At 0 it skips OpenRouter until 00:00 UTC. The 3 free models go in one request as the `models` array: OpenRouter falls back between them server-side, and the request counts once. `reasoning: {effort: none}` (allowed: none of the 3 is reasoning-mandatory). |
| Groq, per model | 30 req/min, 1000 req/day, 8000 tokens/min, **200,000 tokens/day** | Reads `x-ratelimit-remaining-requests` on every response and skips the model at 0 until `x-ratelimit-reset-requests`. On 429 it waits `retry-after`. `groq-alt` uses a second model with its own quota. `reasoning_effort: low`, `include_reasoning: false` (gpt-oss always reasons; low effort cut latency from about 8 s to about 1.5 s and saves daily tokens). **Token brake (2026-11-10):** `usage.total_tokens` of every reply is counted per model over a rolling 24 h in `data/logs/llm_tokens.json` (shared by all processes); when used + 5,000 reserve would pass `daily_token_limit` (200,000) the model is skipped without a request (`token_budget`). A 429 on "tokens per day" blocks the model in that file until `retry-after` (1 h if absent). The test page and `/health` show "groq tokens used today: N / 200000". |
| All | — | 429/402/5xx → cooldown from `Retry-After` / `X-RateLimit-Reset`. An empty or non-text answer (e.g. a reasoning model that spent `max_tokens` thinking) rolls to the next provider instead of retrying the same model. Each router (writer, judge) has its own pool of 8 HTTP workers (`llm.max_concurrent`); each request has a hard wall-clock limit (timeout + 5 s) counted **from when the call starts**, so waiting in the queue never cools a provider down. A call that cannot start within that limit is `busy` (no cooldown) and the answer falls back to `sources_only`. |

**Budget in practice:**
- One live question uses 1 OpenRouter request (2 if the first answer fails validation).
- Claim checks run locally and cost no cloud quota.
- Cached diagnosis advice costs nothing.

So OpenRouter covers about 40–50 questions a day; after that Groq takes over, then the local model. **Don't run the full answer eval through the cloud chain**: it uses about 30 requests. Use `--providers local-ollama` for routine evals.

**Tested 2026-10-24** with the full cloud-first chain:
- OpenRouter answered via Nemotron (both Gemma models were rate-limited upstream; the `models` array handled it in the same request), about 5–11 s.
- Groq gpt-oss-120b answered in about 1.4 s, gpt-oss-20b in about 1.2 s.
- Tokens per question (measured 2026-10-25 with gpt-oss-20b, same prompt as 120b): 1,680 and 2,565 (prompt 1.2–2.1k +
  completion ≈ 0.5k). So Groq's 200k tokens/day per model is roughly 80–120 questions, and its 8k tokens/minute about
  3–4 questions per minute. Groq's headers report requests/day and tokens/minute, not tokens/day, so the router keeps its
  own count (see the table). Groq's docs do not say how the daily window resets; our 429s of 2026-10-25 show a rolling
  window ("Used" fell within one evening, `retry-after` of minutes), so the count is a rolling 24 h. The count sees only
  this server's own calls since 2026-11-10; the 429 block is the backstop. `kb eval-answers` estimates questions × 2,500
  tokens per limited model and refuses when that exceeds what is left (`--force` overrides; warning above 80%), and
  paces at least 60 × 2,500 / 8,000 ≈ 19 s per question.
- A 6-question mini check: 6/6 correct after the scope instruction was added (out-of-scope questions declined, in-scope answered).

## Option B — free cloud host (alternative)

Use this when the lab server is unavailable, or a stable public URL is needed.

1. Create a Hugging Face Space with the **Docker** SDK and push this project. The `Dockerfile` is ready: CPU torch, the embedding model and the reranker baked in, `vectordb/` copied, port 7860. Keep the Space **private** (UC IPM terms).
2. In the Space settings, add the secrets `KB_API_KEY`, `OPENROUTER_API_KEY` and `GROQ_API_KEY`. The image sets `KB_LLM_PROVIDERS=openrouter,groq,groq-alt` (there is no local Ollama in the cloud).
3. Optional hybrid: also list `local-ollama` in `KB_LLM_PROVIDERS` after exposing the lab Ollama through its own tunnel. Change that provider's `base_url` accordingly, and protect the tunnel.
4. A database is only needed if the diagnosis log must survive Space restarts. A free Supabase Postgres would do; it is not used yet.

**Status:** the Dockerfile has **not been built or tested** (Docker isn't available on this server).

### Option A vs a server outage

In Option A the API runs on the same server as Ollama. The cloud fallbacks cover "Ollama is down, busy or out of GPU memory", **not "the server is down"**. Surviving a server outage needs the API itself hosted elsewhere (Option B).

### Free-tier behaviour

- Free hosts sleep when idle, so the first request is slow.
- Free LLM tiers have rate limits. When one provider rate-limits (HTTP 429), the router cools it down and rolls to the next. When all are exhausted, the grower gets the `sources_only` response: UC IPM excerpts, "try again in a few minutes", and an expert contact. This is a designed state, not an error.
- Free LLM APIs may use submitted data. Ask JH before sending their internal documents through them.

## Content and usage terms

UC IPM text is © UC Regents. It may be used for educational purposes with credit. A public or commercial deployment for JH Biotech needs UC IPM's permission (see README).
