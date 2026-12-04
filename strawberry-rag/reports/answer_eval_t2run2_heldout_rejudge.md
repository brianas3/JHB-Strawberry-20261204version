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

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-25T03:06:01+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 14 | 41 | 8 | 0 | 0.837 |

Partial steps (what the judge says the source does not cover):
- **How do I tell aphid damage apart from other problems on strawberry lea** — Monitor leaves for aphids by taking weekly samples in Southern California when the first leaf is fully expanded. _(judge: The text states to start taking weekly samples when the first leaf is fully expanded, but it does not specify that this applies only to Southern California.)_
- **How do I tell aphid damage apart from other problems on strawberry lea** — Check for aphid presence by counting the number of aphids on newly unfolded leaves. Apply insecticidal soap if the average is 10 aphids per leaf. _(judge: The text mentions counting aphids on newly unfolded leaves and applying insecticidal soap if the average is 10 per leaf, but this is specific to the Central Coast, not Southern California.)_
- **What should organic growers use against slugs?** — Use iron phosphate baits like Sluggo and Slug Magic, which are labeled for organic systems. _(judge: The text states that some formulations of iron phosphate baits are labeled for organic systems, but it does not specify that all formulations of Sluggo and Slug Magic are labeled for organic systems.)_
- **How do cyclamen mites spread between strawberry plants?** — Monitor newly unfolding leaves and spray the area of the field where infestation is expected when densities of one cyclamen mite in 10 leaves are found. _(judge: The cited text mentions monitoring newly unfolding leaves and spraying when densities of one cyclamen mite in 10 leaves are found, but it does not specify the exact spray product or timing as claimed.)_
- **What does garden symphylan damage look like on strawberries?** — Garden symphylans feed on roots of many crops and weeds, which can retard plant growth. _(judge: The cited text supports that symphylans feed on roots of many crops and weeds and may slow plant growth, but it does not mention garden symphylans specifically or explicitly state that it retards plant growth.)_
- **What does garden symphylan damage look like on strawberries?** — Use bait traps with carrots or potatoes to detect symphylans. Cut the bait in half and place it in shallow holes, covering with a pot. Check for evidence of sym _(judge: The cited text provides instructions for detecting symphylans using bait traps but does not specify the use of a pot to cover the bait. The claim adds this detail which is not in the cited text.)_
- **What do root weevil adults look like?** — Root weevil adults are brown and about 0.40 inches (10 mm) long. _(judge: The cited text does not specify the color or size of root weevil adults, but it mentions hoplia beetles which are brown and 0.40 inches (10 mm) long.)_
- **What do root weevil adults look like?** — Adults cannot fly and are nearly all female. _(judge: The cited text states that adults cannot fly and are nearly all females, but this is specifically mentioned for root beetles and not all weevils.)_

Unsupported steps:
