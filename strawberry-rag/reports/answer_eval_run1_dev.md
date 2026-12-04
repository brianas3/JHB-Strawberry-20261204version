# Answer-layer evaluation

Run 2026-10-24T03:49:26+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 20/20 |
| in_scope_right_pest_cited | 20/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 110 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 4.8 |
| latency_max_s | 7.56 |

## Wrong or failed items


## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T03:52:00+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 20 | 71 | 20 | 2 | 0.763 |

Unsupported steps:
- **local-ollama** — Choose resistant plant varieties, such as those with highly scented foliage like lavender and rosemary. _(judge: The text mentions choosing plants with highly scented foliage like lavender and rosemary to avoid snails and slugs, but it does not specify this as a solution for strawberry plants.)_
- **local-ollama** — While biological control options are available, preliminary research did not show success using them for nematode control in strawberries. _(judge: The cited text mentions preliminary research on biological control for beetle larvae infesting strawberry roots, not for nematode control.)_
