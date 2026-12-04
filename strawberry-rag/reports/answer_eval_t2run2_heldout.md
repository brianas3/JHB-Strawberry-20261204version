# Answer-layer evaluation

Run 2026-10-24T12:51:31+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 14/15 |
| in_scope_right_pest_cited | 14/15 |
| in_scope_expected_category | 10/11 |
| out_of_scope_declined | 8/8 |
| llm_unavailable | 0 |
| steps_kept | 62 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 2.8 |
| latency_max_s | 19.56 |

## Wrong or failed items

- **local-ollama** — What should organic growers use against slugs?: expected category missing
- **local-ollama** — What cultural practices reduce whitefly problems in strawberries?: status not_found (expected answered); expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T12:53:11+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 14 | 40 | 8 | 1 | 0.816 |

Unsupported steps:
- **local-ollama** — Root weevil adults are brown and about 0.40 inches (10 mm) long. _(judge: The cited text does not provide specific details about the color or size of root weevil adults.)_
