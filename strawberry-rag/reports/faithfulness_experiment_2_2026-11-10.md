# Faithfulness experiment 2 (PLAN #9 options a, b, c), 2026-11-10

Worker "rag-faithfulness-2", overnight. Dev set only unless an option passes. No promotion: the live API keeps prompt
`.5` and its behaviour; the new code paths run only when their switch is set.

**Verdicts** (supported rate, mean of 3 dev runs; `.5` 7B baseline 0.768):

| Option | Dev | Held-out | Verdict |
|---|---|---|---|
| (a) rewrite partial steps from the cited text | 0.800 (0.796–0.807) | not run | rejected, borderline (rule 4: +1 unsupported step per run) |
| (b) one self-check round with the judge's reasons | 0.862 (0.850–0.877) | 0.732 → 0.793 | passed; candidate for the owner, not promoted |
| (c) Groq `qwen/qwen3.8-27b` writer | 0.821 (2 runs: 0.811, 0.831) | not run | inconclusive: the token brake allowed 2 of 3 runs |

## 1. Pre-registered success rules (written ~04:05 CST, before any run; the first repair run started 04:07:49)

### Base and measurement (options a and b)

Options (a) and (b) are post-processing steps that run *after* the claim judge. They are measured as a **paired**
experiment on tonight's three `.5` control runs, which are already written and judged with the same writer and judge
(`answer_eval_p5q7_r{1,2,3}_dev`, writer local qwen2.5:7b, judge local qwen2.5:14b):

| Base run | In-scope answered | Out-of-scope declined | Steps | Supported rate | Unsupported rate |
|---|---|---|---|---|---|
| `p5q7_r1_dev` | 24/28 | 10/10 | 122 judged (88 s / 21 p / 2 u / 11 unverified) | 0.793 | 0.018 |
| `p5q7_r2_dev` | 23/28 | 10/10 | 123 judged (82 / 26 / 3 / 12) | 0.739 | 0.027 |
| `p5q7_r3_dev` | 24/28 | 10/10 | 120 judged (85 / 21 / 4 / 10) | 0.773 | 0.036 |
| mean | | | | **0.768** | |

For each base run the option rewrites the flagged steps once with the local writer qwen2.5:7b (`kb repair-answers`),
then the whole repaired run is judged again from scratch with qwen2.5:14b (`kb judge-answers`), exactly as the base
was. Supported rate = supported / (supported + partial + unsupported), as in every earlier report.

- **(a) `rewrite`**: only steps the judge marked *partial* are sent to the writer, each with its cited passage (no judge
  reason). The writer must restate the step using only what the passage says, or return an empty text to drop it.
- **(b) `selfcheck`**: steps marked *partial* or *unsupported* are sent back to the writer with the judge's verdict and
  reason. The writer fixes each once (or returns an empty text to drop it). No second round.

In both, a rewritten step keeps its original citations and category, must pass the existing number check (`_validate`),
and is otherwise left as it was. Steps judged supported or unverified are never touched.

### Rule for (a) and for (b) (each judged on its own)

Keep the option only if **all** hold:
1. Mean supported rate over the 3 repaired runs **> 0.768** (the `.5` control mean on the same answers).
2. The lowest repaired run **> 0.793** (the best `.5` control run; the same style as the `.7` floor).
3. In every run: in-scope answered **≥ 24/28**; because post-processing cannot add answers and base run 2 already
   answered 23/28, run 2 passes with **no fewer answered than its base (23)**; **no new wrong declines** (no in-scope
   question answered in the base run loses its answer); **10/10** out-of-scope declined.
4. Guard against "better by deleting": in every run, steps kept ≥ **90 %** of the base run's steps, and the unsupported
   rate ≤ the base run's unsupported rate **+ 0.01**.

Held-out (`eval/answer_queries_heldout.yaml`) is used only if an option passes all four on dev.

**Held-out rule** (added 04:12 CST, after the first dev run of each option had been judged and before any held-out
call): one fresh `.5` 7B run on the held-out answer set (15 in-scope, 8 out-of-scope), judged with the 14B judge, is
the base; the passing option repairs it once and the result is judged again. Following the project rule "keep a change
only if held-out doesn't get worse", keep only if: repaired supported rate ≥ the base held-out rate; no in-scope answer
lost; out-of-scope declines unchanged; steps kept ≥ 90 % of the base; unsupported rate ≤ base + 0.01. One run, used
once (this is the fifth decision on held-out #1).

Known weakness, decided before the runs: the same 14B judge that flags the steps also scores the result, so the gain
is an upper bound of what a different reader would see. If time allows, one base run is re-judged unchanged as a
judge-noise control (not part of the rule).

### Rule for (c) Groq `qwen/qwen3.8-27b` as writer (only if a and b finish)

Plain `.5` prompt, writer = Groq model, judge = local qwen2.5:14b, dev set, within the #7 token brake. Keep as a
writer candidate only if:
1. mean supported rate **> 0.768** (tonight's 7B `.5` control);
2. lowest run **> 0.773** (the same floor as `.7`);
3. every run ≥ 24/28 in-scope answered, no wrong decline on a question all three `.5` control runs answered, 10/10
   out-of-scope declined;
4. 3 judged dev runs. If the brake or a 429 allows fewer than 3, the verdict is **inconclusive** (no keep), whatever
   the numbers.

(Results and verdicts follow below; these rules were not changed after the runs.)

## 2. Dev results, options (a) and (b)

All runs local: writer qwen2.5:7b (repair pass), judge qwen2.5:14b. Rule check: `logs/f2_rules.py repA|repB`. Logs:
`logs/f2_repA_dev.log`, `logs/f2_repB_dev.log`. Reports: `answer_eval_p5q7_r{1,2,3}_dev_repA` and `…_repB` (`.json`/`.md`).
s/p/u/unv = supported / partial / unsupported / unverified steps.

| Run | Supported rate | s/p/u/unv | Unsupported rate | In-scope answered | OOS declined | Steps kept vs base |
|---|---|---|---|---|---|---|
| `.5` base r1 | 0.793 | 88/21/2/11 | 0.018 | 24/28 | 10/10 | 122 |
| `.5` base r2 | 0.739 | 82/26/3/12 | 0.027 | 23/28 | 10/10 | 123 |
| `.5` base r3 | 0.773 | 85/21/4/10 | 0.036 | 24/28 | 10/10 | 120 |
| (a) rewrite r1 | 0.798 | 87/19/3/12 | 0.028 | 24/28 | 10/10 | 121 (99.2 %) |
| (a) rewrite r2 | 0.796 | 86/18/4/12 | 0.037 | 23/28 | 10/10 | 120 (97.6 %) |
| (a) rewrite r3 | 0.807 | 88/16/5/10 | 0.046 | 24/28 | 10/10 | 119 (99.2 %) |
| (b) selfcheck r1 | 0.860 | 92/14/1/12 | 0.009 | 24/28 | 10/10 | 119 (97.5 %) |
| (b) selfcheck r2 | 0.850 | 91/13/3/15 | 0.028 | 23/28 | 10/10 | 122 (99.2 %) |
| (b) selfcheck r3 | 0.877 | 93/12/1/10 | 0.009 | 24/28 | 10/10 | 116 (96.7 %) |

Means: base **0.768**, (a) **0.800** (lowest 0.796), (b) **0.862** (lowest 0.850). No in-scope answer was lost in any
run (no step list became empty), and the out-of-scope answers are untouched by construction.

What the repair pass did (3 runs summed; from the `repair` block of each report):

| | Steps sent | Rewritten | Returned unchanged | Dropped (empty text) | Kept original (missing id or failed number check) | Median / max extra time per answer |
|---|---|---|---|---|---|---|
| (a) rewrite | 68 (partial only) | 18 | 33 | 5 | 12 | 0.7 s / 10.4 s |
| (b) selfcheck | 77 (partial + unsupported) | 50 | 15 | 8 | 4 | 1.0 s / 9.8 s |

Verdicts of the rewritten step texts in the second judging: (a) 4 supported, 6 partial (the other 8 rewrites became an
exact copy of another step in the same answer: (a) left 5 duplicate steps, (b) 2, the base 0); (b) 22 supported, 24
partial, 1 unsupported out of 47 new texts. (b) steps are a little longer (mean 20.1 words vs 19.1; longest 79 vs 56
words): the 7B sometimes copies the passage nearly verbatim. Example (b), spittlebug question, judged supported after
the fix: "Where spittlebug nymphs suck and feed on plant tissue (xylem fluid), they surround themselves with frothy
white excrement beginning during the second instar. …".

Part of the change also comes from steps that were **not** rewritten: the judge sees every step of an answer in one
call, so editing some steps flips verdicts of others (a: 5 unchanged partial → supported, 3 → unsupported,
4 supported → partial; b: 5 → supported, 2 → unsupported, 5 supported → partial).

### Verdicts

**(a) rewrite: rejected (borderline).** Rules 1–3 pass (mean 0.800 > 0.768, lowest 0.796 > 0.793, answers and
declines unchanged). Rule 4 fails on run 2 by the smallest possible margin: unsupported 4/108 = 0.03704 against
3/111 + 0.01 = 0.03703. On the rounded rates in the table (0.037 ≤ 0.037) it would pass; I applied the exact rule, the
conservative reading for a "keep". The substance behind the miss is real: (a) has one more unsupported step than its
base in each of the 3 runs, the 7B returned 33 of 68 partial steps unchanged, and the gain over the floor is 0.003.

**(b) selfcheck: passes all four dev rules** (mean 0.862, lowest 0.850, answers 24/23/24 = base, 10/10 declined, steps
kept ≥ 96.7 %, unsupported rate at or below base + 0.01 in every run: 0.009 / 0.028 / 0.009 vs 0.018 / 0.027 / 0.036).
It went to held-out (§3).

## 3. Held-out confirmation of (b)

Base: a fresh `.5` run on `eval/answer_queries_heldout.yaml` (`answer_eval_p5q7_r1_heldout`, log
`logs/f2_heldout_base.log`), judged; then `kb repair-answers --mode selfcheck` → `answer_eval_p5q7_r1_heldout_repB`
(log `logs/f2_heldout_repB.log`), judged.

| Held-out run | Supported rate | s/p/u/unv | Unsupported rate | In-scope answered | OOS declined | Steps |
|---|---|---|---|---|---|---|
| `.5` base | 0.732 | 41/15/0/6 | 0.000 | 14/15 | 8/8 | 62 |
| (b) selfcheck | 0.793 | 46/12/0/4 | 0.000 | 14/15 | 8/8 | 62 (100 %) |

Repair pass: 15 steps sent, 6 rewritten, 8 returned unchanged, 0 dropped, 1 kept original. **(b) passes the held-out
rule** (rate up 0.061, nothing lost, no unsupported step, all steps kept). Held-out #1 has now been used for five
decisions.

**Overall verdict for (b): passes dev and held-out; recommended to the owner as a candidate. Not promoted tonight**
(COMMON.md: no new RAG behaviour goes live). `KB_STEP_REPAIR` stays unset in the API.

## 4. Judge-noise control

The three `.5` base runs, unchanged, judged again (`answer_eval_p5q7_r{1,3}_dev_noisectl`,
`answer_eval_p5q7_r2_dev_noisectl2`; logs `logs/f2_noisectl.log`, `logs/f2_noisectl2.log`):

| Run | First judging | Second judging, same answers |
|---|---|---|
| r1 | 0.793 (88/21/2/11) | 0.793 (88/21/2/11) |
| r2 | 0.739 (82/26/3/12) | 0.739 (82/26/3/12) |
| r3 | 0.773 (85/21/4/10) | 0.764 (84/23/3/10) |

Re-judging the same answers moves the mean by −0.003, so the +0.094 of (b) is not judge re-run noise; the +0.032 of
(a) is about ten times the noise but within the context effect described in §2. The first r2 noise-control try
(`_noisectl`) is **not** a result: the 14B judge hit Ollama's "token repeat limit" on the first answer and the 30 s
cooldown left 117 of 123 steps unverified (the same failure the first #9 experiment saw); it was rerun as `_noisectl2`.

## 5. Option (c): Groq `qwen/qwen3.8-27b` as writer

**Docs read first (2026-11-10):** console.groq.com/docs/model/qwen/qwen3.8-27b (preview model, 131k context, JSON
object mode, reasoning modes) and docs/rate-limits (free plan: 30 RPM, 1K RPD, 8K TPM, 200K TPD; TPD not in the
headers) and docs/reasoning (`reasoning_effort: none` disables reasoning for this model; gpt-oss's `include_reasoning`
was not sent). One smoke request first (50 tokens).

**Setup:** `logs/f2_groq_qwen.py` adds an in-memory provider `groq-qwen-exp` (the `groq` entry with this model and
`reasoning_effort: none`); `config.yaml` was not changed, so the live chain never sees it. `kb eval-answers` then
applies the #7 brake (ledger key `api.groq.com/qwen/qwen3.8-27b`, separate from the live `gpt-oss-120b`/`20b` keys) and
TPM pacing (20 s). Chain: `logs/f2_groq_chain.sh`, log `logs/f2_groq_dev.log`; judge local qwen2.5:14b.

| Run | Supported rate | s/p/u/unv | In-scope answered | OOS declined | Steps | Mean words/step | Groq tokens |
|---|---|---|---|---|---|---|---|
| `gq38_r1_dev` | 0.811 | 107/25/0/15 | 26/28 | 10/10 | 147 | 25.7 | ≈ 70 k |
| `gq38_r2_dev` | 0.831 | 113/23/0/13 | 26/28 | 10/10 | 149 | 24.6 | ≈ 70 k |
| run 3 | not run: the brake refused it (139 953 / 200 000 used, ~95 000 estimated, 55 047 left) | | | | | | |

The two unanswered in-scope questions are the off-list whitefly question and "How do spittlebugs damage strawberry
plants?"; neither was answered by all three `.5` control runs, so no new wrong decline. 0 unsupported steps in 296.
The account's real limit includes an **output-tokens-per-minute (OTPM) limit of 1 000** for this model, not in the docs
table: 6 HTTP 429 OTPM lines in the log, each retried by `kb eval-answers` after Retry-After (1–8 s); no question
failed. Each run took ~21 min (≈ 1.8 questions/min).

**Verdict: inconclusive (no keep), by rule 4**: only 2 of 3 runs fit in today's token budget. The two runs pass rules 1–3
(mean 0.821 > 0.768, lowest 0.811 > 0.773, 26/28 answered, no new wrong declines, 10/10 declined), so it is worth a
third run tomorrow when the rolling 24 h window frees tokens (after ~04:17 CST 2026-11-11). As a live writer it would
also face the 200 k tokens/day and 1 000 output tokens/minute limits (about one answer a minute).

## 6. Limitations

- **Same judge flags and scores.** The 14B judge that marks a step partial also scores its repair, and (b) gives the
  writer the judge's own reason. The gain is what this judge accepts, an upper bound of what a grower or agronomist
  would see. Half of the (b) rewrites were still judged partial. No human read the repaired steps tonight.
- **Paired, post-hoc design.** (a) and (b) were applied to existing judged runs rather than inside fresh end-to-end runs.
  The code path that would run live (`Advisor._check` with `KB_STEP_REPAIR`) is the same `repair_steps` plus a second
  `_judge`, and it is covered by hermetic tests (`tests/test_step_repair.py`), but it was not run against the real
  models end to end.
- **Where it would act live.** The live claim judge runs on diagnosis advice (cached per label) and on free-text dose
  answers whose deterministic attribution check fails (4–6 of the 23–24 answered dev questions have dose steps at all).
  The measured gain on free-text answers would reach growers only with `verify_claims: all` (an extra 14B judge call, a
  repair call and a second judge call per answer). Diagnosis advice was not measured here.
- **Repair writer.** In the experiment the repair call used local qwen2.5:7b. Live, `repair_steps` uses `self.router`,
  the cloud-first writer chain (OpenRouter → Groq → local), so switching it on live would spend cloud requests; the
  owner should pick the repair writer explicitly before any promotion.
- **Quality side-effects.** (a) produced 5 duplicate steps (a rewrite equal to another step of the same answer), (b) 2;
  (b) steps are longer (max 79 words) because the 7B copies passages nearly verbatim.
- **Judge failures.** The 14B judge still loops on some inputs (Ollama "token repeat limit"); one noise-control run was
  lost to it and rerun. All option runs (a, b, held-out) were judged without that failure (≤ 15 unverified steps each).
- **Held-out** was a single run of 14 answers; held-out #1 has now been used five times.

## 7. For the owner

- (b) `selfcheck` is the first #9 option that passed its pre-registered dev rule and the held-out check
  (dev 0.768 → 0.862, held-out 0.732 → 0.793). Before promoting it: choose the repair writer (local 7B vs the cloud
  chain), decide whether free-text answers get the judge (`verify_claims`), spot-read some repaired steps, then bump
  `PROMPT_VERSION` (the switch already suffixes it) and regenerate the advice cache.
- (a) `rewrite` is rejected by the rule as written (borderline; see §2).
- (c) Groq `qwen/qwen3.8-27b`: 2 good dev runs (0.811, 0.831, 26/28 answered, 0 unsupported) but inconclusive by rule;
  run `PYTHONPATH=. .venv/bin/python logs/f2_groq_qwen.py eval gq38_r3_dev` + `kb judge-answers --tag gq38_r3_dev`
  after the token window frees, then decide. Mind its 1 000 output tokens/minute limit.

## 8. Files

- Code (opt-in only): `kb/advisor.py` (`STEP_REPAIR`, `REWRITE_PROMPT`, `SELFCHECK_PROMPT`, `Advisor._check`,
  `verdict_steps`, `repair_steps`), `kb/answer_eval.py` (`repair_answers`, shared `_summary`, `_section_texts`,
  `_row_sources`), `kb/cli.py` (`repair-answers`). Tests: `tests/test_step_repair.py` (7, hermetic, scripted LLM).
- Experiment scripts: `logs/f2_chain.sh`, `logs/f2_rules.py`, `logs/f2_groq_qwen.py`, `logs/f2_groq_chain.sh`.
- Reports: `answer_eval_p5q7_r{1,2,3}_dev_repA`, `…_repB`, `answer_eval_p5q7_r1_heldout`, `…_heldout_repB`,
  `answer_eval_p5q7_r{1,3}_dev_noisectl`, `answer_eval_p5q7_r2_dev_noisectl` (failed judge, not a result),
  `answer_eval_p5q7_r2_dev_noisectl2`, `answer_eval_gq38_r{1,2}_dev` (+ `answer_review_*.csv` from eval-answers).
