# Answer-layer evaluation

Run 2026-11-09T18:17:04+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 112 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.009 |
| latency_median_s | 2.0 |
| latency_max_s | 3.69 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — What can home gardeners do about strawberry crown moth?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T18:17:17+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 23 | 5 | 1 | 0 | 0.833 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Once established, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are ap _(judge: The cited text does not explicitly state that predatory mites will provide indefinite biological control without further augmentation unless nonselective insecticides are applied. It only mentions that insecticides, miticides, and certain…)_
- **When should I spray for lygus bugs in strawberries?** — Apply a third spray at 799 degree-days after the first spray, targeting nymphs that emerge from both adults established in the field and those that have migrate _(judge: The cited text specifies the third treatment period is about 799 degree-days after the first spray, but it does not specify the exact timing relative to the first spray.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **How should I manage corn earworm on strawberries?** — Apply spinosad (Entrust) at 1.25–2 oz per acre with a REI of 4 hours and PHI of 1 day for most effective control of younger larvae. _(judge: The cited text specifies the application rate and PHI/REI for spinosad but does not mention the exact rate of 1.25–2 oz per acre.)_
- **What organic options are there for spider mite control?** — Release predatory mites such as Neoseiulus californicus, N. fallacis, and Amblyseius andersoni. _(judge: The text mentions the predatory mites but does not specify the exact species or the conditions for release.)_

Unsupported steps:

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T18:44:24+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 23 | 5 | 1 | 0 | 0.833 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Once established, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are ap _(judge: The cited text does not explicitly state that predatory mites will provide indefinite biological control without further augmentation, but it does mention that nonselective insecticides can kill the predators.)_
- **When should I spray for lygus bugs in strawberries?** — Apply a third spray at 799 degree-days after the first spray, targeting nymphs that emerge from both adults established in the field and those that have migrate _(judge: The cited text specifies the third treatment period is about 799 degree-days after the first spray, but it does not specify the exact timing relative to the first spray.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **How should I manage corn earworm on strawberries?** — Apply spinosad (Entrust) at 1.25–2 oz per acre with a REI of 4 hours and PHI of 1 day for most effective control of younger larvae. _(judge: The cited text specifies the application rate and PHI/REI for spinosad but does not mention the exact rate of 1.25–2 oz per acre.)_
- **What organic options are there for spider mite control?** — Release predatory mites such as Neoseiulus californicus, N. fallacis, and Amblyseius andersoni. _(judge: The text mentions the predatory mites but does not specify the exact species or the conditions for release.)_

Unsupported steps:
