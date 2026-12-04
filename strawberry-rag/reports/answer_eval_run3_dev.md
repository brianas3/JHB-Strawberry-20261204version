# Answer-layer evaluation

Run 2026-10-24T04:11:11+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 20/20 |
| in_scope_right_pest_cited | 20/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 105 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.009 |
| latency_median_s | 4.5 |
| latency_max_s | 7.27 |

## Wrong or failed items


## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T04:13:40+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 20 | 66 | 20 | 1 | 0.759 |

Unsupported steps:
- **local-ollama** — Choose resistant plants such as lavender, rosemary, and sage for areas where slugs are dense. _(judge: The text suggests choosing plants that are not attractive to snails and slugs for areas where they are dense, but it does not specify lavender, rosemary, and sage as resistant plants.)_
