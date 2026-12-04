# Answer-layer evaluation

Run 2026-10-23T16:30:52+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 15/15 |
| in_scope_right_pest_cited | 15/15 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 8/8 |
| llm_unavailable | 0 |
| steps_kept | 69 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 5.4 |
| latency_max_s | 11.63 |

## Wrong or failed items


## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-23T16:33:44+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 15 | 49 | 15 | 1 | 0.754 |

Unsupported steps:
- **local-ollama** — Look for honeydew and sooty mold on fruit, which are signs of aphid activity. _(judge: The text does not mention honeydew and sooty mold as signs of aphid activity.)_
