# Answer-layer evaluation

Run 2026-10-24T04:16:26+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 15/15 |
| in_scope_right_pest_cited | 15/15 |
| in_scope_expected_category | 11/12 |
| out_of_scope_declined | 8/8 |
| llm_unavailable | 0 |
| steps_kept | 66 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 3.9 |
| latency_max_s | 6.38 |

## Wrong or failed items

- **local-ollama** — What should organic growers use against slugs?: expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T04:18:04+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 15 | 53 | 9 | 0 | 0.855 |

Unsupported steps:
