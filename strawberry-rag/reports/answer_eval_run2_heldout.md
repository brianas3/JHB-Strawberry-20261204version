# Answer-layer evaluation

Run 2026-10-24T04:05:33+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 15/15 |
| in_scope_right_pest_cited | 15/15 |
| in_scope_expected_category | 11/12 |
| out_of_scope_declined | 8/8 |
| llm_unavailable | 0 |
| steps_kept | 60 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.016 |
| latency_median_s | 4.0 |
| latency_max_s | 6.47 |

## Wrong or failed items

- **local-ollama** — What should organic growers use against slugs?: expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T04:07:06+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 15 | 43 | 12 | 1 | 0.768 |

Unsupported steps:
- **local-ollama** — Alternatively, use a yeast-sugar-water mix in a 500-ml Nalgene bottle with four 7/16-inch holes drilled into the lid. This mix is clear and can be used for several weeks without changing the liquid. _(judge: The text does not mention a 500-ml Nalgene bottle or specify the exact dimensions of the holes or the amount of liquid used.)_
