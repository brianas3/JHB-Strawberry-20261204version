# Answer-layer evaluation

Run 2026-10-24T04:00:30+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 20/20 |
| in_scope_right_pest_cited | 20/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 103 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 4.2 |
| latency_max_s | 7.65 |

## Wrong or failed items


## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T04:02:56+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 20 | 63 | 21 | 0 | 0.75 |

Unsupported steps:
