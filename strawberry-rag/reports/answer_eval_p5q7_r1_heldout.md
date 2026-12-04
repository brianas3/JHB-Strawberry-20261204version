# Answer-layer evaluation

Run 2026-11-09T20:16:28+00:00 on `eval/answer_queries_heldout.yaml`.

| metric | local-ollama@qwen2.5:7b |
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
| latency_median_s | 5.3 |
| latency_max_s | 12.19 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — What should organic growers use against slugs?: expected category missing
- **local-ollama@qwen2.5:7b** — What cultural practices reduce whitefly problems in strawberries?: status not_found (expected answered); expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:17:21+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 14 | 41 | 15 | 0 | 0.732 |

Partial steps (what the judge says the source does not cover):
- **Which natural enemies attack spider mites in strawberry fields?** — Phytoseiulus persimilis, Neoseiulus californicus, and Phytoseiulus macropilus are predatory mites that can naturally control spider mite populations. _(judge: The text mentions Phytoseiulus persimilis, Neoseiulus californicus, and Phytoseiulus macropilus as predatory mites but does not explicitly state they control spider mite populations naturally. It only suggests they can be released to…)_
- **Which natural enemies attack spider mites in strawberry fields?** — Minute pirate bugs (Orius tristicolor) are also effective in controlling spider mites. _(judge: The text lists minute pirate bugs (Orius tristicolor) as natural enemies of mites but does not specify their effectiveness in controlling spider mites.)_
- **Which natural enemies attack spider mites in strawberry fields?** — Lady beetles, specifically the spider mite destroyer (Stethorus spp.), can prey on spider mites. _(judge: The text mentions a small, black lady beetle (spider mite destroyer, Stethorus spp.) as a natural enemy of mites but does not specify its effectiveness in controlling spider mites.)_
- **Which natural enemies attack spider mites in strawberry fields?** — Green lacewings (Chrysopa spp.) and brown lacewings (Hemerobius spp.) can also help control spider mites. _(judge: The text lists green lacewings (Chrysopa spp.) and brown lacewings (Hemerobius spp.) as natural enemies of mites but does not specify their effectiveness in controlling spider mites.)_
- **How do I tell aphid damage apart from other problems on strawberry lea** — Check for aphids by turning over the leaves and looking for pale green to yellow aphids with transverse striations and knobbed hairs, or globular melon aphids t _(judge: The text describes the appearance of strawberry aphids and melon aphids but does not specify the exact appearance of globular melon aphids or the presence of transverse striations and knobbed hairs on melon aphids.)_
- **How do I tell aphid damage apart from other problems on strawberry lea** — Monitor for natural enemies such as lady beetles, lacewings, and syrphid fly larvae, and consider releasing lacewings if aphid numbers are high. _(judge: The cited text mentions monitoring for natural enemies and releasing lacewings if aphid numbers are high, but it does not explicitly state to consider releasing lacewings as a last resort after biological control options have been…)_
- **How do I tell aphid damage apart from other problems on strawberry lea** — Apply insecticidal soap if aphid numbers reach an average of 10 per leaf, but use this as a last resort after biological control options have been exhausted. _(judge: The cited text specifies applying insecticidal soap if aphid numbers reach an average of 10 per leaf but does not explicitly state to use this as a last resort after biological control options have been exhausted.)_
- **What should organic growers use against slugs?** — Use iron phosphate baits like Sluggo and Slug Magic, which are labeled for organic use. _(judge: The text states that iron phosphate baits like Sluggo and Slug Magic are safer and some formulations are labeled for organic use, but it does not specify all formulations are labeled for organic use.)_
- **How do cyclamen mites spread between strawberry plants?** — Monitor newly unfolding leaves and spray the area of the field where infestation is expected when densities of one cyclamen mite in 10 leaves are found. _(judge: The cited text mentions monitoring newly unfolding leaves and spraying when densities of one cyclamen mite in 10 leaves are found, but it does not specify the exact spray product or timing details provided in the claim.)_
- **What does garden symphylan damage look like on strawberries?** — Use bait traps with carrots or potatoes to detect symphylans. Cut the bait in half, scratch the cut surface, and place it in shallow holes on moist soil, coveri _(judge: The cited text provides instructions for bait trapping symphylans but does not mention covering the bait with a pot. The claim adds this detail which is not in the cited text.)_
- **What insecticides control leafrollers in strawberries?** — Apply Diazinon at a rate of 12.75 fl oz per 100 gallons of water. The REI is 72 hours and the PHI is 5 days. _(judge: The rate and PHI are correct, but the REI is incorrect (72 hours, not 4 hours).)_
- **What insecticides control leafrollers in strawberries?** — Spray Spinosoram at a rate of 6–10 fl oz per acre. The REI is 4 hours and the PHI is 1 day. Rotate with other insecticides to avoid resistance. _(judge: The rate, REI, and PHI are correct, but the claim to rotate with other insecticides is not explicitly stated in the text.)_
- **How do thrips cause bronzing on strawberry fruit?** — Thrips feeding on strawberry blossoms causes the stigmas and anthers to turn brown and wither prematurely. _(judge: The cited text states that thrips feeding causes stigmas and anthers to turn brown and wither prematurely, but it does not specify that fertilization has not occurred, which is additional information not in the claim.)_
- **How do I prevent nematode problems before planting strawberries?** — Use planting stock produced in fumigated fields or treated with hot water. _(judge: The text mentions using certified planting stock produced in fumigated fields and hot water treatment, but it does not explicitly combine these methods as one recommendation.)_
- **How do I prevent nematode problems before planting strawberries?** — Use drip irrigation to manage water and prevent disease and insect problems. _(judge: The text mentions that drip irrigation helps prevent diseases and insect problems, but it does not specify 'to manage water and prevent disease and insect problems' as a combined recommendation.)_

Unsupported steps:
