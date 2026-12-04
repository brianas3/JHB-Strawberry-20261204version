# Answer-layer evaluation

Run 2026-10-25T02:51:47+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama@qwen2.5:14b |
|---|---|
| model | qwen2.5:14b |
| in_scope_answered | 14/15 |
| in_scope_right_pest_cited | 14/15 |
| in_scope_expected_category | 10/11 |
| out_of_scope_declined | 6/8 |
| llm_unavailable | 0 |
| steps_kept | 57 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 5.5 |
| latency_max_s | 16.94 |

## Wrong or failed items

- **local-ollama@qwen2.5:14b** — What should organic growers use against slugs?: expected category missing
- **local-ollama@qwen2.5:14b** — What cultural practices reduce whitefly problems in strawberries?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:14b** — How often should I irrigate strawberries in summer?: status answered (expected not_found)
- **local-ollama@qwen2.5:14b** — How do I get my strawberry plants to produce more runners?: status answered (expected not_found)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-25T02:53:30+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:14b | 16 | 56 | 3 | 0 | 0.949 |

Partial steps (what the judge says the source does not cover):
- **What should organic growers use against slugs?** — Use iron phosphate baits such as Sluggo or Slug Magic, which are acceptable for organic systems. _(judge: The text mentions that iron phosphate baits, such as Sluggo and Slug Magic, are safer and acceptable for organic systems, but it does not explicitly state that all such baits are acceptable for organic systems.)_
- **What do root weevil adults look like?** — Root weevils are dark and dull colored, mostly blackish, brown, or gray, and are about 1/8 to 2/5 inch long. _(judge: The cited text states that many species are dark and dull colored, mostly blackish, brown, or gray, and are about 1/8 to 2/5 inch long, but not specifically for root weevils.)_
- **How do I get my strawberry plants to produce more runners?** — Maintain plant vigor through proper soil preparation, irrigation, and fertilization to promote runner production. _(judge: The cited text mentions factors to promote plant vigor but does not specifically mention maintaining vigor to promote runner production.)_

Unsupported steps:
