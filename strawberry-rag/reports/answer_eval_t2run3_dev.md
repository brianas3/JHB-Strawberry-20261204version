# Answer-layer evaluation

Run 2026-10-24T12:58:03+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 19/20 |
| in_scope_right_pest_cited | 19/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 91 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.011 |
| latency_median_s | 2.3 |
| latency_max_s | 18.36 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T12:59:18+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 19 | 63 | 16 | 0 | 0.797 |

Unsupported steps:
