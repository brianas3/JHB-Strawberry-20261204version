# Answer-layer evaluation

Run 2026-11-09T18:32:02+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 11/11 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 1 |
| steps_kept | 123 |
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

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T18:33:38+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 23 | 82 | 26 | 3 | 0.739 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis is the most commonly used and effective for twospotted spider mite suppression. _(judge: The cited text states that Phytoseiulus persimilis is commonly used for spider mite suppression but does not explicitly state it is the most effective for twospotted spider mite suppression.)_
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries and small, hollow seeds. _(judge: The text states that lygus bugs cause irregularly shaped, cat-faced strawberries and that their damage results in large, hollow seeds, but it does not explicitly mention small, hollow seeds.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **What damage do aphids cause on strawberry plants?** — Insecticide applications may be necessary in Southern California if spring weather is conducive to aphid development, but are rarely needed in Central Coast fie _(judge: The cited text states that insecticide applications may be necessary in Southern California and occasionally in Central Coast fields, but does not specify that they are rarely needed in Central Coast fields.)_
- **How do I keep slugs from damaging ripe strawberries?** — Slugs feed on ripe fruit and leaves, creating rough holes and ragged edges. _(judge: The text states that slugs create rough holes in fruit and ragged holes in leaves, but does not mention rough holes in leaves.)_
- **How do I keep slugs from damaging ripe strawberries?** — Create raised beds with proper drainage and orient them in a north-south direction. _(judge: The text mentions creating raised beds with proper drainage and orienting them in a north-south direction, but does not specify the exact dimensions or orientation as stated in the claim.)_
- **How do I keep slugs from damaging ripe strawberries?** — Choose resistant plant varieties, such as those with highly scented foliage. _(judge: The text suggests choosing plants with highly scented foliage to deter snails and slugs, but does not specify 'resistant plant varieties' as the claim does.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when using the shaking method to determine the need for treatment. _(judge: The cited text mentions 10 thrips per blossom as a threshold for the shaking method but also notes a better method with a higher threshold.)_
- **What damage does cyclamen mite cause to strawberries?** — Cyclamen mites can be identified by their damage symptoms on strawberries, including stunted and crinkled leaves, withered flowers, and dwarfed fruit with visib _(judge: The text mentions stunted and crinkled leaves, withered flowers, and dwarfed fruit with visible seeds, but it does not explicitly state these are the only symptoms for identification.)_
- **What damage does cyclamen mite cause to strawberries?** — Apply ABAMECTIN at 3.5 fl oz per acre in up to 600 gal water/acre, making two applications 7 to 10 days apart when mites reach detectable levels under warmer te _(judge: The text specifies the application rate and timing but does not mention the exact volume of water (600 gal) or the condition of warmer temperatures.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions, especially after weeding or following harvest of nearby crops. _(judge: The cited text advises watching edges of fields to detect cutworm invasions and controlling weeds, but it does not specifically mention watching after weeding or following harvest of nearby crops.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments of insecticides if damage is occurring, especially late in the day or evening. _(judge: The cited text advises using insecticidal baits or spot treatments if damage is occurring, but it does not specify applying them late in the day or evening.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Soil fumigation can be used to manage symphylans, but it is best applied before transplanting. _(judge: The cited text states that soil fumigation can kill symphylans, but it does not specify that it is best applied before transplanting; this detail is mentioned in the context of another treatment option.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries but does not specify that these holes can be distinguished from slug damage by the absence of slime trails.)_
- **How do root weevils damage strawberry plants?** — Root weevils are occasional problems in nonfumigated and second-year plantings in the San Joaquin Valley. _(judge: The cited text mentions root beetles as occasional problems in nonfumigated and second-year plantings in the San Joaquin Valley, but it does not specifically mention root weevils.)_
- **How do root weevils damage strawberry plants?** — Examine roots for C-shaped grubs if plants wilt or appear stunted or reddish. _(judge: The cited text suggests examining roots for C-shaped grubs if plants wilt or appear stunted or reddish, but it does not specify that the grubs must be C-shaped.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in spring. _(judge: The text mentions monitoring for corn earworm in spring but does not specify monitoring for eggs and larvae specifically in spring.)_
- **How do nematodes affect strawberries and how can they be managed?** — Biological control options are limited, and preliminary research did not show success using commercially available parasitic nematodes for control of beetle lar _(judge: The cited text mentions preliminary research did not show success using commercially available parasitic nematodes for control of beetle larvae infesting strawberry roots, but it does not specify that biological control options are limited.)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The cited text describes loopers as having several white stripes down their backs, not a narrow white stripe along each side and several narrow lines down the back.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for signs of feeding such as irregular holes in leaves, especially older leaves. _(judge: The cited text mentions signs of feeding such as irregular holes in leaves, but it does not specify that these are especially on older leaves.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. _(judge: The text states that pillbugs curl into a ball and sowbugs scurry away, but it does not specify the exact conditions under which they do so.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with a flattened back, about 1/3 to 3/4 inch long, and can be distinguished from pillbugs by their inability to curl into  _(judge: The text states sowbugs have a flattened back and cannot curl into a ball, but does not specify the exact length range or the distinct appendages at the rear.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, which can be identified by their nymphs hidden beneath the spittle and their adults, which are robust and blackish _(judge: The cited text describes the color and appearance of adults but does not mention the foamy spittle or the specific colors of the nymphs as stated in the claim.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Spittlebugs primarily cause minor issues such as distorted tissue and slowed plant growth, but they do not seriously harm established strawberry plants. _(judge: The cited text states that spittlebugs primarily cause minor issues on herbaceous species but does not specify that they do not seriously harm established strawberry plants.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — If necessary, supplement natural enemies by releasing predatory mites, but this is not applicable to spittlebugs. _(judge: The cited text mentions supplementing natural enemies by releasing predatory mites but does not specify that this is not applicable to spittlebugs.)_
- **What can home gardeners do about strawberry crown moth?** — Damage includes wilting and stunted plants, foliage turning red, and plants separating from the root at the crown line when pulled. _(judge: The cited text includes the damage symptoms but does not explicitly state that plants separate from the root at the crown line when pulled applies to all plants, only strawberries.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Monitor for signs of damage, such as small, webless perforations in the crown leaves and larger, irregular holes in the foliage, which may indicate cutworms rather than spittlebugs. _(judge: The cited text describes damage from cutworms, not spittlebugs, and does not mention webless perforations or irregular holes as indicators of spittlebugs.)_
- **local-ollama@qwen2.5:7b** — Cultural practices such as vernalization of transplants can help minimize damage from spider mites, which are not mentioned in this case. _(judge: The cited text discusses cultural practices for minimizing damage from spider mites, not spittlebugs.)_
- **local-ollama@qwen2.5:7b** — There is no specific threshold for treating spittlebugs, but if damage is significant, spot treating with foliar sprays may be recommended. _(judge: The cited text discusses treatment thresholds and methods for cutworms, not spittlebugs.)_
