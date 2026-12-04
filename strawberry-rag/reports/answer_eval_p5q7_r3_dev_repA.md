# Answer-layer evaluation

Run 2026-11-09T20:13:10+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 24/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 119 |
| steps_dropped_by_validator | 3 |
| drop_rate | 0.025 |
| latency_median_s | 2.2 |
| latency_max_s | 3.84 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

Repair pass `rewrite` (writer `local-ollama@qwen2.5:7b`) over `answer_eval_p5q7_r3_dev`: answers 24, flagged 21, rewritten 4, same_text 12, dropped 1, kept_original 4, unavailable 0, lost_answer 0.

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:16:05+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 24 | 88 | 16 | 5 | 0.807 |

Partial steps (what the judge says the source does not cover):
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries, with straw-colored, large and hollow seeds. _(judge: The text states that lygus bugs cause irregularly shaped, cat-faced strawberries and straw-colored, large and hollow seeds, but it does not specify that the seeds are 'large and hollow' in the context of lygus bug damage.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **What damage do aphids cause on strawberry plants?** — Insecticide applications may be necessary in Southern California if spring weather is conducive to aphid development, but are rarely needed in Central Coast fie _(judge: The cited text states that insecticide applications may be necessary in Southern California and occasionally in Central Coast fields, but the claim specifies 'rarely needed in Central Coast fields' which is a stronger statement than the…)_
- **Which natural enemies help control aphids?** — Regularly check plants, especially the undersides of leaves, for aphids and natural enemies at least twice a week, especially in late spring when temperatures a _(judge: The text advises checking plants regularly for aphids and natural enemies, but does not specify a frequency of 'at least twice a week' or a temperature range of '65°-80°F'.)_
- **How do I keep slugs from damaging ripe strawberries?** — Use raised beds with proper drainage and copper barriers to prevent slugs from entering. _(judge: The text mentions raised beds and copper barriers but does not explicitly state they prevent slugs from entering.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface to determine the treatment threshold. _(judge: The text states to count 10 thrips per blossom when flowers are shaken onto a dark surface, but it does not specify this as the treatment threshold. The threshold is conditional on further sampling methods.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for cyclamen mites. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as a specific action for cyclamen mites alone.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring, especially late in the day or evening. _(judge: The cited text advises using insecticidal baits or spot treatments if damage is occurring, but it does not specify the timing of application as late in the day or evening.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender and white, with 12 pairs of legs and a pair of antennae. _(judge: The text states 10 to 12 pairs of legs, not exactly 12 pairs.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small deep holes in strawberries and distinguishes them from slug damage by the absence of slime trails, but it does not specify 'small, deep holes' or explicitly mention 'strawberry fruit'.)_
- **How do root weevils damage strawberry plants?** — Look for wilting, stunted, or reddish plants, and examine roots for C-shaped grubs to confirm root weevil larvae presence. _(judge: The text mentions examining roots for C-shaped grubs but does not specify reddish plants as a symptom.)_
- **How do nematodes affect strawberries and how can they be managed?** — Nematodes can cause plant stress and reduce yields, especially in organic fields where fumigants are not used. _(judge: The cited text mentions that nematodes can cause plant stress and reduce yields, but it does not specifically state this is more common in organic fields where fumigants are not used.)_
- **How do nematodes affect strawberries and how can they be managed?** — Consider biological control methods, though preliminary research did not show success for root beetle larvae control. _(judge: The cited text mentions biological control methods but notes that preliminary research did not show success for control of beetle larvae infesting strawberry roots, not specifically nematodes.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are about 1/3 to 3/4 inch long and have a convex or half-domed shape. _(judge: The text states sowbugs are 1/3 to 3/4 inch long and have a convex or half-domed shape, but it does not specify the exact range of 1/3 to 3/4 inch for sowbugs alone, as pillbugs are also included in this description.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, specifically meadow spittlebugs (Phalaenus spumarius). _(judge: The cited text confirms that spittlebugs produce spittle, but it does not specify that the spittle is produced by meadow spittlebugs (Phalaenus spumarius) specifically.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Monitor for nymphs and adults by looking for spittle masses and feeding damage on the stems and leaves. _(judge: The cited text mentions looking for spittle masses to monitor for nymphs and adults, but it does not explicitly mention monitoring for feeding damage on stems and leaves.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Once established on perennials, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are applied that kill the predators. _(judge: The cited text does not provide information about the indefinite reproduction and biological control of predatory mites on perennials without further augmentation, nor does it mention the specific condition of nonselective insecticides killing the predators.)_
- **local-ollama@qwen2.5:7b** — Monitor for signs of feeding such as irregular holes in leaves, especially on older leaves. _(judge: The cited text does not mention monitoring for feeding signs such as irregular holes in leaves.)_
- **local-ollama@qwen2.5:7b** — Encourage natural enemies by avoiding broad-spectrum insecticides and using selective miticides if necessary. _(judge: The cited text does not mention spittlebugs or their natural enemies; it discusses spider mites and their natural enemies.)_
- **local-ollama@qwen2.5:7b** — If chemical control is needed, use a selective insecticide with a mode of action different from previous applications to avoid resistance. _(judge: The cited text discusses treating spider mites with selective miticides, not spittlebugs with insecticides.)_
- **local-ollama@qwen2.5:7b** — No specific threshold is given for treating spittlebugs, so spot treat if the population is large and causing significant damage. _(judge: The cited text does not provide a specific threshold for treating spittlebugs or recommend spot treatment based on damage levels.)_
