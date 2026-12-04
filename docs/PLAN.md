# Plan: strawberry-rag and strawberry-vision to ≥ 90%

Written 2026-10-25 (evening), after a full code review of both blocks and a brainstorm with the project owner.
Pick any item numbers to work on in a session; each item says what it costs and what it depends on.

**Updated 2026-11-10 after the overnight run (PLAN #23).** Each item has a dated **Status** line (done / partly / not
done, with evidence). §1 has a re-estimate of both scores, shown as old → new.
- Done: #1–#8, #10–#17, #19, #20, #23 (this sweep).
- Partly: #9, #21, #22.
- Not done: #18.
- Evidence: the block workers' reports in `/workspace/users/genai01/.overnight/reports/` and the final integration
  report `integration/reports/integration_2026-11-10_final_summary.md`.

**How to read an item**

| Field | Meaning |
|---|---|
| **Block / priority** | 🔴 fix first (wrong answers, crashes, or numbers we report that are not clean) · 🟠 important · 🟡 good to have |
| **Raises** | Which part of the score in [§1](#1-where-we-stand) goes up |
| **In plain words** | The problem explained without jargon, with an example |
| **Evidence** | Where in the code it is (click to open) and what was measured |
| **What will be done** | The concrete steps |
| **Done when** | How we check it worked |
| **Effort / risk / needs** | An estimate, what could go wrong, and what must happen first |

Words in *italics* are explained in the [glossary](#7-glossary) at the end.

---

## 1. Where we stand

The review was done by two independent reviewers (one per block) plus my own checks. Every finding used below was re-checked in the code.

### How the scores were made

Each block was split into areas. Each area got a weight (how much it matters for the goal in [`GOALS.md`](GOALS.md)) and a mark (how finished and how trustworthy it is). The score is the weighted average. These are judgements, not measurements: they show *where* the gaps are, and they move when items below are done.

**strawberry-rag: ±86%**

| Area | Weight | Mark | Why not 100% |
|---|---|---|---|
| Knowledge base and search | 25% | 95% | All 21 pests, 481 passages, all checks pass. Held-out search finds the right pest first 73% of the time (in the top 5: 96%) |
| Answer writing (LLM) | 25% | 75% | Only about 76% of advice steps are fully backed by their source. Two confirmed bugs (#1, #2). The decision logic has no tests |
| API and connections | 20% | 85% | Works end to end. Some inputs are not checked (#3), the rate limit can be dodged (#4), uploads use a lot of memory |
| Evaluation | 15% | 95% | Acceptance 14/14, demo 13/13, photo evaluation, answer evaluation with a judge, held-out sets |
| Operations and docs | 15% | 80% | Temporary public address; a few script and document problems (#6, #10) |

**strawberry-vision: ±79%**

| Area | Weight | Mark | Why not 100% |
|---|---|---|---|
| Data pipeline | 20% | 85% | Careful and stable, but the test sets are less clean than the docs say (#13) |
| Model | 25% | 85% | Test accuracy 0.971; on real strawberry photos 0.87; end to end 85% right. Weak on field photos |
| Safety gates | 20% | 75% | The *familiarity gate* works, but 17% of photos of pests we don't cover still get wrong advice. Small gaps between evaluation and the live service (#14) |
| Serving and retraining | 20% | 70% | Very large images are not handled (#11); model promotion looks at test data; a failed retrain still changes the live threshold (#12) |
| Tests and docs | 15% | 80% | 31 tests; the parts that keep state (manifest, evaluation, gate, HTTP errors) are untested (#15) |

### What it takes to reach 90%

| Block | Now | Items | Expected after |
|---|---|---|---|
| RAG | ±86% | #1, #2, #3, #6, #8, #10 (better: + #4, #5, #7) | ±92–94% |
| Vision | ±79% | #11, #12, #13, #14, #15, #16 | ±88–89% |
| Vision | | + #17 then #18 (field photos) | ≥ 90% |

Vision cannot pass 90% by cleaning code alone. Its biggest weakness is photos taken in a real field (for example the aphid photo that failed today). That needs field photos to learn from: public ones (#17) or JH's.

### Re-estimate after the overnight run (2026-11-10)

Same areas, weights and method as above (judgements, not measurements). The marks moved only where tonight's
reports give evidence. Sources: `/workspace/users/genai01/.overnight/reports/{rag,vision,vision-jh-eval,app,integration-final}.md`
and `integration/reports/integration_2026-11-10_final_summary.md`.

**strawberry-rag: ±86% → ±90%**

| Area | Weight | Mark old → new | Why |
|---|---|---|---|
| Knowledge base and search | 25% | 95% → 95% | Unchanged (481 passages, same held-out search numbers) |
| Answer writing (LLM) | 25% | 75% → 82% | #1 and #2 fixed and tested, and the decision logic now has tests (#8, 38 tests in `tests/test_decisions.py`). Faithfulness is unchanged: tonight's `.5` control mean is 0.768 (was 0.762), and the #9 prompt variant `.7` was rejected |
| API and connections | 20% | 85% → 93% | Inputs checked (#3). The rate limit trusts `cf-connecting-ip` only with the app site's secret (#4, checked live: one phone limited at 429, another not). Uploads are size-checked while reading. Left: every caller through the API's own quick tunnel shares one 127.0.0.1 bucket, and anyone on the server can reach :8010 |
| Evaluation | 15% | 95% → 97% | Eval traffic kept out of usage (#6). Contract tests from recorded live weather answers. A whole-project integration run (`integration/run_all.sh`): 0 failing checks |
| Operations and docs | 15% | 80% → 88% | Script fixes (#10), Groq token brake (#7), root start/status/stop/ensure scripts and auto-recovery from an interactive shell. Left: quick-tunnel URLs, and no auto-start without a login (#22) |

**strawberry-vision: ±79% → ±87%**

| Area | Weight | Mark old → new | Why |
|---|---|---|---|
| Data pipeline | 20% | 85% → 88% | #13 done: scores by label status, photographer-overlap warning, import requires groups. But a feature-space check found a real leak: Kaggle burst shots of one leaf in train and test. Removing them changes test accuracy only 0.9712 → 0.9698–0.9709. Splits not moved yet |
| Model | 25% | 85% → 85% | No new model promoted. On JH's clean held-out set (40 pest photos, UC IPM library images, not field photos), recall is 0.72 overall and spider mite 4/5. A retrain on today's grown iNaturalist data did not help: validation tie, failed the unsupported-photo veto, worse on test_context (#18 status). Field photos are still missing (#18) |
| Safety gates | 20% | 75% → 80% | Evaluation = live path, including fp16 familiarity, with parity tests (#14). JH disease photos: 0 pest advice. Unchanged: 17% wrong advice on unsupported look-alike pests |
| Serving and retraining | 20% | 70% → 90% | Huge or broken images handled (#11). The gate decides on validation only, and retraining is side-effect free with atomic writes (#12) |
| Tests and docs | 15% | 80% → 92% | 31 → 49 tests, including the stateful parts (#15). The vision README still says 48 |

The plan expected ±92–94% (RAG) and ±88–89% (vision) after these items. RAG reached about 90%: faithfulness, the
largest remaining gap, did not move. Vision reached about 87%: the gates and the model are unchanged, and the
Kaggle leak lowered the data mark. **Vision still needs field photos (#17 → #18) to pass 90%.**

### Decisions from the brainstorm (2026-10-25)

- **Goal:** as good as possible everywhere (demo, paper quality, real use by JH). No deadline pressure; keep iterating.
- **LLM cost:** free and local models only while developing. At the end, a **production proposal** with model options, monthly costs and hosting for **3 usage sizes** (#20).
- **Field photos:** cannot be taken by us (Taiwan). Research public datasets and iNaturalist, **show the links first**, download only after approval (#17). JH photos are still expected.
- **JH:** reachable directly or through the lecturer; prepare drafts that read like a person wrote them (#19).
- **Failed experiment code:** keep it, but take it out of the live code path (#16), and rerun it when field photos exist (#18).
- **Git:** no commits until the owner asks; then one commit per block (RAG, vision, app).

---

## 2. strawberry-rag items

### #1 · An answer can say "answered" when all its advice was rejected
**Block:** RAG · 🔴 · **Raises:** Answer writing · **Effort:** ±1 h · **Risk:** low

**Status 2026-11-10: done.** No surviving steps → `sources_only`, summary dropped, expert on, never cached. Tests:
`tests/test_decisions.py::test_all_steps_rejected_is_sources_only_not_answered_and_not_cached` and three more; e2e 14/14
(`strawberry-rag/reports/e2e_2026-11-10_014849.md`). Report: `.overnight/reports/rag.md` §1.

**In plain words.** After the AI writes an answer, our code checks every step: does it cite a real source, are the numbers copied from that source? Steps that fail are removed. The bug: if *every* step is removed but the short summary at the top survives, the system still says "answered" and shows that summary, which nobody checked. Example from the reviewer's test: all steps were rejected, and the grower would still see *"Spray abamectin every week"*, a product that is in none of the sources, with no "talk to an expert" warning. On the photo path this answer would even be **saved in the cache** and shown again to every later grower with the same pest.

**Evidence.** [`advisor.py:392`](../strawberry-rag/kb/advisor.py#L392) stops retrying when the second attempt still has no steps; [`:404`](../strawberry-rag/kb/advisor.py#L404) runs the claim check only when there are steps; [`:417`](../strawberry-rag/kb/advisor.py#L417) falls back only when steps **and** summary are both empty.

**What will be done.**
1. No surviving steps → status `sources_only` ("AI busy — showing sources"), summary dropped, `talk_to_expert` on.
2. Never cache such an answer.
3. Test with a fake LLM that returns only invalid steps.

**Done when** the new test passes, all old tests pass, and the acceptance run stays 14/14.

---

### #2 · Broken AI output crashes the request (HTTP 500)
**Block:** RAG · 🔴 · **Raises:** Answer writing · **Effort:** ±1 h · **Risk:** low

**Status 2026-11-10: done.** Malformed verdicts count as unverified, a one-item list is unwrapped, and non-text
content is "empty output". Tests: `tests/test_decisions.py::test_broken_answer_shapes_degrade_to_sources_only`
(8 shapes), `tests/test_api.py::test_broken_llm_output_never_gives_500` (7 shapes → 200), and
`tests/test_llm_router.py`. Report: `.overnight/reports/rag.md` §1.

**In plain words.** AI models sometimes return output in a slightly wrong shape. Our code expects, for example, every verdict of the checking model to have an `"id"`. When one is missing, Python raises an error that nobody catches, and the grower gets "the service answered 500" instead of an answer. Three such shapes were found:
- a judge verdict without `"id"`;
- the answer as a list `[{…}]` instead of an object `{…}`;
- an empty or non-text `content` field.

**Evidence.** [`advisor.py:464`](../strawberry-rag/kb/advisor.py#L464) (`v["id"]`, the `KeyError` is not in the `except` list); [`llm.py:193`](../strawberry-rag/kb/llm.py#L193) (`text.strip()` outside the error handling); the list case in `_generate` (`draft.get` on a list). Affects `/ask` answers with doses, `/advise` when not cached, and `kb review-advice`.

**What will be done.** Read AI output defensively: skip malformed verdicts (they count as "unverified"), unwrap a one-item list, treat non-text content as "empty output" so the next provider is tried. Tests feed each broken shape.

**Done when** no broken output shape can produce a 500 (tests prove each case).

---

### #3 · Inputs to `/analyze` and the MCP tool are not checked
**Block:** RAG · 🟠 · **Raises:** API · **Effort:** ±1 h · **Risk:** low

**Status 2026-11-10: done.** Confidence is required with a label, 0–1 only (`nan`, 7 and −3 → 422). County ≤ 60
characters, also on `/app-api/analyze`. Size is checked while reading (413). Tests:
`tests/test_api.py::test_analyze_rejects_bad_label_inputs_with_422` and the size tests. This is a stricter request
rule; the response contract is unchanged. Report: `.overnight/reports/rag.md` §1, §4.

**In plain words.** `/analyze` can be called with a pest name and a confidence instead of a photo (for testing). Today:
- **No confidence sent** → assumed 100% sure, so the "too unsure → expert" gate never fires.
- **`confidence=nan`** ("not a number") passes the gate (any comparison with `nan` is false), the advice is built, and only then the reply fails with 500.
- **Any value is accepted** (for example 7 or −3), while `/advise` correctly allows only 0–1.
- **`county`** has no length limit and is written to the log.
- **The photo is read fully into memory** before its size is checked.

**Evidence.** [`integration.py:80`](../strawberry-rag/kb/integration.py#L80) (default 1.0); uploads read at [`api.py:151`](../strawberry-rag/kb/api.py#L151) and [`:161`](../strawberry-rag/kb/api.py#L161).

**What will be done.** Confidence required when a label is given, and only 0–1 (no `nan`). County up to 60 characters. Upload size checked while reading. The keyless app endpoint (`/app-api/analyze`, used by the app) keeps its contract; it only gets the same size check.

**Done when** each bad input gets a clear 400/413/422 with a message, tested.

---

### #4 · The rate limit can be dodged, and the API key can be guessed without limit
**Block:** RAG · 🟠 · **Raises:** API · **Effort:** ±2 h · **Risk:** medium (touches the app's path)

**Status 2026-11-10: done.**
- `hmac.compare_digest`, a lockout after 5 wrong keys, and counter cleanup (tests in `tests/test_api.py`).
- `cf-connecting-ip` is trusted only with `X-Proxy-Secret` (`KB_PROXY_SECRET`), which `app/server/site.py` sends
  (`.overnight/reports/app.md` §1.1).
- Live check: through the site, one phone hit 429 after 10 requests while a second phone did not; the same header
  sent directly without the secret is ignored (`integration/reports/integration_2026-11-10_final_summary.md`).
- Still possible, documented in `strawberry-rag/docs/INTEGRATION.md`: callers through the API's own quick tunnel
  share the 127.0.0.1 bucket.

**In plain words.** The API allows 10 requests a minute per person. It recognises a person by the header `cf-connecting-ip`, which Cloudflare adds with the real phone's address. But the API trusts that header from **anyone**. Other users of this shared server can call the API directly and put a different fake address in every request, so the limit, and the daily cap on the free app questions (which spend our LLM quota), never apply. Also:
- wrong API keys are rejected *before* counting, so someone can try millions of keys;
- the key comparison is not *constant-time*;
- the per-address counters are never cleaned up (memory slowly grows).

**Evidence.** [`api.py:72`](../strawberry-rag/kb/api.py#L72) (trusts the header), [`api.py:76`](../strawberry-rag/kb/api.py#L76) (plain `!=` comparison, before the counter).

**What will be done.**
1. `hmac.compare_digest` for the key; count failed key attempts per address and lock out after a few.
2. Clean up old counters.
3. Trust `cf-connecting-ip` only on requests that carry a secret header added by our own front door (`app/server/site.py` and the API's tunnel). This needs a small, coordinated change with the app's site; the app's own contract does not change.
4. Write down honestly what is still possible (anyone on this server can still reach port 8010 directly).

**Done when** tests show: fake header without the secret → counted under the real caller; repeated wrong keys → locked out.

---

### #5 · Under load, healthy AI providers get "cooled down" by mistake
**Block:** RAG · 🟡 · **Raises:** Answer writing · **Effort:** ±1.5 h · **Risk:** low

**Status 2026-11-10: done.** The writer and checker have separate pools, and a queue timeout never cools a provider
down. Test: `tests/test_llm_router.py::test_twelve_concurrent_slow_calls_all_succeed_without_cooldown`. Report:
`.overnight/reports/rag.md` §1.

**In plain words.** All calls to AI providers (the writer and the checker) share 8 worker threads. If 9 or more calls happen at once, the extra ones wait in a queue, and **the waiting time counts toward their timeout**. When they time out, the code thinks the provider is down and puts it on a cooldown, so answers drop to "sources only" although nothing was wrong. The timed-out calls also keep running and spend quota.

**Evidence.** [`llm.py:36`](../strawberry-rag/kb/llm.py#L36) (one pool of 8), [`llm.py:44`](../strawberry-rag/kb/llm.py#L44) (`future.result(timeout + 5)` includes queue time).

**What will be done.** Separate pools for the writer and the checker; the timeout starts when the call really starts; a queue timeout never cools a provider down.

**Done when** a test with 12 slow fake calls shows no provider cooled down.

---

### #6 · Usage numbers mix test traffic with real use
**Block:** RAG · 🟡 · **Raises:** API, Operations · **Effort:** ±1.5 h · **Risk:** low

**Status 2026-11-10: done.** `via` on every diagnosis line. `X-KB-Via: eval` is accepted only with the key, and
`/usage` and `/diagnoses` leave eval traffic out (`?include_eval=true` shows it). Tests in `tests/test_api.py`.
Lines logged before tonight are not re-tagged. Report: `.overnight/reports/rag.md` §1–2.

**In plain words.** `/usage` and the diagnosis history (`/diagnoses`, for a future dashboard) are meant to show what growers did. But our own test runs (`kb e2e`, `kb photo-eval`, the demo check) go through the same API and are logged as real use. Today's 93-photo test run, for example, is in the "growers' history". [`DEPLOY.md`](../strawberry-rag/docs/DEPLOY.md) says test runs are excluded; that is not true for diagnoses. MCP calls over HTTP are logged as `api` instead of `mcp`.

**Evidence.** The diagnosis log written in `integration.py` (`_done`) has no `via` field; `usage.summarize` counts every diagnosis line.

**What will be done.** Add `via` to every diagnosis line. Test runners send a header `X-KB-Via: eval`, accepted only together with the API key. `/usage` and `/diagnoses` leave eval traffic out (with an option to include it). Fix the docs.

**Done when** a test request marked eval does not appear in `/usage` or `/diagnoses`.

---

### #7 · Groq token counter and automatic brake
**Block:** RAG · 🟡 · **Raises:** Operations, Answer writing · **Effort:** ±2 h · **Risk:** low

**Status 2026-11-10: done.** Per-model token ledger (`data/logs/llm_tokens.json`), the chain skips Groq near
`daily_token_limit: 200000`, `kb eval-answers` checks the budget, and `/health` shows `tokens_today`. Test:
`tests/test_llm_router.py::test_near_the_daily_limit_groq_is_skipped_without_any_http_call`. Report:
`.overnight/reports/rag.md` §1.

**In plain words.** Today's problem: Groq gives each model 200,000 *tokens* a day, but it does not tell us how many are left (its headers only report requests per day and tokens per minute). So our system only finds out when it is already blocked. We measured that one question costs about 1,700–2,600 tokens, so one model allows roughly 80–120 questions a day. We will keep our own count.

**What will be done.**
1. Record `usage.total_tokens` from every Groq reply, per model per day (a small file).
2. The provider chain skips a model whose count is close to its limit, before getting blocked.
3. `kb eval-answers` estimates the tokens it needs (questions × ≈2,500) and refuses or warns when the day's budget is too small; its pause between requests follows the per-minute limit (≈20 s for Groq).
4. `/health` and the test page show "Groq tokens used today".

**Done when** a simulated day near the limit makes the chain skip Groq without a single 429.

---

### #8 · Tests for the decision logic, and tests that don't touch real data
**Block:** RAG · 🟠 · **Raises:** Answer writing, Evaluation · **Effort:** ±3 h · **Risk:** low

**Status 2026-11-10: done.** `tests/conftest.py` (hermetic root, fake KB, `ScriptedRouter`) and
`tests/test_decisions.py` (38 tests). RAG suite 65 → 163 tests. A hermetic copy without `data/`, `vectordb/` or
`.env` gave 158 passed, 5 skipped. Report: `.overnight/reports/rag.md` §1.

**In plain words.** The small helper functions are well tested, but the "brain" that decides what the grower finally sees has no tests: retry or not, "not answerable", broken JSON, which checker to run, when to recommend an expert, reading and writing the advice cache. Bugs #1 and #2 lived exactly there. Also some tests read the real `.env` and the real database, so they could change behaviour when those change, or leak settings into other tests.

**What will be done.**
- A fake LLM that can be scripted ("first reply broken, second reply fine") to test every branch of `_generate`.
- Tests for `advise` with the cache (hit, miss, write, never caching a bad answer), for the "low confidence" path, and for the 429 and 413 replies.
- The integration flow with the real advisor and a fake LLM (today only with a fake advisor).
- Tests made *hermetic*: a temporary settings file and database, no real `.env`.

**Done when** every branch of the decision logic has a test and the suite runs without the real `.env` or data.

---

### #9 · Make answers more faithful to their sources (experiment)
**Block:** RAG · 🟡 · **Raises:** Answer writing · **Effort:** ±4–6 h, spread over days (quota) · **Risk:** an option may not help; then it is reported and dropped

**Status 2026-11-10: partly.** Option (d) was tried as prompt variant `.7`, with the success rule written first.
**Rejected:** mean 0.747 over 2 judged runs vs baseline 0.762, plus a new wrong decline. The live prompt stays `.5`;
tonight's `.5` control mean was 0.768. Report: `strawberry-rag/reports/faithfulness_experiment_2026-11-10.md`.
Second round the same night (`strawberry-rag/reports/faithfulness_experiment_2_2026-11-10.md`, rules written first,
3 paired dev runs each, local 7B writer, 14B judge): **(a)** rewrite partly-backed steps, mean 0.800, **rejected** by
its rule (one extra unsupported step per run); **(b)** one self-check round, mean 0.862 (0.850–0.877) on dev and
held-out 0.732 → 0.793, **passes, not promoted** (opt-in `KB_STEP_REPAIR=selfcheck`; the owner decides the repair
writer, the judge cost, a spot-read, and the prompt bump + cache regeneration); **(c)** Groq `qwen/qwen3.8-27b`
0.811 / 0.831 with 26/28 answered, **inconclusive** (the token brake refused run 3; the account has a 1,000 output
tokens/minute limit).

**In plain words.** About 76% of advice steps are fully backed by the cited passage; most of the rest are "partly backed" (the source supports the main point but not every detail, for example a frequency the AI added). We try a few ideas, each judged the same way as before (the 14B checking model, dev questions first, then the held-out questions to confirm), with the success rule written down **before** looking at results:
- (a) treat "partly backed" steps more strictly: rewrite them to only what the source says, or show them with a clearer warning;
- (b) one self-check round where the writer fixes the steps the checker marked;
- (c) a fourth free writer, Groq's `qwen/qwen3.8-27b` (needs #7 for quota);
- (d) new prompt rules targeting the most common "partial" reasons in `judged_steps`.

**Done when** each option has a result (kept or rejected) with numbers in the reports. Free and local models only.

---

### #10 · Script and documentation fixes
**Block:** RAG · 🟡 · **Raises:** Operations · **Effort:** ±1 h · **Risk:** low

**Status 2026-11-10: done.**
- `demo_check.sh` reads the key in Python from the environment.
- `demo_screens.py` uses a free port and deletes its profile.
- `ensure_running.sh` has `--max-time`, a second check, and stops a stale pid before restarting.
- The docs are corrected, and `demo_check.sh` still prints READY (`strawberry-rag/reports/demo_2026-11-10_014434.md`).

Report: `.overnight/reports/rag.md` §1.

**In plain words and evidence.**
- **The OpenRouter key is visible to other users.** [`demo_check.sh:57`](../strawberry-rag/scripts/demo_check.sh#L57) puts the key on `curl`'s command line. On a shared server, anyone can list running commands (`ps`) and read it for that moment. Fix: do the check in Python, key from the environment.
- **The screenshot script may write the API key into a stranger's browser.** [`demo_screens.py:89`](../strawberry-rag/scripts/demo_screens.py#L89) always uses port 9333. If another user's Chrome is already listening there, our script talks to theirs. Its temporary Chrome profile (which holds the key) is never deleted. Fix: pick a free port, delete the profile afterwards.
- **Two copies of the API can start.** [`ensure_running.sh:12`](../strawberry-rag/scripts/ensure_running.sh#L12) uses `curl` with no time limit; a slow start looks like "down", so a second copy starts and the bookkeeping file points to the wrong one. Fix: `--max-time` and a check that the old process is really gone.
- **Docs that are wrong:** the [`api.py`](../strawberry-rag/kb/api.py#L10) header says `/diagnoses` and `/usage` need no key (they do); `DEPLOY.md` says every log line has `via` (see #6).

**Done when** the scripts are fixed and `demo_check.sh` still prints READY.

---

## 3. strawberry-vision items

### #11 · Protect the photo service from huge or broken images
**Block:** Vision · 🔴 · **Raises:** Serving · **Effort:** ±1.5 h · **Risk:** low (the result for normal photos must not change)

**Status 2026-11-10: done.** `sv/photo.py`: every decode error and bomb → `image_ok: false`, 40 MP limit, draft
decoding above 16 MP. `sv/serve.py`: 400/411/413, 2 photos at once, 30 s timeout. The 11 demo photos are
byte-identical before and after. Tests: `test_inference.PhotoLimitTests`, `HttpErrorTests`. Report:
`.overnight/reports/vision.md` #11.

**In plain words.** A *decompression bomb* is a tiny file (here 24 KB) that unpacks into a gigantic image (20,000 × 10,000 pixels). Our image library refuses it with an error type our code does not catch, so that request dies without a proper answer. Worse, images just under the library's limit (up to ±89 million pixels) are fully unpacked and copied several times: hundreds of MB to over 1 GB of memory for one request, and the service accepts any number of requests at once. Also, a request header with a non-number length makes the handler fail. Photos reach this service from the public internet through the RAG API.

**Evidence.** [`predict.py:170`](../strawberry-vision/sv/predict.py#L170) catches only two error types; [`serve.py:55`](../strawberry-vision/sv/serve.py#L55) `int(Content-Length)` unprotected; checked: `DecompressionBombError` is not an `OSError`.

**What will be done.**
1. Catch every decoding error and answer "not a readable image".
2. Limit images to about 40 million pixels.
3. Shrink large photos while decoding (`draft` / `thumbnail`) before any copy.
4. Handle a bad length header, set a socket timeout, and allow at most 2–4 photos at the same time.
5. Tests for each error path.

**Done when** the tests pass, the service is restarted, and the 11 demo photos give **identical** results to now (label, confidence, familiarity).

---

### #12 · Choose models on validation only, and make retraining side-effect free
**Block:** Vision · 🔴 · **Raises:** Serving, honesty of reported numbers · **Effort:** ±2 h · **Risk:** low

**Status 2026-11-10: done.** `sv/retrain.py` decides on validation macro recall plus the unsupported-photo veto.
Production is re-evaluated in a temporary shadow, and the writes are atomic. Tests: `test_evaluation.GateTests` (the
card stays byte-identical when the challenger loses). The K2-vs-K3 history is recorded in
`strawberry-vision/EXECUTION_LOG.md`. Report: `.overnight/reports/vision.md` #12.

**In plain words.** We have three kinds of data:
- *training* data, which the model learns from;
- *validation* data, which we use to make choices (which model, which threshold);
- *test* data, which we only look at at the end, to report an honest score.

If you choose using the test data, the test score is no longer a fair exam: it is like letting a student pick the exam questions. Our rule says "choose on validation only". But the automatic champion/challenger check (`sv gate`) compares models **on test numbers**.

A second problem: when a retrain loses, the check still re-evaluates the live model in place, which can move its threshold τ. The live service then reloads with the new τ, while the RAG keeps the old one, until someone notices. The files are written in place (not *atomically*), and the watchdog may read them half-written.

**Evidence.** [`retrain.py:63`](../strawberry-vision/sv/retrain.py#L63) compares `test_macro_recall`; [`retrain.py:57`](../strawberry-vision/sv/retrain.py#L57) re-evaluates production in place.

**What will be done.**
1. The gate compares validation numbers (test numbers are reported, never used to decide).
2. The live model is re-evaluated in a temporary copy; its card only changes when it is replaced.
3. Card and familiarity bank are written atomically (write a new file, then rename).
4. Record honestly in the log that today's production model K2 was chosen over K3 by the validation tie rule, while `sv gate` itself had looked at test numbers.

**Done when** tests show the gate's decision follows validation and a losing retrain leaves the live card byte-for-byte unchanged.

---

### #13 · Make the test sets as clean as the docs say
**Block:** Vision · 🟠 · **Raises:** Data, honesty of reported numbers · **Effort:** ±2.5 h · **Risk:** low · **Needs:** before JH photos arrive

**Status 2026-11-10: done**, with a new finding.
- README corrected. Scores are reported by label status: test_context research 0.933 / `needs_id` 0.857; without
  the 4 overlap photos 0.876.
- `sv validate` warns about photographer overlap, and `sv import-folder` requires groups.
- **New finding:** a feature-space check found Kaggle burst shots of one leaf in train and test (8/8 top pairs
  checked by eye). Removing them changes test accuracy only 0.9712 → 0.9698–0.9709. The splits are not moved; the
  bursts get grouped at the next retrain.

Evidence: `strawberry-vision/runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/near_duplicates_20261110.md`,
`.overnight/reports/vision.md` #13.

**In plain words.** Three problems with the photos we use to grade the model:
1. **Unconfirmed labels.** The README says test photos have *research-grade* labels (the iNaturalist community agreed on the species). In fact **161 of the 206** real-strawberry test photos and 162 other test photos are `needs_id`: only the photographer's guess, plus our own visual check. Their score is useful, but less certain, and we should say so.
2. **Same photographer in training and test.** 4 of the 206 come from people who also have photos in training. Same person, same garden, same camera can make the test look easier. The code comment claims this never happens.
3. **JH photos would leak.** If JH sends a folder of photos without saying which field or plant each came from, every photo becomes its own group, so ten photos of the same plant can land in both training and test. The JH score would look better than it really is.

**Evidence.** Manifest count (test_context: 161 `needs_id` / 45 research); [`README.md:91`](../strawberry-vision/README.md#L91); [`split.py:6-7`](../strawberry-vision/sv/split.py#L6); [`importer.py:85`](../strawberry-vision/sv/importer.py#L85).

**What will be done.**
1. Report scores separately for research-grade and `needs_id` photos.
2. Correct the README.
3. `sv validate` warns about photographer overlap. Existing rows are never moved (the split must stay stable), so the 4 photos are reported, and a score without them is shown.
4. `sv import-folder` refuses JH photos without a field/plot/date group.

**Done when** the evaluation report has both score columns and an import without groups stops with a clear message.

---

### #14 · Make evaluation behave exactly like the live service
**Block:** Vision · 🟠 · **Raises:** Safety gates · **Effort:** ±2.5 h (part on GPU) · **Risk:** τ may move slightly; the RAG setting is updated with it

**Status 2026-11-10: done.** Evaluation uses the service's own photo code and the fp16 bank. Re-evaluated as
deployed: test acc 0.971, macro recall 0.972, test_context 0.874, every label identical to the published
predictions. τ is unchanged (0.1981). On today's grown manifest τ would be 0.2004; this is not applied (owner
decision). Parity test on 140 real photos, now including familiarity. Report: `.overnight/reports/vision.md` #14.

**In plain words.** We promise that the numbers in the report are what the live service does. Small differences were found:
- **Precision of the familiarity check.** The live familiarity check compares a photo with the training photos stored in half precision (`fp16`), but the evaluation used full precision (`fp32`). Scores close to the 0.70 limit can come out on different sides.
- **Rejected-photo rate.** The reported "valid photos rejected" rate ignores one live rule (a soft photo that is also unfamiliar is rejected).
- **Copies that drifted.** The photo-quality rule exists in three places that have already drifted apart.
- **Untested familiarity.** The check that inference equals evaluation does not test familiarity at all.
- **OOD table.** The unsupported-photo trade-off table never includes today's τ (0.198).

**Evidence.** [`evaluate.py:215`](../strawberry-vision/sv/evaluate.py#L215) and [`:258`](../strawberry-vision/sv/evaluate.py#L258) (fp32) vs [`:219`](../strawberry-vision/sv/evaluate.py#L219) (saved as fp16); [`evaluate.py:266`](../strawberry-vision/sv/evaluate.py#L266); [`ood.py:21`](../strawberry-vision/sv/ood.py#L21).

**What will be done.** One shared photo-gate function; evaluation uses the stored fp16 bank; familiarity is saved in the prediction files and checked by the parity test; τ is added to the trade-off table. Then re-evaluate production and copy τ to the RAG if it changed.

**Done when** the parity test covers familiarity and passes, and the RAG threshold matches the card.

---

### #15 · Tests for the parts that keep state
**Block:** Vision · 🟡 · **Raises:** Tests · **Effort:** ±3 h · **Risk:** low

**Status 2026-11-10: done.** `tests/test_pipeline.py` split into 6 files plus `tests/helpers.py`, and the fragile
test is fixed. 31 → 48 tests (49 at the final integration run: `tests/test_evaluation.py` changed at 03:05). Report:
`.overnight/reports/vision.md` #15.

**In plain words.** The tests check formats and small helpers well, but not the parts that build or change files:
- building the photo list (merging related photos into groups, dropping duplicates, exclusions);
- the full evaluation run (what goes into the model card);
- the promotion check;
- the unsupported-photo sets;
- the service's error answers.

One test is fragile: it can fail at random if the sampled photo is predicted as "other invertebrate" (`tests/test_pipeline.py:142` at the time; that file was split into `tests/test_*.py` on 2026-11-10).

**What will be done.** Small synthetic fixtures (a few generated images, a tiny fake model) to test each of these; fix the fragile test; split the single 585-line test file by topic.

**Done when** each listed part has at least one test and the suite still runs offline.

---

### #16 · Take experiment code out of the live path
**Block:** Vision · 🟡 · **Raises:** Serving, maintainability · **Effort:** ±1 h · **Risk:** low

**Status 2026-11-10: done.** `sv/experiments/` holds the moved modules; the live service imports none of it (tested).
`multicrop apply` checks its report, and the stale notes are fixed. Report: `.overnight/reports/vision.md` #16.

**In plain words.** The multi-crop and crop-rejector experiments (±700 lines) failed their safety test and are not used, but the live photo service still loads that code at start ([`predict.py:28`](../strawberry-vision/sv/predict.py#L28)). Unused code in the live path is extra risk. We keep it (for the paper, and to rerun on field photos in #18), just separately.

**What will be done.** Move it to `sv/experiments/`; the predictor loads it only if a model card asks for it; `multicrop apply` refuses unless its report passed (today it does not check); fix the stale notes (the `serve.py` header still describes the old ConvNeXt model, the README says 26 tests instead of 31).

**Done when** the live service starts without importing experiment code and all tests pass.

---

### #17 · Find public field photos (research only, nothing downloaded)
**Block:** Vision · 🟠 · **Raises:** Model · **Effort:** ±2–3 h · **Risk:** none (no download)

**Status 2026-11-10: done (links only, nothing downloaded); your choice of sources is pending.**
- `strawberry-vision/docs/FIELD_PHOTOS.md` covers spider mite → lygus → aphids → thrips.
- Openly licensed strawberry-field spider-mite photos: fewer than 10 public ones. Lygus on strawberry: 0.
- JH's Dropbox pest photos turned out to be UC IPM library images (`strawberry-vision/docs/JH_PHOTOS.md`).

Report: `.overnight/reports/jh-photos.md`.

**In plain words.** The model learned mostly from close-up nature photos (iNaturalist). It struggles with grower-style photos: a whole leaf with tiny pests, soil, plastic mulch. We look for public photo collections of strawberry pests **in fields**.

**What will be done.** A table of candidates with, for each:
- **link** (for you to check yourself);
- licence (can we use it? commercially?);
- number of photos and which of our classes they cover;
- photo style (field or lab);
- label quality (who labelled it);
- what is risky about it.

Sources: research datasets (Kaggle, Zenodo, Roboflow Universe, papers), and wider iNaturalist searches (strawberry host-plant field, `needs_id` photos, project collections). Nothing is downloaded until you approve a source (it becomes dependency D12 in `DEPENDENCIES.md`).

**Done when** you have the table and have picked (or rejected) sources.

---

### #18 · Retrain with field photos, and rerun the crop experiments
**Block:** Vision · 🟠 · **Raises:** Model, Safety gates · **Effort:** ±1 day (GPU) · **Needs:** #17 approved or JH photos; #12–#14 done first

**Status 2026-11-10: not done.** There are no field photos to train on (see #17). The live model on JH's clean
held-out set (40 pest photos, library images): recall 0.72, spider mite 4/5, lygus 3/3, aphids 7/7, 1 wrong advice;
90 disease photos → 0 pest advice. Recommendation: keep τ and the gate
(`strawberry-vision/reports/jh_field_eval_2026-11-10.md`, `.overnight/reports/vision-jh-eval.md`).

**Experiment (not promoted):** one challenger was trained with the champion recipe on today's grown manifest (12,624
training photos, no field photos), through a new no-promote gate. Gate result: validation a tie (0.951 vs 0.952),
**fails the unsupported-photo veto** (25.2% vs 21.2% confidently labelled), test_context gated macro recall worse
(0.796 vs 0.845), JH set identical. **Recommendation: do not promote.** More iNaturalist data does not close the
field-photo gap; spider-mite recall on real strawberry photos stays 0.73 for both models
(`strawberry-vision/reports/retrain_exp_2026-11-10.md`, `.overnight/reports/vision-retrain-exp.md`).

**In plain words.** With field photos, the model can learn what a grower's photo looks like. Steps:
1. Import with groups (#13).
2. Retrain.
3. Choose on validation (#12).
4. Evaluate end to end again, including the aphid photo that failed today.
5. Re-pick the acceptance photos by the written rule.
6. Copy τ to the RAG.

The multi-crop idea failed because the model did not know field photos. With them it may pass, so the experiment is rerun on the new model with the same rules.

**Done when** a new model is promoted (or not) by the rules, with before/after numbers reported honestly.

---

## 4. Items across blocks

### #19 · Draft requests to JH
**Effort:** ±1 h

**Status 2026-11-10: done (drafts); sending is yours.** `docs/JH_REQUESTS.md`: 6 messages (a–f) and a cover
note. Message f says plainly that the Dropbox folder cannot fill the field-photo gap.

**What will be done.** Short English messages written the way a student would write them, for you or the lecturer to send:
- **Field photos:** how to name and group them (field, plot, date) and how many per pest.
- **Agronomist review:** the advice sheet (`strawberry-rag/reports/advice_review.csv`) and the open taxonomy decisions (one caterpillar class or five? damage-only photos?).
- **Product table:** with Ben (only products whose label lists strawberry and the pest).
- **The cost of mistakes:** a wrong spray advice vs. sending the grower to an expert. This decides the threshold τ.
- **Permissions:** using UC IPM text beyond education, and commercial use.

---

### #20 · Production proposal (course deliverable)
**Effort:** ±1 day, best near the end of the semester (prices change)

**Status 2026-11-10: done (draft).** `docs/PRODUCTION_PROPOSAL.md`: 3 sizes, prices checked 2026-11-10 with URLs.
Recommendation: cached photo advice, a hosted API (Groq gpt-oss-120b) at all three sizes, and vision on CPU up to
medium. 3 numbers are marked for refresh after tonight's runs. Re-check prices on the decision day.

**What will be done.** A document comparing realistic options:
- **LLM:** hosted APIs (Groq, OpenRouter, OpenAI, Anthropic, Google) vs. running an open model ourselves.
- **Vision:** CPU vs. GPU serving.
- **Hosting:** where it runs, stable address, uptime.

For **three sizes**:
- pilot (±50 growers, ±200 photos/day);
- medium (±1,000 growers);
- large (±10,000 growers).

Each with monthly cost, speed, quality (from our own evaluation numbers), risks and licensing (for example retraining only on commercially licensed photos). Prices are researched fresh when writing.

---

### #21 · Connect the teammates' parts
**Needs:** Farhan's risk service, Ben's product table

**Status 2026-11-10: partly.**
- Risk: our `strawberry-weather/` is connected (since 1 Nov). Tonight its answers are checked against the contract:
  176 live `/risk` calls with 0 errors, recorded fixtures in `strawberry-rag/tests/fixtures/risk/`, and the app's
  risk row handles rated / no_rule / no_data.
- Not done: Ben's `jh_products.yaml` is not filled (4 open questions in `strawberry-rag/docs/JH_CATALOG.md`). Whether
  this block replaces Farhan's `strawberry-risk/` is open (Summary 07 A3).

When they are ready: set the risk address, validate the product table (`kb check-products`), rerun the acceptance scenarios E10/E11 with the real services, and review the contracts with them.

---

### #22 · Stable deployment
**Effort:** ±0.5–1 day · partly outside the MVP

**Status 2026-11-10: partly.**
- Options compared in `docs/release/DEPLOY_OPTIONS.md`: a named Cloudflare tunnel recommended. HF Spaces now needs
  a paid plan for Docker/Gradio, so DEPLOY.md's "Option B is free" no longer holds.
- Done: root `scripts/start_all.sh`, `status.sh`, `stop.sh`, `ensure_all.sh`, plus an auto-recovery hook in
  `~/.bashrc` that heals on the next interactive login (`docs/release/OPERATIONS.md`).
- Left: quick-tunnel URLs; no auto-start without a login.

Today the public address changes on every restart (a temporary Cloudflare tunnel), and nothing starts by itself after a server reboot. Options: a named Cloudflare tunnel (needs an account and a domain), or the Hugging Face Space plan already written in [`DEPLOY.md`](../strawberry-rag/docs/DEPLOY.md) ("Option B"), plus simple uptime monitoring.

---

### #23 · Documentation sweep after each phase
**Effort:** ±30 min each time

**Status 2026-11-10: done for the overnight run.** This status pass, `docs/TODO.md`, the root README/CLAUDE, the
paper and poster numbers, and the owner's Summary (`.overnight/reports/docs-sweep.md`). Block READMEs and
EXECUTION_LOGs were updated by their workers.

After every batch of items: update the numbers in the READMEs, test counts, the execution logs and this plan (scores, what is done).

---

## 5. Suggested order

| Phase | Items | Why this order | Effort |
|---|---|---|---|
| **A: tonight (small, safe, biggest gain)** | #1, #2, #3, #10, #11, #16 (+ #12 if time) | Fix wrong answers and crashes first; small and fully testable | ±5–7 h |
| **B: before JH photos (~31 Oct)** | #12, #13, #14, #19 | The test numbers must be clean before new data arrives | ±1 day |
| **C: hardening** | #4, #5, #6, #7, #8, #15 | Robustness and tests | ±1.5 days |
| **D: quality** | #17 → #18, #9 | The steps that move the model and answer quality | days, depends on data and quota |
| **E: finishing** | #20, #21, #22, #23 | Proposal, teammates, deployment, docs | end of semester |

**Things that depend on each other:** #18 needs #17 (or JH photos) and #12–#14 first. #9 option (c) needs #7. #4 needs a coordinated change with `app/server/site.py` (the app session). Any item that changes the live API or vision service ends with a restart, `scripts/demo_check.sh` (must print READY) and the acceptance run.

---

## 6. What is not in this plan, on purpose

- **Paid services:** development stays free/local; paid options appear only in the proposal (#20).
- **Taking our own photos:** not possible (see the decisions above).
- **Commits:** only when the owner asks, one per block.
- **Editing teammates' folders** (`strawberry-risk/`, `strawberry-ui/`): never.

---

## 7. Glossary

| Term | Plain meaning |
|---|---|
| **Accepted accuracy** | Of the photos the model dared to label (not sent to an expert), how many were right |
| **Atomic write** | Write the new file under a temporary name, then rename it in one step, so nobody ever reads a half-written file |
| **Champion / challenger** | The live model (champion) is only replaced if a newly trained one (challenger) is at least as good |
| **Claim check / judge** | A second AI (local Qwen 14B) reads each advice step next to its cited source and says "supported", "partial" or "unsupported" |
| **Constant-time comparison** | Comparing a password in a way that takes the same time whether the first letter is wrong or the last, so timing gives nothing away |
| **Coverage** | The share of photos that get a label instead of "ask an expert" |
| **Decompression bomb** | A tiny image file that unpacks into a gigantic picture to exhaust memory |
| **Familiarity gate** | Compares a photo with the 10 most similar training photos; if it looks unlike all of them, the system says "ask an expert" even if the model sounds sure |
| **Hermetic test** | A test that brings everything it needs (fake settings, fake data), so it gives the same result anywhere |
| **Held-out / test set** | Photos or questions kept aside and only used to report the final score |
| **HTTP 429 / 500** | 429 = "too many requests, slow down"; 500 = "the server crashed while answering" |
| **Leakage (group leakage)** | Near-identical photos (same plant, same photographer) in both training and test, which makes the test look easier than real life |
| **Macro recall** | For each pest class, the share of its photos found, then averaged, so rare pests count as much as common ones |
| **`needs_id`** | An iNaturalist photo whose species the community has not yet confirmed (only the photographer's guess) |
| **OOD / unsupported photo** | A photo of something the model was not trained to recognise (another pest, a gall, a random flower) |
| **Rate limit** | A cap on requests per person per minute or day |
| **`sources_only`** | The safe answer when the AI writer fails: the grower sees the cited UC IPM passages without AI text |
| **τ (tau), threshold** | The minimum confidence for a photo result to be used; below it the grower is sent to an expert |
| **Token** | The unit AI providers count text in (roughly ¾ of an English word); Groq allows 200,000 per model per day |
| **TPD / TPM** | Tokens per day / tokens per minute (Groq's limits) |
| **Validation set** | Data used to make choices (which model, which threshold); never the test set |
