# Integration contracts (workflow Phase B → C)

This project is column 2, **Recommend a solution**. This page fixes what it expects from the other columns and what it returns, so each team can build against it now.

The machine-readable versions are in [`contracts/`](../contracts/): JSON Schemas for the vision and risk responses and the `/analyze` response, `openapi.json`, and a recorded real response. `tests/test_contracts.py` keeps them in step with the code. How to combine the repositories is in [`TEAM_MERGE.md`](TEAM_MERGE.md).

```
column 1 (../strawberry-vision)   column 2 (this project)                    column 3 (weather team)
POST {vision_url}  ──label──►  POST /analyze ── advice (RAG + LLM) ──◄── GET {risk_url}
                                    │
                                    ├─► answer to grower (UI team): message + advice + risk + expert
                                    └─► diagnosis log ──► GET /diagnoses (dashboard)
MCP: <public URL>/mcp/ (HTTP, API key) or python -m kb.mcp_server (stdio) → search_knowledge, ask_advisor,
     diagnose, list_labels, recent_diagnoses
```

Plug the partner services in through `config.yaml → integration.vision_url / risk_url`, or the `KB_VISION_URL` / `KB_RISK_URL` environment variables. Vision has been connected since 2026-10-24. Risk has been connected since 2026-11-01 (`../strawberry-weather`, `http://127.0.0.1:8050/risk`). `/analyze` also accepts a `label` directly.

`scripts/mock_partners.py` implements both partner contracts with fake values (`"mock": true`), so the full flow can be tested before the real services exist.

## 1. Vision service (`../strawberry-vision`, connected 2026-10-24; BioCLIP 2 model since 2026-10-25)

Implemented by the `strawberry-vision` block, the user's own, kept as a separate block. It runs locally at `http://127.0.0.1:8030/vision` (`scripts/start_vision.sh` + watchdog there), and `config.yaml → integration.vision_url` points at it. A partner model can replace it by implementing the same contract.

`POST {vision_url}` with multipart field `photo` returns, for example (a real recording from the production model is in `contracts/examples/vision_response_bioclip2_k2_spider_mite_photo.json`; the K3 one is `vision_response_bioclip2_spider_mite_photo.json`; the earlier ConvNeXt one is `vision_response_caterpillar_photo.json`):

```json
{"label": "strawberry_spider_mite", "confidence": 0.9736, "image_ok": true, "reason": null,
 "plant_part": null, "model_version": "bioclip2:20261025-004148_bioclip2_k2_bioclip_ft_large",
 "abstain": false, "threshold": 0.1981, "familiarity": 0.9286,
 "target_type": "pest_observed",
 "note": "AI prediction of the invertebrate most likely visible in the photo, not an expert-confirmed diagnosis. …",
 "top3": [{"label": "strawberry_spider_mite", "confidence": 0.9736}, …],
 "group": {"name": "small_sap_feeders", "confidence": 0.9805, "members": ["strawberry_spider_mite", …]}}
```

| Field | Rule |
|---|---|
| `label` | A key of `labels.yaml`. Unknown labels get `unknown_label` + expert referral. `strawberry_not_invertebrate` (disease-like photo) also gets `unknown_label`, with an "outside invertebrate pests" message |
| `confidence` | Temperature-calibrated, 0–1. Below `advisor.diagnosis_min_confidence` (**0.1981** = the vision model's validation threshold τ since 2026-10-25, BioCLIP 2 run K2; a test in `strawberry-vision` fails if they differ) the grower is sent to an expert. The current model is very accurate, so τ is low; unfamiliar photos are caught by the next row instead |
| `image_ok` | `false` = the photo is unreadable, too small or too blurry; `reason` is shown to the grower and no advice is given |
| healthy plants | `label: "strawberry_healthy"`. Health is not verified, so the message says so |
| `strawberry_other_invertebrate` | An invertebrate that is not a supported pest (often a beneficial). Also gets `unknown_label`, with its own message from `labels.yaml` (`message:`): "… may be a beneficial … do not spray on the basis of this photo" |
| `strawberry_whiteflies` | Whiteflies are not on the 21-pest list (decision D1, 2026-10-24). The vision model keeps the class so whitefly photos are not called aphids or thrips; this block answers `unknown_label` with "not one of the strawberry pests this system covers … ask an expert" (`message:` in `labels.yaml`) |
| `unfamiliar`, `familiarity` | The vision model's familiarity gate (2026-10-25): the photo is unlike every training photo (kNN similarity below a validation-chosen threshold), so even a confident label isn't trusted. This block answers `low_confidence` with "this photo does not look like the photos our model learned from … ask an expert"; no advice, no risk call |
| `quality_warning` | Present when the photo is soft but the model is confident; very blurry, or soft and unsure, photos get `image_ok: false` instead |
| `target_type`, `note` | What the label claims. `pest_observed` = the organism is probably visible; the cause of damage is not assessed. Never present it as a diagnosis |
| `abstain`, `top3`, `group`, `threshold` | Extra fields; this block uses `unfamiliar` (above) and its own threshold check. A UI can show "a caterpillar, most likely X or Y" from `group` |

**Messages built by code, not by the LLM:**
- `answered` diagnoses start with "Possible X: an AI photo prediction, not a confirmed diagnosis."
- The LLM prompt forbids writing that a pest was identified or confirmed.
- Display names in `labels.yaml` name the organism ("Lygus bugs"), never a confirmed cause of damage.

## 2. Risk service (`../strawberry-weather`, connected 2026-11-01)

Implemented by the `strawberry-weather` block (Open-Meteo weather + UC IPM rules, no ML; its own page, API and MCP on port 8050, see its README). Pests whose UC IPM pages give no weather condition (garden symphylans, loopers, wireworms) answer `risk_status: "no_rule"` with a `message` and no `level`; this block shows the message. The service never sends a top-level `status`, so `integration.py`'s `"status": "ok"` stays.

`GET {risk_url}?county=Ventura&pest_group=spider_mites&date=2026-11-02`. It must return:

```json
{"county": "Ventura", "pest_group": "spider_mites", "date": "2026-11-02",
 "level": "high", "reason": "hot, dry, dusty week; 5-day max 31°C",
 "rule_source": "UC IPM: damage most severe in hot, dusty conditions", "data_source": "CIMIS station 152"}
```

- `pest_group` values are the knowledge base's (`python -m kb stats`, or `GET /labels`).
- `level` is `low | medium | high`; `reason` is a short human sentence.
- `risk_status`: `rated` (a level is given), `no_rule` or `no_data` (no level; `message` and `reason` say why).
- Errors or timeouts are fine: the grower sees "Regional risk is unavailable right now", and the advice is still given.
- Useful UC IPM conditions already in the knowledge base (cite them as `rule_source`):

| pest_group | Condition from UC IPM text |
|---|---|
| `spider_mites` | "Damage is usually most severe in hot, dusty conditions and on water-stressed plants." |
| `lygus_bugs` | Degree-days, lower threshold 54°F. First spray at 252 DD after the first adult; second period at 799 DD after the first nymphs in weeds |
| `aphids` | "…increase to damaging levels when spring temperatures are moderate and humidity is high." |
| `snails_and_slugs` | Sensitive to dryness; most active in fall and spring |
| `thrips` | Migrate into strawberries when weeds dry up in spring; severe bronzing linked to hot temperatures May–July |

## 3. What this project returns (UI and dashboard teams consume)

`POST /app-api/analyze` (no key; the grower app `../app` uses it through its own site, which forwards only this, `/health` and `/demo/*`): multipart `photo` (required) + optional `county` (at most 60 characters), the same response as below. Rate-limited per client like every endpoint (see "Access" below); `KB_APP_PUBLIC=0` puts it back behind the key.

`POST /analyze` (header `X-API-Key`), multipart fields `county` (at most 60 characters), plus either `photo` or `label` + `confidence`. Since 2026-11-10 `confidence` is **required** with a `label` and must be a number from 0 to 1 (before, a missing value meant 100% sure and `nan` crashed the request).

**Input errors** (2026-11-10): a bad field gets HTTP 422 with a `detail` message (missing/out-of-range/`nan` confidence, county over 60 characters, `/ask` question outside 3–500 characters or an unknown `pest_group`); a photo over 10 MB gets 413 (checked from `Content-Length` before the body is read, and again while reading at most 10 MB + 1 byte); on `/analyze` an upload declared as something other than `image/*` or `application/octet-stream` gets 415. A file declared as an image that is not one still goes to the vision service, which answers `retake_photo`. The MCP tools apply the same rules and return a tool error.

```json
{"request_id": "8157e2e53635", "received_at": "2026-10-23T13:17:17+00:00", "county": "Santa Barbara",
 "status": "answered",
 "message": "Thrips are small… Today's Thrips risk in Santa Barbara: MEDIUM — <reason>.",
 "diagnosis": {"label": "strawberry_thrips", "confidence": 0.88, "pest_group": "thrips",
               "display_name": "Thrips", "source": "vision_service"},
 "advice": {"status": "answered", "summary": "…",
            "steps": [{"category": "monitoring", "text": "…", "citations": ["S5"], "support": "supported"},
                      {"category": "cultural_control", "text": "…", "citations": ["S2"], "support": "partial",
                       "support_note": "source does not mention the timing"}],
            "confirm_in_field": "…", "warnings": [], "jh_products": [],
            "jh_products_note": "JH Biotech product recommendations are pending JH review.",
            "sources": [{"id": "S5", "url": "https://ipm.ucanr.edu/…", "section": "…", "updated": "2018-07"}]},
 "risk": {"status": "ok", "level": "medium", "reason": "…"},
 "talk_to_expert": {"recommended": false, "reason": "", "contact": "a licensed Pest Control Adviser (PCA)…"}}
```

`sources[].updated` is the page's date (`YYYY-MM`) or `""` when the page shows none; since 2026-11-10 it is never `null` (the spittlebug answer had sent `null`, against the schema).

**Show `message` first.** The `status` values are:

| status | What the UI should do |
|---|---|
| `answered` | Show steps grouped by category, `confirm_in_field`, warnings, sources, risk. Mark steps with `support: "partial"` ("check the source") and show `support_note` |
| `sources_only` | No checked answer: the LLM was unavailable (`reason: llm_unavailable`), or none of its steps passed the checks (`reason: invalid_llm_output`; since 2026-11-10 a surviving summary alone is never shown as an answer). Show the source excerpts, "try again later" and `talk_to_expert` |
| `retake_photo` / `photo_required` | Ask for a new photo |
| `healthy` | Reassure; suggest regular monitoring |
| `low_confidence` / `unknown_label` / `not_found` | Show `talk_to_expert` prominently |
| `vision_unavailable` / `vision_not_connected` | Offer to pick the pest by name, or contact an expert |

`GET /diagnoses?limit=50&county=Ventura` returns the diagnosis log (newest first) for the dashboard:
`request_id, at, county, status, label, pest_group, confidence, diagnosis_source, risk_level, risk_status, expert_recommended`.
Requests marked as test traffic (`via: "eval"`, below) are left out; add `include_eval=true` to see them. Each line also carries `via` (`api`, `mcp`, `eval`; lines written before 2026-11-10 have none and count as real use).

### Access, rate limit and client address (2026-11-10, PLAN #4 and #6)

- **API key.** `X-API-Key` is compared in constant time (`hmac.compare_digest`). Every endpoint except `GET /`, `/health`, `/labels`, `/demo/*` and `/app-api/*` needs it, `/diagnoses`, `/usage` and `/mcp/` included.
- **Who is "one client".** The rate limit (`KB_RATE_LIMIT`, 10 requests/minute) and the wrong-key lockout count per client. The client is the TCP peer address, except when the request carries **`X-Proxy-Secret: <KB_PROXY_SECRET>`**: then the API uses the **`cf-connecting-ip`** header as the client. `KB_PROXY_SECRET` is in both `strawberry-rag/.env` and `app/.env` (same value, never printed). The app's site (`app/server/site.py`) sends both headers on every forwarded request and never forwards a client-sent `X-Proxy-Secret`. If `KB_PROXY_SECRET` is unset the header is never trusted.
- **Wrong keys.** Every request counts toward the rate limit, wrong keys included. 5 wrong (non-empty) keys from one client within 15 minutes lock that client out for 15 minutes: HTTP 429 with `Retry-After`, even for the right key, so guessing gives no signal. A missing key gets 401 but does not count toward the lockout.
- **Memory.** Per-client counters with nothing recent are removed once a minute.
- **Test traffic.** `X-KB-Via: eval` together with the right key logs the request as `via: eval`; `kb e2e` and `kb photo-eval` (and so `demo_check.sh`) send it. `/usage` and `/diagnoses` leave eval traffic out unless `include_eval=true`. Without the right key the header is ignored.
- **What is still possible (honest limits).**
  - Anyone with a shell on this shared server can call `127.0.0.1:8010` directly. Without the secret they are counted under `127.0.0.1`, so they cannot dodge the limit with fake addresses, but they share (and can exhaust) that one bucket.
  - The API's own Cloudflare quick tunnel (`run/public_url`) connects from `127.0.0.1` and cannot add the secret header. So **every caller through the API's public URL** (the test page, remote MCP clients) **shares the `127.0.0.1` bucket** with local scripts such as `kb e2e`. Five wrong keys typed through the public URL lock out that whole bucket, local test runs included, for 15 minutes. The grower app is not affected: it goes through its own site, which adds the secret.
  - A process that can read `strawberry-rag/.env` or `app/.env` can also send the secret. The secret only proves "came through our own front door", not who the user is.

**JH products.** `advice.jh_products` holds entries from `jh_products.yaml` exactly as written, in the format of [`contracts/jh_products.schema.json`](../contracts/jh_products.schema.json) (name, active ingredient, label line, EPA/CA registration, OMRI, rate, REI/PHI, restrictions, source, reviewer; extra fields are passed through). The table is empty until Ben fills it (`docs/JH_PRODUCTS.md`), so today every answer carries `jh_products: []` and `jh_products_note: "JH Biotech product recommendations are pending JH review."`

**Acceptance check.** `python -m kb e2e` runs scenarios E1–E13 (`eval/e2e_scenarios.yaml`, listed in `../docs/GOALS.md`) against the running API, with real vision test-split photos, and writes `reports/e2e_<date>.md`. The risk scenarios use separate API instances on :8013 (unreachable risk URL) and :8014 (mock risk on :8020), started and stopped by the runner.

Photos are **not stored**.

## 4. MCP (Phase C integration module)

Two transports expose the same tools:

- **Remote (streamable HTTP):** `<public URL>/mcp/` (keep the trailing slash), with header `X-API-Key: <key>` or `Authorization: Bearer <key>`. Same rate limit and wrong-key lockout as the API. JSON responses, stateless. Logged as `via: mcp`. Tool inputs are checked like the API's (`ask_advisor` question 3–500 characters, `search_knowledge` `pest_group`/`category` must exist, `diagnose` confidence 0–1 and county ≤ 60 characters); a bad input is a tool error.
- **Local (stdio):** `python -m kb.mcp_server`.

Tools:

| Tool | What it does |
|---|---|
| `search_knowledge(query, pest_group?, category?, k?)` | Retrieval only, no LLM |
| `ask_advisor(question)` | Cited answer, or `not_found` |
| `diagnose(label, confidence, county?)` | Same flow as `/analyze` with a label |
| `list_labels()` | Labels this system understands |
| `recent_diagnoses(limit?, county?)` | Diagnosis log |

Both transports were tested with the official MCP Python client (`mcp` 2.3), the remote one through the public tunnel URL. A request without a key gets HTTP 401.

Example client configuration (stdio):

```json
{"mcpServers": {"strawberry-pest-advisor": {
  "command": "<project folder>/.venv/bin/python",
  "args": ["-m", "kb.mcp_server"], "cwd": "<project folder>"}}}
```
