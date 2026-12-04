# Answer-layer evaluation

Run 2026-11-09T20:58:24+00:00 on `eval/answer_queries.yaml`.

| metric | groq-qwen-exp |
|---|---|
| model | qwen/qwen3.8-27b |
| in_scope_answered | 26/28 |
| in_scope_right_pest_cited | 26/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 149 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 1.4 |
| latency_max_s | 2.23 |

## Wrong or failed items

- **groq-qwen-exp** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **groq-qwen-exp** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T21:00:13+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| groq-qwen-exp | 26 | 113 | 23 | 0 | 0.831 |

Partial steps (what the judge says the source does not cover):
- **How can I tell if spider mites are on my strawberry plants?** — Note that strawberry and twospotted spider mites look similar and can only be distinguished by the morphological characters of male genitalia, with twospotted s _(judge: The cited text states that strawberry and twospotted spider mites look similar and can only be distinguished by male genitalia, but it does not specify the Central Coast as the location where twospotted spider mite is predominant.)_
- **What predatory mites can I release against twospotted spider mites?** — Neoseiulus (Amblyseius) californicus is more effective under hot, dry conditions and has been found to naturally infest strawberry plantations in some areas, ef _(judge: The cited text states that Neoseiulus (Amblyseius) californicus is more effective under hot, dry conditions and can naturally infest strawberry plantations, but it does not explicitly state that it maintains spider mite populations below…)_
- **What damage do aphids cause on strawberry plants?** — Aphids rarely reach damaging levels in California strawberry production fields, but they occasionally cause yield losses because honeydew deposition on fruit ca _(judge: The cited text mentions honeydew contamination but does not specify white skins shed by aphid nymphs sticking to the fruit.)_
- **What damage do aphids cause on strawberry plants?** — Some aphid species cause leaves to curl, and once numbers are high and leaves are distorted, it becomes difficult to control the pests because the curled leaves _(judge: The cited text mentions curled leaves sheltering aphids but does not specify that all aphid species cause leaves to curl.)_
- **How do I keep slugs from damaging ripe strawberries?** — Slugs feed on ripe fruit and produce rough holes that render the fruit unmarketable, and they also create ragged holes in leaves. _(judge: The text states slugs feed on ripe fruit and produce rough holes that render the fruit unmarketable, but it does not mention ragged holes in leaves.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most mobile on the ground surface in search of food and mates. _(judge: The text states to apply baits during fall and spring when slugs are most mobile, but it does not specify the exact timing or conditions for metaldehyde baits.)_
- **What is the treatment threshold for western flower thrips?** — To determine if treatment is needed, shake flowers onto a flat dark-colored surface and count the thrips; consider spraying only if 10 thrips per blossom are fo _(judge: The cited text mentions shaking flowers to count thrips and spraying if 10 thrips per blossom are found, but it does not specify the exact method of shaking flowers as described in the claim.)_
- **What damage does cyclamen mite cause to strawberries?** — While feeding, the mites inject plant parts with toxic saliva, which can cause leaves to become cupped, curled, dwarfed, and thickened, or bronzed and stiff. _(judge: The cited text mentions toxic saliva but does not specify it is injected by cyclamen mites, only broad mites and cyclamen mites generally.)_
- **How can I manage cutworms in strawberries?** — Watch the edges of fields to detect cutworm invasions and look for evidence of substantial leaf or stem cutting, noting that there is no specific threshold for  _(judge: The cited text mentions watching field edges and no specific threshold for treatment, but does not explicitly state to look for substantial leaf or stem cutting.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — In nonfumigated fields, continuous flooding for 3 weeks in the summer helps reduce infestations, and vigorously disturbing dry soil by rototilling just prior to _(judge: The cited text mentions continuous flooding for 3 weeks in the summer to reduce infestations in nonfumigated fields, but it does not explicitly mention rototilling just prior to planting to reduce populations through abrasion.)_
- **What can I do about leafrollers in strawberries?** — Larvae tie leaves together with white webbing to create shelters and may feed on fruit surfaces or internal tissues, causing small holes and contamination that  _(judge: The cited text mentions that larvae tie leaves together with white webbing and may feed on fruit surfaces or internal tissues, but it does not explicitly state that this leads to small holes and contamination that can lead to secondary…)_
- **How do root weevils damage strawberry plants?** — Larvae feed on the roots of strawberry plants and can completely devour small rootlets and destroy the bark and cortex of larger roots. _(judge: The cited text specifies 'Hoplia larvae' for the severe stunting and killing, not all beetle larvae.)_
- **What organic options are there for spider mite control?** — Use sprays containing plant-derived oils or organic stylet oil, such as Organic JMS Stylet Oil, which is the only organic JMS Stylet oil acceptable for use on o _(judge: The cited text mentions Organic JMS Stylet Oil as acceptable for organic use but does not specify it as the only acceptable JMS Stylet oil.)_
- **What organic options are there for spider mite control?** — If using oils, apply at a minimum pressure of 400 psi using ceramic spray nozzles, and do not apply when temperatures exceed 90°F or on water-stressed plants to _(judge: The cited text mentions applying oils at a minimum pressure of 400 psi and using ceramic spray nozzles, but it does not specify the exact temperature limit of 90°F or the condition of water-stressed plants.)_
- **How do nematodes affect strawberries and how can they be managed?** — Recognize that the presence of foliar or northern root-knot nematodes causes plant stress and reduces yields, with symptoms sometimes misleadingly called spring _(judge: The text mentions plant stress and reduced yields but does not explicitly state that these symptoms are misleadingly called 'spring crimp' or 'strawberry crimp'.)_
- **How do nematodes affect strawberries and how can they be managed?** — Use certified planting stock produced in fumigated fields to avoid introducing and spreading parasitic nematodes into production fields. _(judge: The text mentions using certified planting stock produced in fumigated fields but does not explicitly state it avoids introducing and spreading parasitic nematodes into production fields.)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with several white stripes down their backs. _(judge: The text describes loopers as green caterpillars with white stripes but does not specify the number of stripes.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are crustaceans, not insects, and are distinguished by having seven pairs of legs on their thorax, whereas insects have only three pairs. _(judge: The text states that sowbugs are crustaceans and have seven pairs of legs, but it does not specify that insects have only three pairs of legs.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs occur mostly hidden under organic litter or other debris on the ground and beneath low-growing plant parts. _(judge: The text states that sowbugs occur hidden under organic litter or debris, but it does not specifically mention 'beneath low-growing plant parts' for sowbugs alone.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Feeding by abundant spittlebugs can distort host tissue and slow plant growth, but the foam masses do not seriously harm established plants. _(judge: The cited text states that foam masses do not seriously harm established woody plants, but the claim generalizes this to all established plants.)_
- **How can I tell if strawberry crown moth larvae are in my plants?** — Dig several plants and examine the roots and crown tissue to determine if larvae are present. _(judge: The cited text suggests examining roots to determine if larvae are present, but it does not specify the exact method of digging and examining plants as described in the claim.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects that are usually yellowish and resemble mealworms. _(judge: The claim omits the mention of legs, which is part of the description in the cited text.)_
- **How can I trap wireworms before planting strawberries?** — Prior to planting, flood the area to help reduce wireworm populations. _(judge: The cited text mentions flooding but does not specify it as a method to reduce wireworm populations prior to planting.)_

Unsupported steps:
