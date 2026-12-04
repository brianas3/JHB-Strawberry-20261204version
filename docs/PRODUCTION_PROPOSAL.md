# Production proposal: running the strawberry pest advisor for real growers

PLAN item #20, course deliverable. Written 2026-11-10. All prices were read from the providers' official pages on
**2026-11-10** (each row gives the URL); they change often, so check them again before deciding. Everything the
project measured itself comes from a file in this repository, named next to the number.

**Where the numbers come from.** Three kinds, kept apart on purpose:

| Kind | Marked as | Example |
|---|---|---|
| Measured by us | file path | vision 499 ms per photo on CPU (`strawberry-vision/runs/benchmark.md`) |
| Price from a provider | URL, checked 2026-11-10 | Groq gpt-oss-120b $0.15 / $0.60 per 1M tokens |
| Our assumption or inference | **[assumption]** / **[inference]** | 4 photos per grower per day |

Currencies are kept as each provider prints them (USD or EUR); no exchange rate is applied.

---

## 1. Summary

| | Pilot (±50 growers, ±200 photos/day) | Medium (±1,000 growers) | Large (±10,000 growers) |
|---|---|---|---|
| **Hosting** | 1 CPU VM, 8 vCPU / 16 GB | 2 CPU VMs (one per role, each a fallback for the other) | Vision on 1 GPU (or 4 CPU VMs after a benchmark), 2 CPU VMs for RAG/app/weather |
| **LLM** | Cached advice for photos (no LLM call per photo); typed questions on Groq gpt-oss-120b, pay-as-you-go | Same, judge on Groq gpt-oss-20b | Same; an API stays cheaper than a 24/7 self-hosted GPU |
| **Address and uptime** | Own domain + named Cloudflare Tunnel (free) + UptimeRobot Free | Same | Same, plus a paid 1-minute monitor |
| **Monthly cost (approx.)** | **≈ €169 + $3** (VM + Open-Meteo + domain/LLM); ≈ €70 + $3 if non-commercial | **≈ €239 + $21–61** | **≈ €529 + $199–397** (CPU vision) or **≈ €249 + $630–973** (GPU vision) |
| **Biggest blocker** | Licences (§7): UC IPM text, CC BY-NC photos, Open-Meteo terms | Same + quota-free LLM provider contract | Same + a vision benchmark on the target hardware |

Details and alternatives per size are in §5; how each line was computed is in §3–§4.

**Before any of this is used commercially** the licence questions in §7 must be answered. A non-commercial,
educational pilot (for example run by the university with JH's growers as volunteers) is possible today on free tiers;
a commercial one is not.

---

## 2. What the system needs per request (measured)

The system has four services. Today they run on a shared university server
(`docs/HARDWARE.md`: AMD EPYC 8124P, 16 cores / 32 threads, 377 GiB RAM, 2× RTX 6000 Ada 48 GB, shared with other users).

| Service | Port | Memory in use (RSS) | Source |
|---|---|---|---|
| Vision (`sv serve`, BioCLIP 2 ViT-L/14, 304 M parameters, 1.22 GB weights) | 8030 | 2.32 GB | `ps -o rss` on the live process, 2026-11-10 ±02:10 CST; weights: `docs/HARDWARE.md` |
| RAG API (FastAPI, ChromaDB, bge-base embedder, bge-reranker-base) | 8010 | 1.85 GB | same `ps` reading |
| Weather risk (FastAPI + SQLite, 15 MB database) | 8050 | 0.18 GB | same `ps` reading; `du -sh strawberry-weather/data/weather.sqlite` |
| App site (static Flutter web + 3 API routes) | 8040 | 0.03 GB | same `ps` reading |
| **Total without a local LLM** | | **≈ 4.4 GB** | sum of the four rows |

A local LLM (our own Ollama with `qwen2.5:7b` and `qwen2.5:14b`) currently runs on the shared GPUs; it is not
counted above.

### 2.1 Photo path

| Step | Measured | Source |
|---|---|---|
| Vision on CPU (16 threads, after warm-up, 30 photos) | 499.4 ms/photo | `strawberry-vision/runs/benchmark.md` (K2 row) |
| Vision on one GPU | 24.5 ms/photo | same file |
| Whole `/analyze` call with cached advice | 0.5–0.7 s (E1 0.6 s, E3–E6 0.5–0.7 s) | `strawberry-rag/reports/e2e_2026-11-10.md` |
| Demo photos D1–D10 | 0.5–1.9 s | `strawberry-rag/reports/demo_2026-11-10.md` |
| Blurred or truncated photo (worst case) | 61.0 s (E12b, D11) | same two reports; a known slow path, not a normal answer |

**The photo path needs no LLM call per photo.** Advice for each of the 16 advised pest labels is generated once,
claim-checked, and cached until the knowledge base, model or prompt changes (`strawberry-rag/config.yaml`
`advisor.cache_dir` and its comment). In tonight's acceptance run every photo answer came from that cache
(`(cached)` in the LLM column of `strawberry-rag/reports/e2e_2026-11-10.md`). Regenerating the cache means 16
generations plus their claim checks per new version; with a local `qwen2.5:14b` that took a median of 14.6 s per
label (110 uncached diagnosis records in `strawberry-rag/data/logs/requests.jsonl`, computed 2026-11-10). At API
prices (§4) this is a few cents per version **[inference: 16 labels × (generation + claim check) at ≈ 10k tokens per label]**.

### 2.2 Typed-question path

The grower app is **photo-only** today (`CLAUDE.md`, `app/`), so typed questions come only from the RAG test page and
MCP tools. They matter if a question box is added to the app later; this proposal prices them so the decision can be
made.

| Quantity | Value | Source |
|---|---|---|
| Tokens per question (Groq, total) | ≈ 1,700–2,600 | `strawberry-rag/EXECUTION_LOG.md` line 35 (measured on 2 requests) |
| Tokens Groq reported as "requested" per question | 2,169–2,421 (4 requests) | `strawberry-rag/logs/prompt6_groq_2026-10-25.log` lines 7–22 (HTTP 429 messages) |
| Visible answer length (summary + steps) | median ≈ 280–310 tokens, max ≈ 570 | computed 2026-11-10 from `strawberry-rag/reports/answer_eval_p5groq_r{1,2}_dev_1025.json` (characters ÷ 4, a rule of thumb) |
| LLM latency, Groq gpt-oss-120b (uncached questions) | median 1.3 s, p90 1.9 s (n = 203) | `strawberry-rag/data/logs/requests.jsonl`, computed 2026-11-10 |
| LLM latency, OpenRouter free nemotron-3.5-super-vl | median 2.9 s, p90 12.8 s (n = 24) | same file |
| LLM latency, local qwen2.5:7b | median 2.9 s, p90 9.2 s (n = 632) | same file |
| LLM latency, local qwen2.5:14b | median 3.7 s, p90 5.5 s (n = 130) | same file |
| Whole question, end to end (retrieval + rerank + LLM + checks) | 16.2–18.0 s (E7, E8; OpenRouter free model) | `strawberry-rag/reports/e2e_2026-11-10.md` |
| Reranker on CPU | ≈ 1–3 s per query | `strawberry-rag/config.yaml` (comment at `advisor.reranker`) |

Note: `requests.jsonl` mixes evaluation runs with real use (PLAN #6 is still open); the latencies above are therefore
mostly from evaluation runs, which is fine for a speed estimate but not for usage counts.

**Costing assumption [assumption]:** one question = **2,000 input + 600 output tokens** (the top of the measured
1.7–2.6k range, with room for the model's short reasoning). Answers that give a pesticide or dose are also checked by a
second LLM call (`verify_claims: diagnosis` in `strawberry-rag/config.yaml`); the upper bound below assumes every
question needs that check, which doubles the cost.

### 2.3 Answer quality we measured per LLM

Judge for all rows: local `qwen2.5:14b`. "Fully supported" = share of advice steps the judge found fully backed by the
cited UC IPM passage.

| Writer | In-scope answered (dev, 28) | Steps fully supported | Source |
|---|---|---|---|
| local `qwen2.5:7b` (3 runs) | 24 | 76.2% (75.0–77.3) | `strawberry-rag/reports/answer_eval_variance_llm_q7_dev.md`; `strawberry-rag/README.md` table "Which LLM writes the answers" |
| local `qwen2.5:14b` (3 runs) | 28 | 71.6% (70.1–72.5) | `strawberry-rag/reports/answer_eval_variance_llm_q14_dev.md` |
| Groq `gpt-oss-120b` (3 runs on 2 days) | 27 | 66.4%; 70.8%; 67.8% | `strawberry-rag/reports/answer_eval_llm_groq_r1_dev.md`, `answer_eval_p5groq_r1_dev_1025.md`, `answer_eval_p5groq_r2_dev_1025.md` |
| local `qwen2.5:7b`, held-out set (3 runs) | 14 of 15 in every run (the 15th is the whitefly question, now off-list and declined on purpose, `strawberry-rag/README.md` "Answers"); out of scope declined 8/8 | 76.5% (71.4–81.6) | `strawberry-rag/reports/answer_eval_variance_t2_heldout.md` |
| OpenAI, Anthropic, Google, paid Gemma | **not evaluated** | — | run `kb eval-answers` on the dev set before choosing one |

Re-checked on 2026-11-10: three new dev runs of the live prompt (`.5`) with the local `qwen2.5:7b` gave 79.3%, 73.9% and
77.3% fully supported steps (mean 76.8%; 24/23/24 of 28 in scope answered, 10/10 out of scope declined). A stricter
prompt variant (`.7`) scored lower and was rejected (`strawberry-rag/reports/faithfulness_experiment_2026-11-10.md`).

Retrieval does not depend on the LLM: the right pest is in the top 5 passages for 100% of dev questions and 95.5% of
held-out questions (`strawberry-rag/README.md`, "Results"; held-out #1, 22 in-scope questions).

Photo path quality (production vision model K2 + gates + cached advice), on 206 public photos of pests on real
strawberry plants: **85% correct advice, 10% referred to an expert, 3% "no pest seen", 2% (4 photos) wrong advice**;
on 250 photos of pests the system does not cover: 17% wrong advice
(`strawberry-rag/reports/photo_eval_final_k2_2026-10-25.md`).
Re-checked on 2026-11-10: the 649-photo run was repeated after the overnight fixes and gave identical counts
(`strawberry-rag/reports/photo_eval_overnight_2026-11-10_2026-11-10.md`). The live model re-evaluated through the live inference path gives
the same labels as published (test accuracy 0.971, test_context 0.874;
`strawberry-vision/runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/report.md`). On the
40 clean JH pest photos (UC IPM library pictures, not field photos) it labelled 30, found the right pest in 29 and gave
1 wrong pest; on all 159 clean JH photos, including diseases and stress, it gave 2 wrong pest advices
(`strawberry-vision/reports/jh_field_eval_2026-11-10.md`).

---

## 3. Usage assumptions per size

| | Pilot | Medium | Large | Source |
|---|---|---|---|---|
| Growers | 50 | 1,000 | 10,000 | `docs/PLAN.md` #20 |
| Photos per day | 200 | 4,000 | 40,000 | pilot from PLAN #20; others **[assumption]**: same 4 photos per grower per day |
| Busy hours per day | 10 | 10 | 10 | **[assumption]** daylight field work |
| Peak photo rate (3× the average over 10 h) | 0.02/s | 0.33/s | 3.3/s | **[assumption]** peak factor 3 |
| Typed questions per day (only if a question box is added) | 50 | 1,000 | 10,000 | **[assumption]** 1 per grower per day |
| Typed questions per month (30 days) | 1,500 | 30,000 | 300,000 | derived |
| LLM tokens per month (in / out) | 3.0 M / 0.9 M | 60 M / 18 M | 600 M / 180 M | derived from §2.2 assumption |

---

## 4. Options and prices (checked 2026-11-10)

### 4.1 LLM: hosted APIs

Prices per 1M tokens as listed. Monthly cost = questions per month × (2,000 × input price + 600 × output price) /
1,000,000, using §3. The "with claim check" upper bound is twice the number shown.

| Provider / model | Input | Output | Per 1,000 questions | Pilot / month | Medium / month | Large / month | Price source |
|---|---|---|---|---|---|---|---|
| Groq `openai/gpt-oss-120b` (**in use today, free tier**) | $0.15 | $0.60 | $0.66 | $0.99 | $19.80 | $198.00 | https://console.groq.com/docs/model/openai/gpt-oss-120b |
| Groq `openai/gpt-oss-20b` (in use as fallback and cloud judge) | $0.075 | $0.30 | $0.33 | $0.49 | $9.90 | $99.00 | https://console.groq.com/docs/model/openai/gpt-oss-20b |
| OpenRouter `google/gemma-4-31b-it` (paid variant of today's free first choice) | $0.20 | $0.40 | $0.68 | $1.01 | $20.26 | $202.56 | https://openrouter.ai/api/v1/models (`pricing`); +5.5% credit fee, https://openrouter.ai/pricing |
| OpenRouter `openai/gpt-oss-120b` | $0.15 | $0.60 | $0.70 | $1.04 | $20.89 | $208.89 | same two URLs (fee included) |
| OpenAI `gpt-5-nano` | $0.05 | $0.40 | $0.34 | $0.51 | $10.20 | $102.00 | https://platform.openai.com/docs/pricing |
| OpenAI `gpt-6-luna` (short context) | $0.10 | $0.50 | $0.50 | $0.75 | $15.00 | $150.00 | same |
| OpenAI `gpt-5-mini` | $0.25 | $2.00 | $1.70 | $2.55 | $51.00 | $510.00 | same |
| Anthropic Claude Haiku 5.5 (prompts ≤ 100k tokens) | $0.10 | $0.50 | $0.50 | $0.75 | $15.00 | $150.00 | https://platform.claude.com/docs/en/about-claude/pricing |
| Anthropic Claude Sonnet 5 | $2 | $10 | $10.00 | $15.00 | $300.00 | $3,000.00 | same |
| Google `gemini-2.5-flash-lite` | $0.10 | $0.40 | $0.44 | $0.66 | $13.20 | $132.00 | https://ai.google.dev/gemini-api/docs/pricing |
| Google `gemini-3.8-flash` (until 31 Dec 2026) | $0.75 | $3.75 | $3.75 | $5.62 | $112.50 | $1,125.00 | same (price doubles on 1 Jan 2027: $1.50 / $7.50) |

Notes from the same pages:
- **Free tiers.** OpenRouter `:free` models: 20 requests/min and **50 requests/day** (1,000/day after $10 of credits
  bought) (https://openrouter.ai/docs/api-reference/limits). Groq's rate-limit table lists 30 requests/min, 1K
  requests/day, 8K tokens/min and 200K tokens/day for both gpt-oss models (https://console.groq.com/docs/rate-limits);
  the page's wording about which plan these belong to is contradictory, so the exact free-tier limits are not
  confirmed. At ±2.6k tokens per question, 200K tokens/day is about 80–120 questions per model per day
  (`strawberry-rag/EXECUTION_LOG.md` line 35, `docs/PLAN.md` #7): enough for a pilot's typed questions, not more.
- **Data use.** Google's free tier states "Content used to improve our products"; the paid tier states it is not
  (https://ai.google.dev/gemini-api/docs/pricing). Grower questions should not go to a free tier with that term.
- **Batch discounts** (50% at Groq, OpenAI, Anthropic, Google) do not fit interactive answers, but do fit regenerating
  the advice cache (https://console.groq.com/docs/batch and the pricing pages above).
- **Model churn.** Groq's Llama models are now listed as "ContactSales" (enterprise only), and Gemini 3.8 Flash's price
  doubles in January 2027 (pages above). The provider chain in `strawberry-rag/config.yaml` already falls back between
  providers; keep at least two in production.

### 4.2 LLM: self-hosted open model

Today's local writer (`qwen2.5:7b`) has the best measured supported-steps rate (§2.3) and costs nothing on the
university server. In production it needs a rented GPU, 24 hours a day:

| GPU (on demand) | Price as listed | Per month (730 h) | Source |
|---|---|---|---|
| RunPod L4 24 GB | $0.59/h | ≈ $431 | https://www.runpod.io/pricing (Community vs Secure Cloud not stated for this price) |
| RunPod RTX A5000 24 GB | $0.27/h | ≈ $197 | same |
| Google Cloud g2-standard-4 (1× L4, 4 vCPU, 16 GiB) | $0.7068/h | ≈ $516 | https://cloud.google.com/products/compute/pricing/accelerator-optimized (region not stated, likely us-central1) |
| Hugging Face Inference Endpoint, 1× L4 | $0.80/h | $576 (HF's own monthly figure, i.e. 720 h; ≈ $584 at 730 h) | https://huggingface.co/pricing |
| Lambda A10 24 GB | $1.29/h | ≈ $942 | https://lambda.ai/pricing (prices "take effect November 16, 2026") |

**Capacity [inference].** Our 7B answered a question in a median 2.9 s on an RTX 6000 Ada (§2.2), one question at a
time through Ollama. That is ≈ 0.34 questions/s, ≈ 12,000 per 10-hour day, which covers the large size on average but
not its peaks; an L4 is slower than an RTX 6000 Ada, and a batching server (for example vLLM) would be needed. Not
measured.

**Break-even.** Even at the large size, Groq gpt-oss-120b costs ≈ $198/month (≈ $396 with every answer
claim-checked), below the cheapest always-on L4 (≈ $431). A self-hosted model only pays off at well above 300,000
questions a month, or if JH needs the data to stay on its own machines.

### 4.3 Vision serving: CPU vs GPU

| | CPU | GPU |
|---|---|---|
| Speed (measured) | 499 ms/photo with 16 threads (`strawberry-vision/runs/benchmark.md`) | 24.5 ms/photo (same file) |
| Photos/s per machine | ≈ 2 with 16 threads (measured value inverted); ≈ 1 on an 8-vCPU VM **[inference, not measured]** | ≈ 40 (measured value inverted, one photo at a time) |
| Pilot (0.02/s peak) | 1 VM, shared with the other services | not needed |
| Medium (0.33/s peak) | 1 VM | not needed |
| Large (3.3/s peak) | ≈ 4 VMs of 8 vCPU **[inference]** | 1 GPU |

Run `sv benchmark` on the chosen VM before sizing the large deployment; CPU throughput on a rented VM is the least
certain number in this proposal.

### 4.4 Hosting, address and uptime

Today: quick Cloudflare tunnels whose URL changes on every restart, no auto-start after a reboot
(`docs/PLAN.md` #22; the container restarted on 5 Nov and only weather came back, `.overnight/COMMON.md`).

| Item | Option | Price as listed | Source |
|---|---|---|---|
| CPU VM 4 vCPU / 8 GB | Hetzner CPX32 | €35.99/month excl. VAT (EU); €49.49 Singapore | https://www.hetzner.com/cloud/regular-performance/ |
| CPU VM 8 vCPU / 16 GB | Hetzner CPX42 | €69.99/month excl. VAT (EU); €93.99 Singapore | same (some plans marked "currently unavailable") |
| CPU VM 4 vCPU / 8 GiB | DigitalOcean Basic | $48/month | https://www.digitalocean.com/pricing/droplets |
| CPU VM 8 vCPU / 16 GiB | DigitalOcean Basic | $96/month | same |
| Managed container, 8 vCPU / 32 GB | Hugging Face Space "CPU Upgrade" | $0.03/h, $22/month | https://huggingface.co/pricing (the RAG block's `Dockerfile` is written for this, "Option B" in `strawberry-rag/docs/DEPLOY.md`) |
| Free container, 2 vCPU / 16 GB | Hugging Face Space "CPU Basic" | free | same |
| Stable address | Named Cloudflare Tunnel on our own domain | Tunnel "available on all plans"; Free plan $0/month | https://developers.cloudflare.com/tunnel/ ; https://www.cloudflare.com/plans/ |
| Domain (.com) | Porkbun | 11.81 per year (currency not printed; USD inferred) | https://api.porkbun.com/api/json/v3/pricing/get |
| Uptime monitor | UptimeRobot Free: 50 monitors, 5-minute checks | €0 | https://uptimerobot.com/pricing/ |
| Uptime monitor | UptimeRobot Solo: 60-second checks | from €10/month | same |

The 8 vCPU / 16 GB size is chosen because the four services use ≈ 4.4 GB (§2) and the reranker and vision model both
want several CPU cores per request. A 4 vCPU / 8 GB VM would fit in memory but leave little headroom. A free Space
(2 vCPU) would run vision at several seconds per photo **[inference]**.

Growers are in California. Hetzner's listed EU and Singapore prices add network distance; check the US locations of
whichever provider is chosen (US prices were not collected tonight).

### 4.5 Weather data

The weather block uses Open-Meteo: forecasts for 58 counties and daily history since 2001 for 8 strawberry counties
(`strawberry-weather/README.md`).

| Plan | Price as listed | Calls | Source |
|---|---|---|---|
| Free | €0; **non-commercial use only** | 10,000/day, 300,000/month | https://open-meteo.com/en/pricing ; https://open-meteo.com/en/terms |
| API Standard | €29/month or €319/year | 1M/month; **excludes the Historical, Climate and Ensemble APIs** | same page (prices from its embedded Stripe table) |
| API Professional | €99/month or €1,099/year | 5M/month, includes Historical | same |

The service caches weather per county, so calls grow with counties and days, not with growers. Because it reads
historical data, a commercial deployment needs **Professional (€99/month)** at every size **[inference from the plan
table]**. Data licence: CC BY 4.0, attribution required (same page); the block already shows it in every answer
(`data_source` in `strawberry-rag/reports/e2e_2026-11-10.md`, E1).

---

## 5. Recommendation per size

### 5.1 Pilot: ±50 growers, ±200 photos a day

**Setup.** One 8 vCPU / 16 GB VM runs all four services (vision on CPU). One domain with a named Cloudflare Tunnel
gives stable URLs for the app and the API. UptimeRobot Free checks `/health` of each service every 5 minutes;
`systemd` (available on our own VM, unlike the shared server) restarts services after a reboot.

**LLM.** Photo advice from the cache, as today. Typed questions (if enabled): Groq `gpt-oss-120b` pay-as-you-go,
OpenRouter paid Gemma as the fallback, claim check on Groq `gpt-oss-20b`. The local Ollama is dropped (no GPU).

| Line | Monthly |
|---|---|
| VM: Hetzner CPX42 (or DigitalOcean 8 vCPU / 16 GiB, $96) | €69.99 |
| Domain (11.81 / 12) | ≈ $1 |
| Cloudflare Tunnel, UptimeRobot Free | €0 |
| LLM for typed questions (§4.1; up to 2× with claim check) | ≈ $1–2 |
| Advice cache regeneration | a few cents per version **[inference]** |
| Open-Meteo Professional (commercial only; €0 for a non-commercial pilot) | €99 |
| **Total** | **≈ €169 + $3** (commercial) · **≈ €70 + $3** (non-commercial) |

**Latency.** Photo answers ≈ 0.5–1 s on the server side, as measured (§2.1); the rented VM may be slower than our
16-thread server **[inference]**. Typed questions ≈ 16–18 s end to end today (§2.2); with Groq first instead of
OpenRouter free the LLM part drops to a median of 1.3 s.

**Quality.** As measured in §2.3: 85% correct / 10% referred / 2% wrong on real strawberry photos.

**Risks.** Single VM = single point of failure (restore from a snapshot; RAG and vision are stateless apart from the
logs). Licences (§7). The free OpenRouter quota (50/day) is shared with the demo today; pay-as-you-go removes that
limit for a few dollars.

### 5.2 Medium: ±1,000 growers

**Setup.** Two 8 vCPU / 16 GB VMs: VM 1 runs vision; VM 2 runs RAG, app site and weather. Each can run the other's
services if one fails (both have all four installed). Same domain and tunnel; UptimeRobot Free is still enough.

**LLM.** As the pilot. The free tiers are no longer enough (1,000 questions × ≈ 2.6k tokens ≈ 2.6M tokens/day, far
above Groq's listed 200K tokens/day), so a paid account is required. Before choosing a cheaper model (OpenAI
gpt-5-nano, Claude Haiku 5.5, Gemini 2.5 Flash-Lite), run `kb eval-answers` and `kb judge-answers` on the dev set and
keep it only if its supported-steps rate is not below today's.

| Line | Monthly |
|---|---|
| 2 VMs: 2× Hetzner CPX42 (or 2× DigitalOcean $96) | €139.98 |
| Domain, tunnel, monitor | ≈ $1 |
| LLM: Groq gpt-oss-120b (≈ $39.60 if every answer is claim-checked) + headroom for the fallback | ≈ $20–60 |
| Open-Meteo Professional | €99 |
| **Total** | **≈ €239 + $21–61** |

**Risks.** LLM provider outage or price change (keep two providers configured; the router already falls back). The
rate limit can be dodged with a forged header today (PLAN #4): fix before opening to 1,000 growers, or the LLM bill
can be inflated by one user. Usage numbers still mix test traffic with real use (PLAN #6): fix before billing anyone.

### 5.3 Large: ±10,000 growers

**Setup.** Vision: either one GPU machine (24.5 ms/photo measured; ≈ $431–576/month, §4.2) or ≈ 4 CPU VMs behind a
load balancer (≈ €280/month **[inference]**). Choose after `sv benchmark` on the candidate VM: if one 8-vCPU VM does
at least 1 photo/s, CPU is cheaper; otherwise GPU. RAG and app: 2 CPU VMs behind the Cloudflare tunnel (several
uvicorn workers each, because the reranker takes ≈ 1–3 s of CPU per question). Weather: one VM is enough (its load
does not grow with growers).

**LLM.** API, not self-hosted: ≈ $198/month for gpt-oss-120b on Groq (≈ $396 with full claim check) is below one
always-on L4 (§4.2). Ask Groq (or the chosen provider) for a committed-use contract and documented limits.

| Line | Monthly |
|---|---|
| Vision: 4× Hetzner CPX42 (CPU) **or** 1 GPU (RunPod L4 ≈ $431, Google Cloud L4 ≈ $516, HF endpoint L4 $576) | ≈ €280 **or** ≈ $431–576 |
| RAG + app + weather: 2× Hetzner CPX42 | €139.98 |
| LLM: Groq gpt-oss-120b, up to full claim check | ≈ $198–396 |
| Open-Meteo Professional | €99 |
| UptimeRobot Solo (60-second checks), domain | ≈ €10 + $1 |
| **Total** | **≈ €529 + $199–397** (CPU vision) · **≈ €249 + $630–973** (GPU vision) |

**Risks.** Peak load during an outbreak (many growers photograph the same pest the same week): the advice cache makes
the photo path cheap, but vision throughput is the limit. A multi-region or multi-provider setup and a support
process (who answers when advice is wrong?) are needed at this size; neither exists today. Licences must be solved
before this size is even planned.

---

## 6. Quality and safety at every size

These do not change with the size, and the proposal does not lower them to save money:

- The LLM never sees the photo and never chooses a product; products and risk levels are passed through by code
  (`docs/GOALS.md`, MVP; `Project Documents/Summary/02_sistem_dan_status_live.md`).
- Every advice step must cite a UC IPM passage; steps without a valid citation or with numbers not in the source are
  dropped, and a judge LLM marks the rest supported / partial / unsupported (`strawberry-rag/README.md`, "How it works").
  If a cheaper writer or judge is chosen, rerun the answer evaluation first.
- Photo answers below τ, or unfamiliar to the model, go to an expert (`strawberry-vision/README.md`, "Abstention").
  τ = 0.1981 today (`strawberry-rag/config.yaml`); JH has not yet said how costly a wrong answer is
  (`docs/JH_REQUESTS.md`, message c).
  τ was not changed on 2026-11-10: on the JH photos no τ between 0 and 0.5 changes any answer, and a model retrained on
  the grown data was not promotable (`strawberry-vision/reports/jh_field_eval_2026-11-10.md`,
  `strawberry-vision/reports/retrain_exp_2026-11-10.md`).

---

## 7. Licensing: what blocks commercial use

| Item | Fact | Source | What production needs |
|---|---|---|---|
| Training photos | 69% of the production model's training images are CC BY-NC (non-commercial). The current manifest, which grew after the 24 Oct freeze, has 9,002 of 12,652 training images (71.2%) under CC BY-NC; 1,923 (15.2%) are CC0 or CC BY; 1,727 are Kaggle disease photos (Afzaal et al. 2021) marked not commercially usable | `strawberry-vision/README.md` line 207; `strawberry-vision/data/manifest.csv` (`split`, `license` columns, counted 2026-11-10); `strawberry-vision/README.md` line 72 | Retrain with `sv train --commercial-only` plus JH's own photos, then re-evaluate (accuracy will likely drop: only 15% of training images remain **[inference]**) |
| Vision backbone | BioCLIP 2 is MIT-licensed, but was pretrained on TreeOfLife-200M, which has mixed image licences | `strawberry-vision/README.md` line 208 | Legal review of using the weights commercially |
| Knowledge base text | UC IPM allows reproduction "for educational purposes"; storing in a retrieval system otherwise needs "the University of California's prior written agreement"; "Distribution for commercial purposes is prohibited". UC IPM photos may not be used in software without written consent | https://ipm.ucanr.edu/GENERAL/copyright.html (checked 2026-11-10; page marked archived, "© 1995-2019"); `strawberry-rag/README.md` lines 193–202 | Written permission from UC IPM (request through JH, `docs/JH_REQUESTS.md` message d), or JH's own agronomic content |
| Weather data | Free API "only for non-commercial purposes"; data CC BY 4.0 | https://open-meteo.com/en/terms ; https://open-meteo.com/en/pricing | Paid plan (§4.5), keep the attribution |
| JH photos | 207 images received 6 Nov: 69 from the UC IPM photo library (file codes and watermark; including all 48 insect-pest photos), 80 other web images (some Bugwood, EPPO), about 20 phone photos that are probably JH's own, and 38 product labels **[provenance inferred from file names and watermarks]**. Permission to train on or publish any of them is not yet given | `strawberry-vision/docs/JH_PHOTOS.md` ("What JH sent", "Where the photos come from", "Usage and licensing") | Evaluation-only use of the third-party photos; written permission for JH's own photos (`docs/JH_REQUESTS.md`, message d) |
| JH products | Only label-verified, agronomist-reviewed entries are shown; the table is still empty | `strawberry-rag/docs/JH_CATALOG.md` lines 7–9 | JH review (`docs/JH_REQUESTS.md`, message b) |
| LLM providers | Free tiers may use inputs to improve products (stated by Google) | https://ai.google.dev/gemini-api/docs/pricing | Paid tiers with a no-training term |

---

## 8. What to do before choosing

1. Get JH's answers on licences and the cost of errors (`docs/JH_REQUESTS.md`, messages c and d).
2. Evaluate any candidate LLM with `kb eval-answers` + `kb judge-answers` on the dev set, then the held-out set.
3. Run `sv benchmark` on the candidate VM (CPU throughput is not measured off our server).
4. Fix PLAN #4 (rate limit) and #6 (usage counts) before more than a pilot.
5. Re-check every price in this document on the day of the decision.
