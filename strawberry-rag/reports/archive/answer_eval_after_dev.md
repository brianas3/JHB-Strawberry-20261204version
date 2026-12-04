# Answer-layer evaluation

Run 2026-10-23T16:24:26+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 20/20 |
| in_scope_right_pest_cited | 20/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 112 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 6.2 |
| latency_max_s | 11.58 |

## Wrong or failed items


## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-23T16:27:48+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 20 | 77 | 20 | 1 | 0.786 |

Unsupported steps:
- **local-ollama** — If a chemical treatment is necessary, consider using ACETAMIPRID (Assail 70WP) at 0.8–1.7 oz per acre, or PYRETHRIN (PyGanic 1.4EC) at 16–64 oz per acre. _(judge: The cited text does not provide specific recommendations for using ACETAMIPRID or PYRETHRIN at the rates mentioned in the claim.)_
