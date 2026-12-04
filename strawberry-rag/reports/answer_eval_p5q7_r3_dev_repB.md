# Answer-layer evaluation

Run 2026-11-09T20:13:47+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 24/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 116 |
| steps_dropped_by_validator | 3 |
| drop_rate | 0.025 |
| latency_median_s | 2.2 |
| latency_max_s | 3.84 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

Repair pass `selfcheck` (writer `local-ollama@qwen2.5:7b`) over `answer_eval_p5q7_r3_dev`: answers 24, flagged 25, rewritten 16, same_text 4, dropped 4, kept_original 1, unavailable 0, lost_answer 0.

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:16:10+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 24 | 93 | 12 | 1 | 0.877 |

Partial steps (what the judge says the source does not cover):
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries, with straw-colored, large and hollow seeds, which are a good indication of damage. _(judge: The text states that straw-colored, large and hollow seeds are a good indication of lygus bug damage, but it does not specify that the seeds are always large and hollow.)_
- **Which natural enemies help control aphids?** — Regularly check plants, especially the undersides of leaves, for aphids and natural enemies at least twice a week, particularly in late spring when temperatures _(judge: The cited text suggests checking plants regularly for aphids, but does not specify a frequency of 'at least twice a week' or a temperature range of '65°-80°F'.)_
- **How do I keep slugs from damaging ripe strawberries?** — Use raised beds with proper drainage and place copper barriers around the box to keep slugs from crawling in. _(judge: The text mentions raised beds and copper barriers but does not specify placing copper barriers around the box to keep slugs from crawling in.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface and consider spraying only if this threshold is exceeded. _(judge: The text states the threshold of 10 thrips per blossom but does not specify the method of shaking flowers onto a dark surface as the only method.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for cyclamen mites. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as a specific action for cyclamen mites alone.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring, especially late in the day or evening. _(judge: The cited text advises using insecticidal baits or spot treatments if damage is occurring, but it does not specify applying them late in the day or evening.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender and white, they have 10 to 12 pairs of legs and a pair of antennae. _(judge: The cited text provides additional details about symphylans' behavior and habitat that are not mentioned in the claim.)_
- **How do earwigs damage strawberry fruit?** — Earwig feeding results in small deep holes in the fruit that can only be distinguished from slug damage by the absence of slime. _(judge: The text states earwigs cause small deep holes in fruit but does not specify that these holes can only be distinguished from slug damage by the absence of slime.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The text describes loopers as having several white stripes down their backs, not specifically a narrow white stripe along each side and several narrow lines down the back.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for signs of feeding such as irregular holes in leaves. _(judge: The text mentions irregular holes in leaves but does not specify this as the only sign of feeding.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are about 1/3 to 3/4 inch long and have a convex or half-domed shape. _(judge: The text states sowbugs are 1/3 to 3/4 inch long and have a convex or half-domed shape, but it does not specify that this applies only to sowbugs, not pillbugs.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Monitor for nymphs and adults by looking for spittle masses produced by spittlebugs, specifically meadow spittlebugs (Phalaenus spumarius), and feeding damage o _(judge: The text mentions spittle masses and feeding damage but does not specify meadow spittlebugs (Phalaenus spumarius) exclusively.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Consider biological control methods, as preliminary research did not show success for controlling beetle larvae infesting strawberry roots. _(judge: The cited text does not mention any preliminary research on biological control methods for beetle larvae infesting strawberry roots.)_
