# Answer-layer evaluation

Run 2026-10-24T12:32:06+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 19/20 |
| in_scope_right_pest_cited | 19/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 94 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 4.1 |
| latency_max_s | 10.97 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T12:34:23+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 19 | 63 | 19 | 2 | 0.75 |

Unsupported steps:
- **local-ollama** — Once established on perennials, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are applied that kill the predators. _(judge: The cited text does not provide information about the indefinite reproduction and biological control of predatory mites on perennials without further augmentation.)_
- **local-ollama** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text does not specify a frequency of checking for aphids as 'at least twice a week' when plants are growing rapidly.)_
