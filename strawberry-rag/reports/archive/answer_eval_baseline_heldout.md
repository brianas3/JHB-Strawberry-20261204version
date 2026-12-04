# Answer-layer evaluation

Run 2026-10-23T16:18:09+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 15/15 |
| in_scope_right_pest_cited | 15/15 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 7/8 |
| llm_unavailable | 0 |
| steps_kept | 63 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 5.3 |
| latency_max_s | 12.81 |

## Wrong or failed items

- **local-ollama** — How do I get my strawberry plants to produce more runners?: status answered (expected not_found)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-23T16:20:11+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 16 | 48 | 12 | 3 | 0.762 |

Unsupported steps:
- **local-ollama** — Inspect leaves for yellowing and curled leaves, which can be caused by aphids or other pests. _(judge: The cited text does not mention yellowing and curled leaves as signs of aphid infestation.)_
- **local-ollama** — Control weeds and manage crop rotation to disrupt thrips populations. _(judge: The cited text does not mention controlling weeds or managing crop rotation to disrupt thrips populations.)_
- **local-ollama** — Root weevil adults are brown and about 0.40 inches (10 mm) long. _(judge: The cited text does not specify the color or size of root weevil adults, only of hoplia beetles.)_
