# Answer-layer evaluation

Run 2026-10-23T13:38:13+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama | groq |
|---|---|---|
| model | qwen2.5:7b | openai/gpt-oss-120b |
| in_scope_answered | 20/20 | 19/20 |
| in_scope_right_pest_cited | 20/20 | 19/20 |
| in_scope_expected_category | 10/10 | 9/9 |
| out_of_scope_declined | 10/10 | 10/10 |
| llm_unavailable | 0 | 1 |
| steps_kept | 83 | 79 |
| steps_dropped_by_validator | 0 | 1 |
| drop_rate | 0.0 | 0.013 |
| latency_median_s | 4.8 | 2.8 |
| latency_max_s | 8.77 | 6.17 |

## Wrong or failed items

- **groq** — What organic options are there for spider mite control?: status sources_only (expected answered); expected category missing
