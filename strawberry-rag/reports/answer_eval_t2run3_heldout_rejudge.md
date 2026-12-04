# Answer-layer evaluation

Run 2026-10-24T13:01:17+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 14/15 |
| in_scope_right_pest_cited | 14/15 |
| in_scope_expected_category | 10/11 |
| out_of_scope_declined | 8/8 |
| llm_unavailable | 0 |
| steps_kept | 57 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.017 |
| latency_median_s | 1.8 |
| latency_max_s | 3.02 |

## Wrong or failed items

- **local-ollama** — What should organic growers use against slugs?: expected category missing
- **local-ollama** — What cultural practices reduce whitefly problems in strawberries?: status not_found (expected answered); expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T13:02:04+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 14 | 39 | 11 | 1 | 0.765 |

Unsupported steps:
- **local-ollama** — Keep earwigs out of stone fruit trees with a band of sticky substance such as Tanglefoot around the trunk. _(judge: The cited text does not mention using a band of sticky substance around the trunk of stone fruit trees to keep earwigs out.)_

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-25T03:08:09+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 14 | 40 | 10 | 1 | 0.784 |

Partial steps (what the judge says the source does not cover):
- **Which natural enemies attack spider mites in strawberry fields?** — Phytoseiulus persimilis, Neoseiulus californicus, and Phytoseiulus macropilus are natural enemies that can help control spider mite populations. _(judge: The text mentions Phytoseiulus persimilis, Neoseiulus californicus, and Phytoseiulus macropilus as natural enemies but does not explicitly state they help control spider mite populations. It only mentions their presence and effectiveness…)_
- **Which natural enemies attack spider mites in strawberry fields?** — Minute pirate bugs, spider mite destroyers (Stethorus spp.), and rove beetles (Oligota oviformis) are also effective natural enemies against spider mites. _(judge: The text lists minute pirate bugs, spider mite destroyers, and rove beetles as natural enemies but does not explicitly state they are effective against spider mites.)_
- **How do I tell aphid damage apart from other problems on strawberry lea** — Take weekly samples by removing the oldest trifoliate leaf and checking for aphids. Apply insecticide if 30% of leaves are infested. _(judge: The cited text mentions taking weekly samples and applying insecticide if 30% of leaves are infested, but it specifies this for Southern California and not universally.)_
- **What should organic growers use against slugs?** — Use iron phosphate baits like Sluggo and Slug Magic, which are labeled for organic use. _(judge: The text states that iron phosphate baits like Sluggo and Slug Magic are safer and some formulations are labeled for organic use, but it does not specify all formulations are labeled for organic use.)_
- **How do cyclamen mites spread between strawberry plants?** — Monitor newly unfolding leaves and spray the area of the field where infestation is expected when densities of one cyclamen mite in 10 leaves are found. _(judge: The cited text mentions monitoring newly unfolding leaves and spraying the area of the field when densities of one cyclamen mite in 10 leaves are found, but it does not specify the exact spray product or timing.)_
- **When should I check strawberries for corn earworm eggs?** — Treat if unparasitized eggs are found in the strawberry field. _(judge: The cited text suggests considering spraying if unparasitized eggs are found, but it does not state to treat definitively.)_
- **How can I reduce earwig numbers around my strawberries?** — Reduce moisture by drip irrigating where possible. _(judge: The cited text mentions reducing moisture by drip irrigating, but it is not specifically cited in the provided excerpt.)_
- **What insecticides control leafrollers in strawberries?** — Apply spinosad (Entrust, Success) at 1.25–2 oz or 4–6 fl oz per acre, respectively, with a REI of 4 hours and PHI of 1 day. Rotate to an insecticide with a diff _(judge: The text supports the rate and timing but does not mention rotating to a different mode of action after two applications.)_
- **How do I prevent nematode problems before planting strawberries?** — Use drip irrigation to prevent diseases and insect problems. _(judge: The cited text states that drip irrigation helps prevent diseases and insect problems, but it does not specify the use of drip irrigation to prevent diseases and insect problems exclusively.)_
- **What do root weevil adults look like?** — Root weevil adults are brown and about 0.40 inches (10 mm) long. _(judge: The cited text does not specify the color or size of root weevil adults, only that hoplia beetles are brown and 0.40 inches (10 mm) long.)_

Unsupported steps:
- **local-ollama** — Keep earwigs out of stone fruit trees with a band of sticky substance such as Tanglefoot around the trunk. _(judge: The cited text does not mention using a band of sticky substance around the trunk of stone fruit trees.)_
