# Answer-layer evaluation

Run 2026-10-24T12:37:24+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 14/15 |
| in_scope_right_pest_cited | 14/15 |
| in_scope_expected_category | 10/11 |
| out_of_scope_declined | 8/8 |
| llm_unavailable | 0 |
| steps_kept | 62 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.016 |
| latency_median_s | 3.6 |
| latency_max_s | 6.8 |

## Wrong or failed items

- **local-ollama** — What should organic growers use against slugs?: expected category missing
- **local-ollama** — What cultural practices reduce whitefly problems in strawberries?: status not_found (expected answered); expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T12:38:54+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 14 | 40 | 14 | 2 | 0.714 |

Unsupported steps:
- **local-ollama** — Monitor for spider mites by checking for webbing and stippling on the undersides of leaves, and for natural enemies by looking for their presence on the undersides of leaves. _(judge: The cited text does not provide specific instructions on how to monitor for spider mites or their natural enemies by checking for webbing, stippling, or the presence of natural enemies on the undersides of leaves.)_
- **local-ollama** — Keep earwigs out of stone fruit trees with a band of sticky substance such as Tanglefoot around the trunk. _(judge: The cited text does not mention using a band of sticky substance around the trunk of stone fruit trees.)_

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-25T03:03:33+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 14 | 42 | 12 | 2 | 0.75 |

Partial steps (what the judge says the source does not cover):
- **Which natural enemies attack spider mites in strawberry fields?** — Predatory mites such as Phytoseiulus persimilis, Neoseiulus californicus, and Phytoseiulus macropilus can naturally control spider mite populations. _(judge: The text mentions that Phytoseiulus persimilis, Neoseiulus californicus, and Phytoseiulus macropilus can naturally control spider mites, but it does not explicitly state that they can 'naturally control' spider mite populations in a…)_
- **How do I tell aphid damage apart from other problems on strawberry lea** — Monitor leaves for aphids, especially in late March, as aphid numbers usually peak during this time in Southern California. _(judge: The text states aphid numbers peak in late March in Southern California, but it does not specify monitoring in late March specifically.)_
- **What should organic growers use against slugs?** — Use iron phosphate baits like Sluggo and Slug Magic, which are labeled for organic systems. _(judge: The text states that some formulations of iron phosphate baits are labeled for organic systems, but it does not specify that all formulations of Sluggo and Slug Magic are labeled for organic use.)_
- **How do cyclamen mites spread between strawberry plants?** — Monitor newly unfolding leaves and spray the area of the field where infestation is expected when densities of one cyclamen mite in 10 leaves are found. _(judge: The cited text mentions monitoring newly unfolding leaves and spraying when densities of one cyclamen mite in 10 leaves are found, but it does not specify the exact spray product or timing.)_
- **Are there biological controls for armyworms in strawberries?** — Monitor young beet armyworms for parasitic wasps, specifically the ichneumonid parasitic wasp, Hyposoter exiguae. _(judge: The text mentions monitoring for Hyposoter exiguae but does not specify looking for the wasp specifically in young beet armyworms.)_
- **When should I check strawberries for corn earworm eggs?** — Treat if unparasitized eggs are found in the strawberry field. _(judge: The cited text suggests considering spraying if unparasitized eggs are found, but the claim states to treat, which is more definitive.)_
- **How can I reduce earwig numbers around my strawberries?** — Reduce moisture by drip irrigating where possible. _(judge: The cited text mentions reducing moisture by drip irrigating, but it is not specifically cited in the provided excerpt.)_
- **What insecticides control leafrollers in strawberries?** — Apply spinetoram (Radiant SC) at 6–10 fl oz per acre. REI is 4 hours, PHI is 1 day. Rotate to an insecticide with a different mode of action after two successiv _(judge: The text states the correct rate and REI/PHI for spinetoram (Radiant SC), but it specifies 'rotate to an insecticide with a different mode of action after two successive applications' for both spinetoram and spinosad, not just spinetoram.)_
- **What insecticides control leafrollers in strawberries?** — Handpick and destroy caterpillars when populations are high. _(judge: The text suggests handpicking and destroying caterpillars but does not specify when populations are high; it also mentions spot applications of Bacillus thuringiensis or spinosad when populations are high.)_
- **How do thrips cause bronzing on strawberry fruit?** — Bronzing is typically not economically significant and is often associated with hot temperatures from May through July. _(judge: The cited text states that Type I bronzing from thrips feeding is seldom economic, but it does not explicitly state that bronzing is typically not economically significant overall or that it is often associated with hot temperatures from…)_
- **How do I prevent nematode problems before planting strawberries?** — Use drip irrigation to prevent disease and insect problems. _(judge: The cited text states that drip irrigation helps prevent diseases and insect problems, but does not specifically mention disease and insect problems caused by nematodes.)_
- **What do root weevil adults look like?** — Root weevil adults are brown and about 0.40 inches (10 mm) long. _(judge: The text states that hoplia beetles are brown and 0.40 inches (10 mm) long, but does not specify the color or size of root weevil adults.)_

Unsupported steps:
- **local-ollama** — Monitor for spider mites by checking for webbing and stippling on the undersides of leaves, and for natural enemies by looking for their presence on the undersides of leaves. _(judge: The cited text does not provide specific instructions on how to monitor for spider mites or their natural enemies by checking for webbing, stippling, or the presence of natural enemies on the undersides of leaves.)_
- **local-ollama** — Keep earwigs out of stone fruit trees with a band of sticky substance such as Tanglefoot around the trunk. _(judge: The cited text does not mention using a band of sticky substance around the trunk of stone fruit trees.)_
