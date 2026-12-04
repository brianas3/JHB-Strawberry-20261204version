# Answer-layer evaluation

Run 2026-10-24T15:07:25+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:14b |
|---|---|
| model | qwen2.5:14b |
| in_scope_answered | 28/28 |
| in_scope_right_pest_cited | 27/28 |
| in_scope_expected_category | 13/13 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 112 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 3.6 |
| latency_max_s | 5.53 |

## Wrong or failed items

- **local-ollama@qwen2.5:14b** — How do I control whiteflies on strawberries?: no cited source about the expected pest

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T15:08:51+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:14b | 28 | 75 | 29 | 3 | 0.701 |

Partial steps (what the judge says the source does not cover):
- **How can I tell if spider mites are on my strawberry plants?** — Monitor mid-tier leaves during the first 4 months after fall transplanting, examining 10 leaflets per acre in small fields and 5 leaflets per acre in larger fie _(judge: The cited text mentions monitoring mid-tier leaves during the first 4 months after fall transplanting and examining specific numbers of leaflets per acre, but it does not specify the exact timing or the exact number of leaflets per acre as…)_
- **What predatory mites can I release against twospotted spider mites?** — Release Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis against twospotted spider mites. _(judge: The text mentions releasing Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis, but it does not specify releasing them against twospotted spider mites specifically.)_
- **What damage do aphids cause on strawberry plants?** — Aphids rarely reach damaging levels in California strawberry fields but can cause yield losses due to honeydew contamination and virus transmission. _(judge: The text supports that aphids rarely reach damaging levels and can cause yield losses due to honeydew contamination but does not explicitly state virus transmission causes yield losses in the context of California strawberry fields.)_
- **Which natural enemies help control aphids?** — Soldier beetles feed on aphids. _(judge: The cited text mentions soldier beetles as natural enemies of aphids but does not specify that they feed on aphids.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply slug baits during fall and spring when slugs are most mobile on the ground surface. _(judge: The cited text states to apply baits during fall and spring when slugs are most mobile, but it does not specify Metaldehyde or Iron Phosphate specifically.)_
- **What is the treatment threshold for western flower thrips?** — Consider spraying only if 10 thrips per blossom are found when flowers are shaken onto a dark surface. _(judge: The text specifies a flat dark-colored surface, not just any dark surface.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Use traps with a yeast-sugar-water mix or apple cider vinegar to monitor for spotted-wing drosophila. _(judge: The text mentions yeast-sugar-water mix but not apple cider vinegar for monitoring SWD.)_
- **How can I manage cutworms in strawberries?** — The black cutworm is the primary pest, with adults being large brown or gray moths and larvae being robust and mottled brown or gray. _(judge: The cited text describes the black cutworm as the primary pest and provides details about the adult and larval stages, but does not specify that it is the only primary pest or provide the exact color description for adults and larvae.)_
- **How can I manage cutworms in strawberries?** — Watch the edges of fields to detect cutworm invasions and apply insecticidal baits immediately after weeding when substantial leaf or stem cutting is noted. _(judge: The cited text advises watching field edges and applying insecticidal baits after weeding when substantial damage is noted, but does not specify the exact timing or the immediate application after weeding as claimed.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender, white, non-insect pests with 12 pairs of legs and a pair of antennae. _(judge: The text states symphylans have 10 to 12 pairs of legs, not 12 pairs specifically.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Soil fumigation can kill symphylans, and continuous flooding for 3 weeks can help reduce infestations. _(judge: The text supports soil fumigation killing symphylans and continuous flooding reducing infestations, but does not specify 3 weeks of flooding.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Bait trapping with carrots or potatoes can detect symphylans before transplanting, and vigorous soil disturbance just before planting may reduce populations. _(judge: The text supports bait trapping for detection and soil disturbance reducing populations, but does not specify vigorous disturbance just before planting.)_
- **What can I do about leafrollers in strawberries?** — Leafrollers tie leaves together with webbing and can feed on fruit, causing contamination and secondary rots. _(judge: The cited text mentions that leafrollers tie leaves together with webbing and can feed on fruit, causing contamination and secondary rots, but it does not explicitly state that they tie leaves with webbing to feed on fruit or cause…)_
- **How do earwigs damage strawberry fruit?** — Earwigs may inhabit damaged fruit, such as split fruit, during harvest. _(judge: The text mentions that earwigs may be present inside split fruit at harvest in South Coast areas, but the claim generalizes this to all damaged fruit during harvest, which is not supported by the text.)_
- **How do root weevils damage strawberry plants?** — Root weevil larvae feed on strawberry roots and crowns, causing plants to wilt and become stunted. _(judge: The text supports that larvae feed on roots and cause wilting, but it does not explicitly state that they feed on crowns or cause stunting.)_
- **How do root weevils damage strawberry plants?** — Larvae can completely devour small roots and destroy the bark and cortex of larger roots, leading to plant death in severe cases. _(judge: The text supports that larvae can devour small roots and destroy bark and cortex, but it does not explicitly state that this leads to plant death in severe cases.)_
- **What organic options are there for spider mite control?** — Release predatory mites such as Neoseiulus californicus, N. fallacis, and Amblyseius andersoni to control spider mites. _(judge: The text mentions releasing predatory mites but does not specify the exact species or the conditions for release.)_
- **What organic options are there for spider mite control?** — Use sprays containing plant-derived oils or organic stylet oil, such as Organic JMS Stylet Oil, for control. _(judge: The text mentions using sprays containing plant-derived oils or organic stylet oil but does not specify Organic JMS Stylet Oil specifically.)_
- **How do nematodes affect strawberries and how can they be managed?** — Biological control options for nematodes are limited and preliminary research did not show success. _(judge: The cited text mentions that preliminary research did not show success using parasitic nematodes for control of beetle larvae infesting strawberry roots, but it does not provide information on biological control options for plant-parasitic…)_
- **How do I identify cabbage looper caterpillars?** — Cabbage loopers are green caterpillars with white stripes down their backs. _(judge: The text states loopers have several white stripes, not specifically two stripes as claimed for cabbage loopers.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs and pillbugs are crustaceans with seven pairs of legs and a hard, segmented body. _(judge: The text confirms they have seven pairs of legs and a hard, segmented body but does not explicitly state the body is arched.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle on strawberry stems is caused by spittlebugs, specifically the meadow spittlebug (Philaenus spumarius). _(judge: The text confirms that meadow spittlebug (Philaenus spumarius) causes foamy spittle, but it does not explicitly state that all foamy spittle on strawberry stems is caused by this specific species.)_
- **How do spittlebugs damage strawberry plants?** — Spittlebugs feed on xylem fluid, which can distort plant tissue and slow growth. _(judge: The text states spittlebugs can distort plant tissue and slow growth, but it does not specify they feed on xylem fluid.)_
- **How do spittlebugs damage strawberry plants?** — Spittlebugs do not cause significant physical damage to strawberry plants but their feeding can impact plant growth. _(judge: The text indicates spittlebugs do not cause significant physical damage to woody plants but does not specify strawberries specifically, and it does state feeding can impact growth on herbaceous species.)_
- **How can I tell if strawberry crown moth larvae are in my plants?** — Plants wilt and become stunted, and foliage turns red. _(judge: The cited text mentions plants wilting, becoming stunted, and foliage turning red, but it does not explicitly state that these symptoms are caused by larvae feeding on the crown and root tissue.)_
- **How can I tell if strawberry crown moth larvae are in my plants?** — Examine roots to determine if larvae are present. _(judge: The cited text advises examining roots to determine if root weevil larvae are present, but the claim generalizes this to hoplia grubs without specifying the type of larvae.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects that are yellowish and resemble mealworms. _(judge: The cited text mentions the color and resemblance to mealworms but does not specify the color as 'yellowish')_
- **How can I trap wireworms before planting strawberries?** — Plant nearly fully grown carrots in the soil every 2 1/2 to 3 feet to trap wireworms. _(judge: The text specifies pulling up the carrots and removing wireworms, not just planting them to trap wireworms.)_
- **How can I trap wireworms before planting strawberries?** — Reduce levels of organic matter in the soil to help manage wireworm populations. _(judge: The text mentions reducing organic matter but does not specify it helps manage wireworm populations.)_

Unsupported steps:
- **local-ollama@qwen2.5:14b** — Monitor for whiteflies regularly to confirm their presence and population levels. _(judge: The cited text does not mention monitoring whiteflies specifically.)_
- **local-ollama@qwen2.5:14b** — Alternatively, use spinosad (Entrust, Success) at the rate of 4-12 fl oz per acre to manage whiteflies. _(judge: The cited text does not provide a rate for spinosad to manage whiteflies.)_
- **local-ollama@qwen2.5:14b** — Earwigs create small, deep holes in strawberry fruit. _(judge: The text does not specify that earwigs create small, deep holes in strawberry fruit; it only mentions that damage can be distinguished from slug damage by the absence of slime.)_
