# Answer-layer evaluation

Run 2026-11-09T20:10:38+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 11/11 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 1 |
| steps_kept | 122 |
| steps_dropped_by_validator | 2 |
| drop_rate | 0.016 |
| latency_median_s | 2.1 |
| latency_max_s | 3.94 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I monitor spotted-wing drosophila in my strawberry field?: status sources_only (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

Repair pass `selfcheck` (writer `local-ollama@qwen2.5:7b`) over `answer_eval_p5q7_r2_dev`: answers 23, flagged 29, rewritten 18, same_text 8, dropped 1, kept_original 2, unavailable 0, lost_answer 0.

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:13:16+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 23 | 91 | 13 | 3 | 0.85 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Monitor spider mite populations to determine when to release predatory mites. _(judge: The cited text mentions monitoring fields to determine spider mite numbers, but it does not specifically state to monitor spider mite populations to determine when to release predatory mites.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most active. _(judge: The cited text mentions applying baits during fall and spring but does not specify the exact timing or conditions as in the claim.)_
- **How do I keep slugs from damaging ripe strawberries?** — Choose resistant plant varieties, such as those with highly scented foliage. _(judge: The cited text mentions choosing plants with highly scented foliage but does not specify this as a resistance trait for strawberries.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when using the shaking method to determine the need for treatment, but note that a better method involves placing flower blossoms in _(judge: The text supports the shaking method and the glass container method, but it does not specify a higher threshold for the glass container method.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions, especially after weeding or following harvest of nearby crops. _(judge: The cited text advises watching edges of fields to detect cutworm invasions and controlling weeds, but it does not specifically mention watching after weeding or following harvest of nearby crops.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Soil fumigation can be used to manage symphylans and is best applied before transplanting. _(judge: The cited text states that soil fumigation will kill symphylans, but it does not specify that it is best applied before transplanting.)_
- **How do earwigs damage strawberry fruit?** — Earwig feeding results in small deep holes in the fruit that can only be distinguished from slug damage by the absence of slime. _(judge: The text states earwigs cause small deep holes in fruit but does not specify that these holes can only be distinguished from slug damage by the absence of slime.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The cited text describes loopers as having several white stripes down their backs, not specifically a narrow white stripe along each side and several narrow lines down the back.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for signs of feeding such as irregular holes in leaves. _(judge: The cited text mentions irregular holes in leaves but does not specify this as the only sign of feeding.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with a flattened back, about 1/3 to 3/4 inch long, and can be distinguished from pillbugs by their inability to curl into  _(judge: The text states that sowbugs have a flattened back and cannot curl into a ball, but it does not specify the exact size range or the distinct appendages at the rear.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — If necessary, supplement natural enemies by releasing predatory mites, but this is not applicable to spittlebugs. _(judge: The cited text mentions releasing predatory mites but does not specify it is not applicable to spittlebugs.)_
- **What can home gardeners do about strawberry crown moth?** — Prune out infestations and remove damaged plants. Clean up any debris underneath the plants to reduce overwintering sites. _(judge: The cited text does not mention cleaning up debris to reduce overwintering sites, only to remove damaged plants and prune infestations.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects. They are usually yellowish and resemble mealworms. _(judge: The claim omits the detail about legs.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Create raised beds with proper drainage and orient them in a north-south direction. _(judge: The cited text does not mention orienting beds in a north-south direction to prevent slugs, only for sunlight exposure.)_
- **local-ollama@qwen2.5:7b** — Monitor for signs of damage, such as small, webless perforations in the crown leaves and larger, irregular holes in the foliage, which may indicate cutworms rather than spittlebugs. _(judge: The cited text describes damage from cutworms, not spittlebugs.)_
- **local-ollama@qwen2.5:7b** — There is no specific threshold for treating spittlebugs, but if damage is significant, spot treating with foliar sprays may be recommended. _(judge: The cited text discusses thresholds and treatments for cutworms, not spittlebugs.)_
