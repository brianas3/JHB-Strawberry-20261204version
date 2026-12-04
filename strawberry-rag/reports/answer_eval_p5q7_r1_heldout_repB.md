# Answer-layer evaluation

Run 2026-11-09T20:18:33+00:00 on `eval/answer_queries_heldout.yaml`.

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

Repair pass `selfcheck` (writer `local-ollama@qwen2.5:7b`) over `answer_eval_p5q7_r1_heldout`: answers 14, flagged 15, rewritten 6, same_text 8, dropped 0, kept_original 1, unavailable 0, lost_answer 0.

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:19:49+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 14 | 46 | 12 | 0 | 0.793 |

Partial steps (what the judge says the source does not cover):
- **Which natural enemies attack spider mites in strawberry fields?** — Phytoseiulus persimilis, Neoseiulus californicus, and Phytoseiulus macropilus are predatory mites that can naturally control spider mite populations. _(judge: The text mentions Phytoseiulus persimilis, Neoseiulus californicus, and Phytoseiulus macropilus as predatory mites but does not explicitly state they control spider mite populations naturally. It only suggests they can maintain populations…)_
- **Which natural enemies attack spider mites in strawberry fields?** — Minute pirate bugs (Orius tristicolor) are also effective in controlling spider mites. _(judge: The text mentions minute pirate bugs (Orius tristicolor) as natural enemies of mites but does not specify their effectiveness in controlling spider mites.)_
- **Which natural enemies attack spider mites in strawberry fields?** — Lady beetles, specifically the spider mite destroyer (Stethorus spp.), can prey on spider mites. _(judge: The text mentions a small, black lady beetle (spider mite destroyer, Stethorus spp.) as a natural enemy of mites but does not specify its effectiveness in controlling spider mites.)_
- **Which natural enemies attack spider mites in strawberry fields?** — Green lacewings (Chrysopa spp.) and brown lacewings (Hemerobius spp.) can also help control spider mites. _(judge: The text lists green lacewings (Chrysopa spp.) and brown lacewings (Hemerobius spp.) as natural enemies of mites but does not specify their effectiveness in controlling spider mites.)_
- **How do I tell aphid damage apart from other problems on strawberry lea** — Monitor for natural enemies such as lady beetles, lacewings, and syrphid fly larvae, and consider releasing lacewings if aphid numbers are high. _(judge: The cited text mentions monitoring for natural enemies and releasing lacewings, but does not specify it as a last resort after biological control options.)_
- **How do I tell aphid damage apart from other problems on strawberry lea** — Apply insecticidal soap if aphid numbers reach an average of 10 per leaf, but use this as a last resort after biological control options have been exhausted. _(judge: The cited text specifies applying insecticidal soap if aphid numbers reach an average of 10 per leaf but does not mention using it as a last resort after biological control options.)_
- **What should organic growers use against slugs?** — Use iron phosphate baits like Sluggo and Slug Magic, which are labeled for organic use in some formulations. _(judge: The text states that some formulations of iron phosphate baits are labeled for organic use, but it does not specify that Sluggo and Slug Magic are labeled for organic use in all formulations.)_
- **How do cyclamen mites spread between strawberry plants?** — Monitor newly unfolding leaves and spray the area of the field where infestation is expected when densities of one cyclamen mite in 10 leaves are found using AB _(judge: The cited text supports the monitoring and spraying recommendations but does not specify the exact rates and products mentioned in the claim.)_
- **What insecticides control leafrollers in strawberries?** — Apply Diazinon at a rate of 12.75 fl oz per 100 gallons of water. The REI is 72 hours and the PHI is 5 days. _(judge: The text states the correct rate and PHI for Diazinon, but the REI is 72 hours, not 4 hours as claimed.)_
- **What insecticides control leafrollers in strawberries?** — Spray Spinosoram at a rate of 6–10 fl oz per acre. The REI is 4 hours and the PHI is 1 day. Rotate with other insecticides to avoid resistance. _(judge: The text states the correct rate, REI, and PHI for Spinetoram, but the claim adds the advice to rotate with other insecticides, which is not explicitly stated.)_
- **How do I prevent nematode problems before planting strawberries?** — Use certified planting stock (produced in fumigated fields) and treat with hot water. _(judge: The text mentions using certified planting stock and hot water treatment but does not combine them in one statement.)_
- **How do I prevent nematode problems before planting strawberries?** — Use drip irrigation to manage water and prevent diseases and insect problems. _(judge: The text mentions that drip irrigation helps prevent diseases and insect problems but does not specify it as a primary method for managing water.)_

Unsupported steps:
