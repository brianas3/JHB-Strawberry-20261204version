# Answer-layer evaluation

Run 2026-11-09T18:40:30+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 24/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 120 |
| steps_dropped_by_validator | 3 |
| drop_rate | 0.024 |
| latency_median_s | 2.2 |
| latency_max_s | 3.84 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T18:42:17+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 24 | 85 | 21 | 4 | 0.773 |

Partial steps (what the judge says the source does not cover):
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries, with straw-colored, large and hollow seeds. _(judge: The text states that lygus bugs cause irregularly shaped, cat-faced strawberries and straw-colored, large and hollow seeds, but it does not specify that the seeds are 'large' in comparison to normal seeds.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **What damage do aphids cause on strawberry plants?** — Insecticide applications may be necessary in Southern California if spring weather is conducive to aphid development, but are rarely needed in Central Coast fie _(judge: The cited text states that insecticide applications may be necessary in Southern California and occasionally in Central Coast fields, but the claim specifies 'rarely needed in Central Coast fields' which is a stronger statement than the…)_
- **Which natural enemies help control aphids?** — Regularly check plants, especially the undersides of leaves, for aphids and natural enemies at least twice a week, especially in late spring when temperatures a _(judge: The cited text suggests checking plants regularly for aphids, but does not specify a frequency of 'at least twice a week' or a temperature range of '65°-80°F'.)_
- **How do I keep slugs from damaging ripe strawberries?** — Slugs feed on ripe fruit and leaves, creating rough holes and ragged edges. _(judge: The text states slugs create rough holes in fruit and ragged holes in leaves, but does not specify ragged edges on fruit.)_
- **How do I keep slugs from damaging ripe strawberries?** — Use raised beds with proper drainage and copper barriers to prevent slugs from entering. _(judge: The text mentions raised beds and copper barriers but does not explicitly state using them together to prevent slugs.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface to determine the treatment threshold. _(judge: The text states to count 10 thrips per blossom when flowers are shaken onto a dark surface, but it does not specify this as the treatment threshold. The threshold is conditional on further sampling methods.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for cyclamen mites. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as a specific action for cyclamen mites alone.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring, especially late in the day or evening. _(judge: The cited text suggests using insecticidal baits or spot treatments if damage is occurring, but it does not specify applying them late in the day or evening.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender and white, with 12 pairs of legs and a pair of antennae. _(judge: The cited text states that garden symphylans are slender and white with 10 to 12 pairs of legs and a pair of antennae, but it does not specify exactly 12 pairs of legs.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries but does not specify that these holes can be distinguished from slug damage by the absence of slime trails.)_
- **How do root weevils damage strawberry plants?** — Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, which can be distinguished by their appearance and behavior. _(judge: The text mentions Fuller rose beetle, black vine weevil, and woods weevil but does not explicitly state they can be distinguished by appearance and behavior.)_
- **How do root weevils damage strawberry plants?** — Look for wilting, stunted, or reddish plants, and examine roots for C-shaped grubs to confirm root weevil larvae presence. _(judge: The text suggests examining roots for C-shaped grubs to confirm root weevil larvae presence, but it does not explicitly mention wilting, stunted, or reddish plants as indicators.)_
- **How do nematodes affect strawberries and how can they be managed?** — Nematodes can cause plant stress and reduce yields, especially in organic fields where fumigants are not used. _(judge: The cited text mentions that nematodes can cause plant stress and reduce yields, but it does not specifically state that this is more common in organic fields where fumigants are not used.)_
- **How do nematodes affect strawberries and how can they be managed?** — Consider biological control methods, though preliminary research did not show success for root beetle larvae control. _(judge: The cited text mentions biological control methods but also notes that preliminary research did not show success for control of beetle larvae infesting strawberry roots, which is not directly related to nematode control.)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The cited text describes loopers as having several white stripes down their backs, not a narrow white stripe along each side and several narrow lines down the back.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for signs of feeding such as irregular holes in leaves, especially on older leaves. _(judge: The cited text mentions signs of feeding such as irregular holes in leaves, but it does not specify that this is especially on older leaves.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Check for pillbugs and sowbugs in areas of decaying organic matter, especially near the soil surface. Monitor for signs of damage on strawberry fruits and lower _(judge: The cited text mentions that pillbugs and sowbugs feed on decaying plant material and can damage strawberries, but it does not specifically mention monitoring for signs of damage on strawberry fruits and lower leaves.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are about 1/3 to 3/4 inch long and have a flattened back, with a convex or half-domed shape. _(judge: The text states sowbugs are 1/3 to 3/4 inch long and have a convex back, but it does not specify a flattened back.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, specifically meadow spittlebugs (Phalaenus spumarius). _(judge: The text confirms that spittlebugs produce the foamy spittle, but it does not specify that meadow spittlebugs (Philaenus spumarius) are the only ones that do so.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Monitor for nymphs and adults by looking for spittle masses and feeding damage on the stems and leaves. _(judge: The text mentions looking for spittle masses to monitor nymphs and adults, but it does not explicitly mention feeding damage on stems and leaves.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Once established on perennials, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are applied that kill the predators. _(judge: The cited text does not provide information about the indefinite reproduction and biological control of predatory mites on perennials without further augmentation.)_
- **local-ollama@qwen2.5:7b** — Encourage natural enemies by avoiding broad-spectrum insecticides and using selective miticides if necessary. _(judge: The cited text does not mention spittlebugs or recommend encouraging natural enemies for them specifically.)_
- **local-ollama@qwen2.5:7b** — If chemical control is needed, use a selective insecticide with a mode of action different from previous applications to avoid resistance. _(judge: The cited text does not mention spittlebugs or recommend using selective insecticides for them specifically.)_
- **local-ollama@qwen2.5:7b** — No specific threshold is given for treating spittlebugs, so spot treat if the population is large and causing significant damage. _(judge: The cited text does not provide a specific threshold for treating spittlebugs or recommend spot treating based on population size and damage.)_
