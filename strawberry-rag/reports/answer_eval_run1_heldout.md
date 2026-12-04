# Answer-layer evaluation

Run 2026-10-24T03:54:37+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 15/15 |
| in_scope_right_pest_cited | 15/15 |
| in_scope_expected_category | 11/12 |
| out_of_scope_declined | 8/8 |
| llm_unavailable | 0 |
| steps_kept | 58 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.017 |
| latency_median_s | 3.9 |
| latency_max_s | 6.4 |

## Wrong or failed items

- **local-ollama** — What should organic growers use against slugs?: expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T03:56:02+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 15 | 40 | 12 | 0 | 0.769 |

Unsupported steps:
