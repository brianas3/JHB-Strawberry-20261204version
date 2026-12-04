# Answer-layer evaluation

Run 2026-10-23T16:11:53+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 20/20 |
| in_scope_right_pest_cited | 20/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 108 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 6.6 |
| latency_max_s | 10.55 |

## Wrong or failed items


## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-23T16:15:02+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 20 | 72 | 19 | 2 | 0.774 |

Unsupported steps:
- **local-ollama** — Check your plants regularly for aphids—at least twice a week when plants are growing rapidly—in order to catch infestations early, so you can knock or hose them off or prune them out. _(judge: The cited text does not mention checking plants at least twice a week when plants are growing rapidly; it only mentions checking regularly and catching infestations early.)_
- **local-ollama** — Monitor newly unfolding leaves for signs of infestation. _(judge: The cited text does not mention monitoring newly unfolding leaves specifically.)_
