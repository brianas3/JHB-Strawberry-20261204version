# Answer-layer evaluation

Run 2026-10-24T13:01:17+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 14/15 |
| in_scope_right_pest_cited | 14/15 |
| in_scope_expected_category | 10/11 |
| out_of_scope_declined | 8/8 |
| llm_unavailable | 0 |
| steps_kept | 57 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.017 |
| latency_median_s | 1.8 |
| latency_max_s | 3.02 |

## Wrong or failed items

- **local-ollama** — What should organic growers use against slugs?: expected category missing
- **local-ollama** — What cultural practices reduce whitefly problems in strawberries?: status not_found (expected answered); expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T13:02:04+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 14 | 39 | 11 | 1 | 0.765 |

Unsupported steps:
- **local-ollama** — Keep earwigs out of stone fruit trees with a band of sticky substance such as Tanglefoot around the trunk. _(judge: The cited text does not mention using a band of sticky substance around the trunk of stone fruit trees to keep earwigs out.)_
