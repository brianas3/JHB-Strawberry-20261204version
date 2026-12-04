# Answer-layer evaluation

Run 2026-11-09T20:10:35+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 11/11 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 1 |
| steps_kept | 120 |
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

Repair pass `rewrite` (writer `local-ollama@qwen2.5:7b`) over `answer_eval_p5q7_r2_dev`: answers 23, flagged 26, rewritten 8, same_text 11, dropped 3, kept_original 4, unavailable 0, lost_answer 0.

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:12:54+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 23 | 86 | 18 | 4 | 0.796 |

Partial steps (what the judge says the source does not cover):
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries and small, hollow seeds. _(judge: The text states that lygus bugs cause irregularly shaped, cat-faced strawberries and that their damage results in large, hollow seeds, but it does not explicitly mention small, hollow seeds.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week.)_
- **What damage do aphids cause on strawberry plants?** — Insecticide applications may be necessary in Southern California if spring weather is conducive to aphid development, but are rarely needed in Central Coast fie _(judge: The cited text states that insecticide applications may be necessary in Southern California and occasionally in Central Coast fields, but the claim specifies 'rarely needed' in Central Coast fields, which is not explicitly stated.)_
- **How do I keep slugs from damaging ripe strawberries?** — Slugs feed on ripe fruit and leaves, creating rough holes and ragged edges. _(judge: The text mentions rough holes in fruit and ragged edges on leaves, but does not specify that slugs create ragged edges on fruit.)_
- **How do I keep slugs from damaging ripe strawberries?** — Create raised beds with proper drainage and orient them in a north-south direction. _(judge: The text mentions creating raised beds with proper drainage and orienting them in a north-south direction, but does not specify the exact dimensions or orientation.)_
- **How do I keep slugs from damaging ripe strawberries?** — Choose resistant plant varieties, such as those with highly scented foliage. _(judge: The text mentions choosing plants with highly scented foliage as resistant to snails and slugs, but does not specify this for strawberries or other specific plant varieties.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when using the shaking method to determine the need for treatment. _(judge: The text mentions 10 thrips per blossom as a threshold for the shaking method but also notes a higher threshold for the chemical extraction method.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions, especially after weeding or following harvest of nearby crops. _(judge: The cited text advises watching edges of fields to detect cutworm invasions and controlling weeds, but it does not specifically mention watching after weeding or following harvest of nearby crops.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments of insecticides if damage is occurring, especially late in the day or evening. _(judge: The cited text advises using insecticidal baits or spot treatments if damage is occurring, but it does not specify applying them late in the day or evening.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Soil fumigation is best applied before transplanting to manage symphylans. _(judge: The cited text mentions soil fumigation for pathogen and weed seed control will kill symphylans, but it does not specify that it is best applied before transplanting.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries and distinguishes damage from slugs by the absence of slime trails, but it does not specify 'small, deep holes' as the characteristic damage.)_
- **How do root weevils damage strawberry plants?** — Larvae feed on roots and crowns, causing wilting and stunting. Adults remove large scallops from leaves. _(judge: The cited text supports that larvae feed on roots and crowns causing wilting and stunting, but it does not explicitly state that adults remove large scallops from leaves.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in spring. _(judge: The text mentions monitoring for corn earworm in spring but does not specify monitoring for eggs and larvae specifically.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. _(judge: The text supports that pillbugs curl into a ball and sowbugs scurry away, but it does not specify the conditions under which they do so.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Spittlebugs primarily cause minor issues such as distorted tissue and slowed plant growth, but they do not seriously harm established strawberry plants. _(judge: The text states spittlebugs do not seriously harm established woody plants, but the claim extends this to strawberry plants, which are not mentioned.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — If necessary, supplement natural enemies by releasing predatory mites, but this is not applicable to spittlebugs. _(judge: The text suggests releasing predatory mites if necessary, but the claim incorrectly excludes spittlebugs from this practice.)_
- **What can home gardeners do about strawberry crown moth?** — Plants wilt and become stunted. Foliage turns red. Plants separate from the root at the crown line when pulled. _(judge: The cited text describes symptoms but does not specify foliage turning red.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects. They are usually yellowish and resemble mealworms. _(judge: The claim omits the detail about legs.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Monitor for signs of feeding such as irregular holes in leaves, especially older leaves. _(judge: The cited text does not mention monitoring for signs of feeding such as irregular holes in leaves.)_
- **local-ollama@qwen2.5:7b** — Monitor for signs of damage, such as small, webless perforations in the crown leaves and larger, irregular holes in the foliage, which may indicate cutworms rather than spittlebugs. _(judge: The cited text describes damage from cutworms, not spittlebugs, and does not mention webless perforations or irregular holes as indicators of spittlebugs.)_
- **local-ollama@qwen2.5:7b** — Cultural practices such as vernalization of transplants can help minimize damage from spider mites, which are not mentioned in this case. _(judge: The text discusses cultural practices for spider mites, not spittlebugs, and does not mention spittlebugs at all.)_
- **local-ollama@qwen2.5:7b** — There is no specific threshold for treating spittlebugs, but if damage is significant, spot treating with foliar sprays may be recommended. _(judge: The cited text discusses thresholds and treatments for cutworms, not spittlebugs.)_
