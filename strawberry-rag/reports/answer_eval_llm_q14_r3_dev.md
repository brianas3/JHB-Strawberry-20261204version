# Answer-layer evaluation

Run 2026-10-24T15:13:21+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:14b |
|---|---|
| model | qwen2.5:14b |
| in_scope_answered | 28/28 |
| in_scope_right_pest_cited | 27/28 |
| in_scope_expected_category | 13/13 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 113 |
| steps_dropped_by_validator | 2 |
| drop_rate | 0.017 |
| latency_median_s | 3.7 |
| latency_max_s | 5.49 |

## Wrong or failed items

- **local-ollama@qwen2.5:14b** — How do I control whiteflies on strawberries?: no cited source about the expected pest

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T15:14:43+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:14b | 28 | 74 | 27 | 1 | 0.725 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis is the most commonly used and effective under hot, dry conditions. _(judge: The cited text states that the western predatory mite (Galendromus occidentalis) is more effective under hot, dry conditions, not Phytoseiulus persimilis.)_
- **What damage do aphids cause on strawberry plants?** — Aphids rarely reach damaging levels in strawberry fields but can cause yield losses due to honeydew contamination and virus transmission. _(judge: The text states aphids rarely reach damaging levels and can cause yield losses due to honeydew contamination, but it does not mention virus transmission as a cause of yield losses.)_
- **Which natural enemies help control aphids?** — Soldier beetles feed on aphids. _(judge: The cited text mentions soldier beetles as natural enemies of aphids but does not specify that they feed on aphids.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply slug baits during fall and spring when slugs are most mobile on the ground surface. _(judge: The cited text mentions applying baits during fall and spring but does not specify the exact timing or conditions for application as detailed in the claim.)_
- **What is the treatment threshold for western flower thrips?** — Consider spraying only if 10 thrips per blossom are found when flowers are shaken onto a dark surface. _(judge: The cited text specifies a flat dark-colored surface, not just any dark surface.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Use traps with a yeast-sugar-water mix to monitor for spotted-wing drosophila. _(judge: The text mentions yeast-sugar-water mix but does not specify it as the only or primary method for monitoring.)_
- **How can I manage cutworms in strawberries?** — The black cutworm is the primary pest of strawberries, with adults being large brown or gray moths and larvae being robust and mottled brown or gray. _(judge: The cited text confirms the black cutworm is the primary pest and describes the adult and larval stages, but does not specify that it is the primary pest of strawberries or the exact coloration of the adults and larvae.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender, white, non-insect pests with 12 pairs of legs and a pair of antennae. _(judge: The cited text states that garden symphylans are slender and white, have 10 to 12 pairs of legs, and a pair of antennae, but it does not specify 12 pairs of legs in all cases.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Soil fumigation can kill symphylans, and continuous flooding for 3 weeks can help reduce infestations. _(judge: The cited text mentions soil fumigation and continuous flooding for 3 weeks to reduce infestations, but it does not specify continuous flooding for 3 weeks as a method to kill symphylans.)_
- **What can I do about leafrollers in strawberries?** — Leafrollers tie leaves together with webbing and may feed on fruit, causing contamination and secondary rots. _(judge: The cited text mentions webbing and feeding on fruit but does not explicitly state causing contamination and secondary rots.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit. _(judge: The text states earwigs cause damage to soft fruit but does not specify small, deep holes in strawberries.)_
- **How do earwigs damage strawberry fruit?** — Earwigs may inhabit damaged fruit, such as split fruit at harvest. _(judge: The text mentions earwigs in split fruit at harvest but does not specify damaged fruit in general.)_
- **How do root weevils damage strawberry plants?** — Root weevil larvae feed on strawberry roots and crowns, causing plants to wilt and become stunted. _(judge: The text supports that larvae feed on roots and cause wilting but does not specify crowns or stunting as stated.)_
- **How should I manage corn earworm on strawberries?** — Use the Entrust formulation of spinosad for organic control if unparasitized eggs are found. _(judge: The cited text mentions using the Entrust formulation of spinosad for organic control, but it does not specify this action only if unparasitized eggs are found.)_
- **What organic options are there for spider mite control?** — Release predatory mites such as Neoseiulus californicus, N. fallacis, and Amblyseius andersoni to control spider mites. _(judge: The text mentions releasing predatory mites but does not specify the exact species or the conditions for release.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for eggs and signs of feeding damage such as holes in leaves and caterpillars feeding at the edge of holes. _(judge: The cited text advises monitoring for eggs and signs of feeding damage, but does not explicitly state to look for holes in leaves and caterpillars feeding at the edge of holes.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs and pillbugs are crustaceans with seven pairs of legs and a hard, segmented body. _(judge: The text confirms they are crustaceans with seven pairs of legs but does not mention a hard, segmented body specifically.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs and pillbugs are typically found hiding under organic litter or debris on the ground. _(judge: The text states they occur mostly hidden under organic litter or other debris on the ground but does not specify 'typically found hiding'.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle on strawberry stems is caused by spittlebugs, specifically the meadow spittlebug (Philaenus spumarius). _(judge: The text confirms that spittlebugs cause the foamy spittle and mentions Philaenus spumarius, but does not explicitly state it is the specific cause of spittle on strawberry stems.)_
- **How do spittlebugs damage strawberry plants?** — Spittlebugs feed on xylem fluid, which can distort plant tissue and slow growth. _(judge: The text states that spittlebugs can distort plant tissue and slow growth, but this is primarily a problem on herbaceous species, not woody plants.)_
- **How do spittlebugs damage strawberry plants?** — Feeding by spittlebugs does not seriously harm established woody plants but may be a vector for plant pathogens like Xylella fastidiosa. _(judge: The text states that spittlebugs do not seriously harm established woody plants but may be vectors for plant pathogens like Xylella fastidiosa, though their role in spreading the pathogen is uncertain.)_
- **How can I tell if strawberry crown moth larvae are in my plants?** — Plants wilt, become stunted, and foliage turns red. _(judge: The cited text mentions plants wilting, becoming stunted, and foliage turning red, but it does not specify that these symptoms are caused by larvae feeding on the crown and root tissue.)_
- **How can I tell if strawberry crown moth larvae are in my plants?** — Examine the crown and roots for larvae when pulling plants. _(judge: The cited text suggests examining roots to determine if root weevil larvae are present, but it does not specifically mention examining the crown and roots when pulling plants.)_
- **What can home gardeners do about strawberry crown moth?** — Remove damaged plants or prune out infestations. _(judge: The cited text includes the removal of damaged plants and pruning, but the claim does not mention cleaning up debris or the ineffectiveness of insecticides.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects that are usually yellowish and resemble mealworms. _(judge: The claim omits the detail about legs, which is in the text.)_
- **How can I trap wireworms before planting strawberries?** — Plant nearly fully grown carrots in the soil every 2 1/2 to 3 feet to trap wireworms. _(judge: The text mentions planting carrots to trap wireworms but does not specify the purpose of spacing them 2 1/2 to 3 feet apart for trapping wireworms.)_
- **How can I trap wireworms before planting strawberries?** — Reduce levels of organic matter in the soil to help manage wireworm populations. _(judge: The text mentions reducing organic matter but does not specify it as a method to manage wireworm populations.)_

Unsupported steps:
- **local-ollama@qwen2.5:14b** — Check for pillbugs and sowbugs under organic litter or debris on the ground and beneath low-growing plant parts. _(judge: The cited text does not provide instructions on where to check for pillbugs and sowbugs; it only describes their physical characteristics and behavior.)_
