# Answer-layer evaluation

Run 2026-10-23T15:15:12+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 20/20 |
| in_scope_right_pest_cited | 20/20 |
| in_scope_expected_category | 9/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 92 |
| steps_dropped_by_validator | 2 |
| drop_rate | 0.021 |
| latency_median_s | 6.0 |
| latency_max_s | 10.27 |

## Wrong or failed items

- **local-ollama** — What is the treatment threshold for western flower thrips?: expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-23T15:18:03+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 20 | 66 | 14 | 1 | 0.815 |

Unsupported steps:
- **local-ollama** — Monitor newly unfolding leaves for signs of infestation. _(judge: The cited text does not mention monitoring newly unfolding leaves specifically; it only mentions monitoring the rest of the field if damage symptoms are observed.)_
