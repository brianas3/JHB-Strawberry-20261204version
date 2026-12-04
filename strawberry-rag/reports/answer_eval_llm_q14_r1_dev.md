# Answer-layer evaluation

Run 2026-10-24T15:01:18+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:14b |
|---|---|
| model | qwen2.5:14b |
| in_scope_answered | 28/28 |
| in_scope_right_pest_cited | 27/28 |
| in_scope_expected_category | 13/13 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 118 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 3.7 |
| latency_max_s | 5.81 |

## Wrong or failed items

- **local-ollama@qwen2.5:14b** — How do I control whiteflies on strawberries?: no cited source about the expected pest

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T15:02:49+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:14b | 28 | 80 | 28 | 3 | 0.721 |

Partial steps (what the judge says the source does not cover):
- **How can I tell if spider mites are on my strawberry plants?** — Monitor mid-tier leaves during the first 4 months after transplanting to check for spider mites. _(judge: The cited text mentions monitoring mid-tier leaves during the first 4 months after transplanting but does not specify the exact timing of the monitoring.)_
- **What predatory mites can I release against twospotted spider mites?** — Release Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis against twospotted spider mites. _(judge: The text mentions the three predator mites but does not specify releasing them against twospotted spider mites specifically.)_
- **What damage do aphids cause on strawberry plants?** — Aphids rarely reach damaging levels in California strawberry fields but can cause yield losses due to honeydew contamination and virus transmission. _(judge: The text supports that aphids rarely reach damaging levels and can cause yield losses due to honeydew contamination but does not explicitly mention virus transmission causing yield losses.)_
- **Which natural enemies help control aphids?** — Soldier beetles feed on aphids. _(judge: The cited text mentions soldier beetles as natural enemies of aphids but does not specify that they feed on aphids.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply slug baits during fall and spring when slugs are most mobile on the ground surface. _(judge: The cited text mentions applying baits during fall and spring but does not specify the exact timing of fall and spring when slugs are most mobile.)_
- **What is the treatment threshold for western flower thrips?** — Consider spraying only if 10 thrips per blossom are found when flowers are shaken onto a dark surface and counted. _(judge: The cited text specifies a flat dark-colored surface, while the claim only mentions a dark surface.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Use traps with a yeast-sugar-water mix or apple cider vinegar to monitor for spotted-wing drosophila. _(judge: The text mentions yeast-sugar-water mix but not apple cider vinegar for monitoring SWD.)_
- **How can I manage cutworms in strawberries?** — The black cutworm is the primary pest of strawberries, with adults being large brown or gray moths and larvae being robust and mottled brown or gray. _(judge: The cited text describes the black cutworm as the primary pest but does not specify it is the primary pest of strawberries. The description of adults and larvae is supported.)_
- **How can I manage cutworms in strawberries?** — Watch the edges of fields to detect cutworm invasions and apply insecticidal baits immediately after weeding when substantial leaf or stem cutting is noted. _(judge: The cited text advises watching field edges and applying baits after weeding, but it does not specify the timing of foliar sprays as late in the day or evening.)_
- **How can I manage cutworms in strawberries?** — Spot treat with insecticidal baits or make spot treatments with foliar sprays if damage is occurring, especially late in the day or evening. _(judge: The cited text advises spot treating with baits or foliar sprays if damage is occurring, but it does not specify the timing of foliar sprays as late in the day or evening.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender, white creatures with 12 pairs of legs and a pair of antennae. _(judge: The text states 10 to 12 pairs of legs, not exactly 12 pairs.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Soil fumigation can kill symphylans, but in non-fumigated fields, continuous flooding for 3 weeks can help reduce infestations. _(judge: The text mentions continuous flooding for 3 weeks but does not specify it is only for non-fumigated fields.)_
- **What can I do about leafrollers in strawberries?** — Leafrollers tie leaves together with webbing and may feed on fruit, causing contamination and secondary rots. _(judge: The cited text mentions webbing and feeding on fruit, but does not explicitly state that they cause contamination and secondary rots.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit. _(judge: The text states earwigs cause damage to soft fruit like strawberries but does not specify small, deep holes in the fruit.)_
- **How do root weevils damage strawberry plants?** — Root weevil larvae feed on strawberry roots and crowns, causing plants to wilt and become stunted or reddish. _(judge: The text states larvae feed on roots, causing wilting and stunting, but does not explicitly link larvae to plants becoming reddish. Reddening is also noted to be caused by cold temperatures.)_
- **How should I manage corn earworm on strawberries?** — Apply 1.25–2 oz of Entrust per acre if unparasitized eggs are found in the strawberry field. _(judge: The cited text mentions considering spraying if unparasitized eggs are found, but it does not specify the exact amount of Entrust to apply.)_
- **How do I identify cabbage looper caterpillars?** — Cabbage loopers are green caterpillars with white stripes down their backs. _(judge: The text states loopers have several white stripes, not specifically two stripes as claimed for cabbage loopers alone.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that feed on decaying plant material and can damage young plants and fruits touching damp soil. _(judge: The cited text does not mention that pillbugs and sowbugs feed on decaying plant material and can damage young plants and fruits touching damp soil. It only states they feed on decaying plant material and occasionally damage seedlings, new…)_
- **What do sowbugs look like and where do they hide?** — Sowbugs and pillbugs are crustaceans with seven pairs of legs and a hard, segmented covering. _(judge: The text states they have seven pairs of legs and a hard, segmented covering, but does not specify the exact number of leg pairs or the exact nature of the covering.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle on strawberry stems is caused by spittlebugs, specifically the meadow spittlebug (Philaenus spumarius). _(judge: The text confirms that meadow spittlebug (Philaenus spumarius) causes foamy spittle, but does not explicitly state that all foamy spittle on strawberry stems is caused by this specific species.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Spittlebugs can distort host tissue and slow plant growth, but they do not seriously harm established woody plants or strawberries. _(judge: The text states that spittlebugs do not seriously harm established woody plants, but does not specifically mention strawberries.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Monitor for spittlebugs by looking for the characteristic foamy spittle masses on stems and foliage. _(judge: The text mentions that spittlebugs produce characteristic foamy spittle masses, but does not explicitly recommend monitoring for them by looking for these masses.)_
- **How do spittlebugs damage strawberry plants?** — Feeding by spittlebugs can distort host tissue and slow plant growth. _(judge: The text states that feeding by spittlebugs can distort host tissue and slow plant growth, but adds that this is primarily a problem on herbaceous species, not woody plants.)_
- **How can I tell if strawberry crown moth larvae are in my plants?** — Plants wilt and become stunted, foliage turns red, and plants separate from the root at the crown line when pulled. _(judge: The cited text mentions wilting, stunting, and reddish foliage, but it does not specify that plants separate from the root at the crown line when pulled for all plants, only for strawberries.)_
- **What can home gardeners do about strawberry crown moth?** — Remove damaged plants or prune out infestations. _(judge: The cited text includes the advice to remove damaged plants or prune out infestations, but the claim does not include the additional advice to clean up debris or the note about insecticides.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects that are yellowish and resemble mealworms. _(judge: The text states wireworm larvae are slender, cylindrical and yellowish, but it does not specify the exact color as 'yellowish' and adds 'resemble mealworms' which is not in the cited text.)_
- **How can I trap wireworms before planting strawberries?** — Plant nearly fully grown carrots in the soil every 2 1/2 to 3 feet to trap wireworms. _(judge: The cited text specifies pulling up the carrots and removing wireworms, not just planting them to trap wireworms.)_
- **How can I trap wireworms before planting strawberries?** — Check the soil for wireworm larvae by examining the carrots for the presence of wireworms. _(judge: The cited text does not mention checking for wireworm larvae, only removing wireworms from the carrots.)_

Unsupported steps:
- **local-ollama@qwen2.5:14b** — Apply spinetoram (Radiant) at the rate of 6-12 fl oz per acre. _(judge: The cited text does not provide a specific rate for spinetoram (Radiant).)_
- **local-ollama@qwen2.5:14b** — Alternatively, use spinosad (Entrust, Success) at the rate of 4-12 fl oz per acre. _(judge: The cited text does not provide a specific rate for spinosad (Entrust, Success).)_
- **local-ollama@qwen2.5:14b** — Check for pillbugs and sowbugs under organic litter or debris on the ground and beneath low-growing plant parts. _(judge: The cited text does not provide instructions on how to check for pillbugs and sowbugs, only descriptions of their physical characteristics and behaviors.)_
