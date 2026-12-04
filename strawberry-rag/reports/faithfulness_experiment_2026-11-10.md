# Faithfulness experiment — prompt ".7" for the local 7B writer (PLAN #9, option d)

Date: 2026-11-10 (night). Dev set only (`eval/answer_queries.yaml`: 28 in-scope + 10 out-of-scope questions).
Writer `local-ollama@qwen2.5:7b`, judge `local-ollama@qwen2.5:14b` (the `kb judge-answers` default), measured exactly
like the baseline. Only the local Ollama (:11435) was used. **Experiment only: not promoted.**

## 1. Baseline (prompt .5, recorded 2026-10-24)

`reports/answer_eval_variance_llm_q7_dev.md` over `answer_eval_llm_q7_r{1,2,3}_dev.json`. The per-run JSONs contain
`judged_steps` and `claims_judge.judge = local-ollama@qwen2.5:14b` (judge-answers writes into the same report).

| run | steps judged | supported | partial | unsupported | supported rate | in-scope answered | out-of-scope declined |
|---|---|---|---|---|---|---|---|
| r1 | 114 | 87 | 25 | 2 | 0.763 | 24/28 | 10/10 |
| r2 | 104 | 78 | 25 | 1 | 0.750 | 24/28 | 10/10 |
| r3 | 110 | 85 | 24 | 1 | 0.773 | 24/28 | 10/10 |
| mean | | | 24.7 | 1.3 | **0.762** (range 0.750–0.773) | 24 | 10 |

The same 4 in-scope questions were declined in all three runs (wrong declines): whiteflies control, spittlebug
damage, strawberry crown moth larvae, wireworm trapping.

## 2. What the judge objects to (baseline, 3 runs)

74 partial steps (25 + 25 + 24) and 4 unsupported steps. Each partial reason was read and put in one theme
(hand classification, one theme per step):

| theme | what the writer did | r1 | r2 | r3 | total |
|---|---|---|---|---|---|
| B. added ranking / judgement / framing | "most effective", "first signs", "can be distinguished by appearance", "not recommended as a first option", "options are limited", "can help control"; a description turned into an instruction | 5 | 7 | 4 | **16** |
| C. added descriptive detail | sizes, colours, leg counts, species names, an added adjective ("small"), a product name not in the text | 5 | 4 | 4 | **13** |
| A. added timing / frequency / condition | "at least twice a week", "especially at night", "late in the day", "late spring and early summer", "April" | 4 | 5 | 2 | **11** |
| D. merged or misattributed content | pest not named in the cited section, two sampling methods' thresholds merged, a recipe's quantities mixed, a qualifier changed ("rarely" vs "occasionally") | 3 | 3 | 5 | **11** |
| E. judge strictness / noise | the judge's own reason says the text states it, or it asks for a detail the step does not claim ("not the only or primary method") | 8 | 6 | 9 | **23** |

Unsupported (dropped) steps: 3 × the spittlebug question answered from a spider-mite/cutworm section (theme D),
1 × "at least twice a week" for aphids (theme A).

Verbatim examples (step — judge reason):

1. (A, r2) "Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early." — "The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly." (the same step appears in all 3 runs; unsupported in r1)
2. (A, r2) "Apply insecticidal baits or spot treatments if damage is noted, especially late in the day or evening." — "…the timing (late in the day or evening) is not specified in the cited text."
3. (B, r1) "Phytoseiulus persimilis is the most commonly used and effective for twospotted spider mite suppression." — "…does not explicitly state it is the most effective for twospotted spider mite suppression."
4. (B, r3) "Wilting, stunting, and reddening of plants are the first signs of root weevil damage." — "The text mentions wilting, stunting, and reddening as signs of damage but does not explicitly state they are the first signs."
5. (B, r3) "Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, which can be distinguished by their appearance." — "…does not explicitly state they can be distinguished by appearance." (also r1, r2)
6. (C, r1) "Pillbugs and sowbugs are distinguished by their seven pairs of legs and a hard, segmented covering. …" — "The text does not mention seven pairs of legs for pillbugs and sowbugs…"
7. (C, r1) "The foamy spittle is produced by spittlebugs, specifically meadow spittlebugs (Philaenus spumarius)." — "…does not specify the species as meadow spittlebugs (Philaenus spumarius)."
8. (D, r2) "Use a yeast-sugar-water mix … Mix 12 oz of water with 0.25 oz of baker's yeast … and transfer to a 500-ml Nalgene bottle…" — "…specifies transferring 3 to 4 fl oz of the liquid to the trap, not the entire 12 oz mix."
9. (E, r1/r2/r3) "Monitor newly unfolding leaves for damage symptoms." — "The cited text mentions monitoring newly unfolding leaves but does not specify this as the only or primary method of monitoring."
10. (E, r3) "Pillbugs and sowbugs … curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed." — "The text supports that pillbugs curl into a ball and sowbugs scurry away when disturbed, but it does not specify that sowbugs 'scurry away' as a defining characteristic." (in r1 the same claim was "not mentioned")

Reading: about a third of the partial verdicts (E) are judge noise that no writer prompt can fix. Of the
writer-caused themes, the two largest are **B (added judgements, 16)** and **C (added descriptive details, 13)**.
Theme A is already named in rule 3 of prompt .5 ("don't add your own frequencies, conditions…") and still happens.

## 3. Pre-registered variant and success rule (written before any .7 run)

**Variant ".7"** (`KB_PROMPT_VARIANT=.7`, `PROMPT_VERSION = "2026-10-24.7"`; `kb/advisor.py` experiment block). One
sentence is appended to rule 3; nothing else changes:

> Don't add rankings or judgements the text doesn't make ("most effective", "first sign", "not recommended",
> "can be distinguished"), nor sizes, colours, species names or "especially ..." details it doesn't give.

It targets themes B and C (and the "especially …" form of A).

**Runs:** 3 dev runs with the same command, queries and pace as the baseline (`kb eval-answers --providers
local-ollama@qwen2.5:7b`, default `--queries eval/answer_queries.yaml`, default `--pace 2.0`), each judged by
`kb judge-answers` (default judge `local-ollama@qwen2.5:14b`), then `kb answer-variance`. Cloud keys are blanked in
the run environment so no fallback can reach OpenRouter/Groq.

**Success rule (fixed in advance).** Keep ".7" as a *candidate* only if all hold:
1. its supported-rate mean over 3 runs is above the baseline mean (0.762), **and**
2. its run range does not overlap the baseline range 0.750–0.773 (i.e. its lowest run > 0.773), **and**
3. answered/declined is not worse: in-scope answered ≥ 24/28 in every run, no in-scope question declined that
   the baseline answered in all 3 runs (no new wrong declines), and out-of-scope declined = 10/10 in every run.

Otherwise ".7" is rejected. With fewer than 3 completed runs no "candidate" verdict is possible (reported as
incomplete). Held-out is **not** used tonight; it would be the one-time confirmation the owner decides on.

**Same-night control (added before any run, sanity check only).** The baseline is from 2026-10-24 and the code
has changed since (PLAN #2, #5, #8). If time allows after the .7 runs, 3 runs of prompt .5 are made tonight with
the same commands (tags `p5q7_r{1,2,3}_dev`, no env variant). The verdict above is decided against the recorded
baseline as specified; if the control's mean falls outside the recorded baseline range, the verdict is reported
as "not interpretable without re-baselining" instead of "candidate".

**Judge-failure policy (added 02:22 CST, after the .7 runs finished, before any re-judge and before the control).**
The judge call failed in two .7 runs: `p7q7_r3_dev` — the 14B judge hit Ollama's "token repeat limit" (HTTP 500)
on one answer, the router then cooled the only judge provider down and 21 of 23 answers stayed unverified
(supported 5, partial 1, unverified 106 → its 0.833 is not a measurement); `p7q7_r1_dev` — 1 of 23 answers
unverified. The baseline runs had all 23/24 answers checked. Uniform rule for every run (.7 and control): a run with
any answer whose claim status is `unverified` is re-judged once on a copy (`answer_eval_<tag>_rejudge.json/.md`, the
precedent of `t2run*_rejudge`), with the same `kb judge-answers` command and judge; the rejudged copy is the one
used, whatever its result. If the re-judge still leaves answers unverified, that is reported as is.

## 4. Runs (2026-11-10, CST)

Commands (sequential, `nohup bash logs/p7q7_run.sh > logs/p7q7_dev.log 2>&1 &`, started 01:49 after the e2e
acceptance run had written its `"report"` at 01:48; `GROQ_API_KEY=""`, `OPENROUTER_API_KEY=""` in the environment):

```
KB_PROMPT_VARIANT=.7 .venv/bin/python -m kb eval-answers --providers local-ollama@qwen2.5:7b --tag p7q7_r{1,2,3}_dev
KB_PROMPT_VARIANT=.7 .venv/bin/python -m kb judge-answers --tag p7q7_r{1,2,3}_dev          # judge local-ollama@qwen2.5:14b
.venv/bin/python -m kb answer-variance --tags p7q7_r1_dev,p7q7_r2_dev,p7q7_r3_dev --name p7_q7_dev
# same-night control, prompt .5 (no variant)
.venv/bin/python -m kb eval-answers --providers local-ollama@qwen2.5:7b --tag p5q7_r{1,2,3}_dev
.venv/bin/python -m kb judge-answers --tag p5q7_r{1,2,3}_dev
.venv/bin/python -m kb answer-variance --tags p5q7_r1_dev,p5q7_r2_dev,p5q7_r3_dev --name p5_q7_dev_1110
# judge-failure policy (logs/p7q7_rejudge.sh > logs/p7q7_rejudge.log): copies re-judged once
.venv/bin/python -m kb judge-answers --tag p7q7_r1_dev_rejudge
.venv/bin/python -m kb judge-answers --tag p7q7_r3_dev_rejudge
.venv/bin/python -m kb answer-variance --tags p7q7_r1_dev_rejudge,p7q7_r2_dev --name p7_q7_dev_judged2
```

The runs report `PROMPT_VERSION`-independent metrics; that the .7 runs used the .7 prompt follows from the env var
being set on the process that imports `kb.advisor` (checked: `KB_PROMPT_VARIANT=.7` → `2026-10-24.7`, rule present;
unset → `2026-10-24.5`, rule absent), and is visible in the steps: phrases named in the new rule ("most effective",
"first sign", "can be distinguished", "not recommended", "especially") occur in 17 of 328 .7 steps vs 32 of 361
baseline steps and 28 of 365 control steps (substring count over all kept steps, 3 runs each).

**Judge failure on .7.** The 14B judge loops on the .7 answer to "When should I spray for lygus bugs in
strawberries?" (Ollama HTTP 500 "token repeat limit reached") in r1 and r3, also on the re-judge. In r1 only that
answer stays unverified; in r3 the provider cooldown that follows leaves 21 of 23 answers unverified (6 steps
judged), so **`p7q7_r3_dev` has no usable supported rate** (its 0.833 in `answer_eval_variance_p7_q7_dev.md` is
from 6 steps and must not be read as a result). Only 2 .7 runs are judged.

## 5. Results

Per run (steps judged = supported + partial + unsupported; percentages of steps judged):

| run | in-scope answered | out-of-scope declined | steps kept | steps judged | supported | partial | unsupported | unverified | supported rate |
|---|---|---|---|---|---|---|---|---|---|
| baseline .5 `llm_q7_r1_dev` (10-24) | 24/28 | 10/10 | 125 | 114 | 87 (76.3%) | 25 (21.9%) | 2 (1.8%) | 11 | 0.763 |
| baseline .5 `llm_q7_r2_dev` | 24/28 | 10/10 | 115 | 104 | 78 (75.0%) | 25 (24.0%) | 1 (1.0%) | 11 | 0.750 |
| baseline .5 `llm_q7_r3_dev` | 24/28 | 10/10 | 121 | 110 | 85 (77.3%) | 24 (21.8%) | 1 (0.9%) | 11 | 0.773 |
| .7 `p7q7_r1_dev_rejudge` | 23/28 | 10/10 | 105 | 97 | 72 (74.2%) | 22 (22.7%) | 3 (3.1%) | 8 | 0.742 |
| .7 `p7q7_r2_dev` | 23/28 | 10/10 | 111 | 101 | 76 (75.2%) | 20 (19.8%) | 5 (5.0%) | 10 | 0.752 |
| .7 `p7q7_r3_dev(_rejudge)` | 23/28 | 10/10 | 112 | 6 ⚠ judge failed | — | — | — | 106 | — |
| control .5 `p5q7_r1_dev` (11-10) | 24/28 | 10/10 | 122 | 111 | 88 (79.3%) | 21 (18.9%) | 2 (1.8%) | 11 | 0.793 |
| control .5 `p5q7_r2_dev` | 23/28 ¹ | 10/10 | 123 | 111 | 82 (73.9%) | 26 (23.4%) | 3 (2.7%) | 12 | 0.739 |
| control .5 `p5q7_r3_dev` | 24/28 | 10/10 | 120 | 110 | 85 (77.3%) | 21 (19.1%) | 4 (3.6%) | 10 | 0.773 |

(`p7q7_r1_dev` before the re-judge: 71 / 23 / 3, 0.732.) ¹ not a decline: the spotted-wing drosophila question
ended `sources_only` (`llm_unavailable` 1, no valid step).

Summary:

| | baseline .5 (3 runs) | .7 (2 judged runs of 3) | control .5 tonight (3 runs) |
|---|---|---|---|
| supported rate, mean (range) | 0.762 (0.750–0.773) | 0.747 (0.742–0.752) | 0.768 (0.739–0.793) |
| partial, mean | 24.7 | 21 | 22.7 |
| unsupported, mean | 1.3 | 4 | 3 |
| in-scope answered | 24, 24, 24 | 23, 23, 23 | 24, 23¹, 24 |
| wrong declines (in-scope `not_found`) | 4, 4, 4 | 5, 5, 5 | 4, 4, 4 |
| out-of-scope declined | 10/10 × 3 | 10/10 × 3 | 10/10 × 3 |

Wrong declines: the baseline's 4 (whiteflies control, spittlebug damage, crown moth larvae, wireworm trapping)
stay in every .7 run, and .7 adds **"What can home gardeners do about strawberry crown moth?"** (answered in all 3
baseline and all 3 control runs, declined in all 3 .7 runs).

Variance reports: `reports/answer_eval_variance_p7_q7_dev.md` (includes the failed r3 judge),
`reports/answer_eval_variance_p7_q7_dev_judged2.md` (r1 re-judged + r2), `reports/answer_eval_variance_p5_q7_dev_1110.md`.

## 6. Verdict (pre-registered rule)

1. Supported mean above 0.762? **No**: 0.747 over the 2 judged runs (r3 unjudgeable; even 3 runs could not
   satisfy rule 2).
2. Range not overlapping 0.750–0.773 (lowest run > 0.773)? **No**: 0.742 and 0.752.
3. Answered/declined not worse? **No**: in-scope answered 23/28 in every run (baseline 24), one new wrong decline
   (home-garden crown moth). Out-of-scope 10/10 held.

**".7" is rejected.** The added rule did change the wording (fewer "most effective / first sign / especially"
phrases, ~4 fewer partial steps per run on fewer steps) but not the supported share; unsupported steps went up (3 and 5 vs 1–2),
it wrote fewer steps (105–112 vs 115–125) and it declined one more in-scope question. The same-night control
(mean 0.768, inside the recorded baseline range) confirms the 10-24 baseline is still a fair reference, so the
verdict is interpretable.

Side finding: the 14B judge can loop on a specific answer (Ollama "token repeat limit"), and in `kb judge-answers`
the provider cooldown that follows can leave the rest of a run unverified without a retry; any run with unverified
answers should be checked before its supported rate is read.

**Not promoted; the owner decides.** The live API never sets `KB_PROMPT_VARIANT`; `PROMPT_VERSION` for the live
prompt stays `2026-10-24.5`; no service was restarted; held-out was not used (a held-out confirmation would only be
needed if a variant were kept).
