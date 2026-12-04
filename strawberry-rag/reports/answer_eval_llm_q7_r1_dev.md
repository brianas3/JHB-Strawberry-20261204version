# Answer-layer evaluation

Run 2026-10-24T14:44:07+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 11/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 125 |
| steps_dropped_by_validator | 5 |
| drop_rate | 0.038 |
| latency_median_s | 2.2 |
| latency_max_s | 5.35 |

## Wrong or failed items

- **local-ollama** — How do I monitor spotted-wing drosophila in my strawberry field?: no cited source about the expected pest; expected category missing
- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T14:45:47+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 23 | 87 | 25 | 2 | 0.763 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis is the most commonly used and effective for twospotted spider mite suppression. _(judge: The cited text states that Phytoseiulus persimilis is commonly used for spider mite suppression but does not explicitly state it is the most effective for twospotted spider mite suppression.)_
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs are known to cause irregularly shaped, cat-faced strawberries, with straw-colored, large and hollow seeds as a sign of damage. _(judge: The text states that lygus bugs cause irregularly shaped, cat-faced strawberries and straw-colored, large and hollow seeds are a sign of damage, but it does not specify that the seeds are 'large and hollow' as a result of damage.)_
- **How do weeds around the field affect lygus bug problems?** — Sample four 200-foot lengths of row in each block using a beat sheet, checking one plant every 20 feet for lygus nymphs. _(judge: The cited text describes the method of sampling for lygus nymphs but does not specify the exact number of 200-foot lengths of row or the frequency of checking one plant every 20 feet as claimed.)_
- **What damage do aphids cause on strawberry plants?** — A complex of at least seven species of primary parasites and generalist predators such as syrphid fly or green lacewing larvae can help control aphid population _(judge: The cited text mentions a complex of at least seven species of primary parasites and generalist predators such as syrphid fly or green lacewing larvae, but it does not explicitly state that they can help control aphid populations.)_
- **Which natural enemies help control aphids?** — Remove sources of aphids from surrounding areas, such as aphid-infested weeds. _(judge: The cited text mentions removing sources of aphids from surrounding areas but does not specifically mention aphid-infested weeds as a source to be removed.)_
- **Which natural enemies help control aphids?** — Encourage predators such as lady beetles, lacewings, and syrphid fly larvae by avoiding broad-spectrum insecticides and planting flowering plants. _(judge: The cited text advises avoiding broad-spectrum insecticides and planting flowering plants to encourage predators, but it does not explicitly state planting flowering plants as a method to encourage predators.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most active, especially on the ground surface in search of food and mates. _(judge: The cited text mentions applying baits during fall and spring but does not specify the exact timing or conditions for application.)_
- **What is the treatment threshold for western flower thrips?** — Consider spraying only if 10 thrips per blossom are found when flowers are shaken onto a flat dark-colored surface and thrips are counted. _(judge: The cited text states the initial method but adds details about an alternative sampling method and its treatment threshold.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify this as the only or primary method of monitoring.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring, especially late in the day or evening. _(judge: The cited text advises using insecticidal baits or spot treatments if damage is occurring but does not specify the timing of application.)_
- **How do earwigs damage strawberry fruit?** — Look for small, deep holes in the strawberries that do not have slime trails, indicating earwig damage. _(judge: The text states to look for deep holes in strawberries without slime trails, but it does not specify 'small' holes.)_
- **How do earwigs damage strawberry fruit?** — Monitor for earwigs regularly, especially at night, to confirm their presence and damage. _(judge: The text suggests monitoring for earwigs regularly, but it does not specifically mention doing so at night.)_
- **How do root weevils damage strawberry plants?** — Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, which can be distinguished by their appearance. _(judge: The text mentions Fuller rose beetle, black vine weevil, and woods weevil but does not explicitly state they can be distinguished by appearance.)_
- **How do root weevils damage strawberry plants?** — Look for wilting, stunted, or reddish plants. Examine roots for C-shaped grubs to confirm root weevil larvae presence. _(judge: The text suggests looking for wilting, stunted, or reddish plants and examining roots for C-shaped grubs, but it does not explicitly mention reddish plants as a specific indicator of root weevil larvae presence.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in spring. _(judge: The cited text mentions monitoring in spring but does not specify the exact timing of monitoring for eggs and larvae.)_
- **How should I manage corn earworm on strawberries?** — Plant early maturing sweet corn cultivars at the edges of strawberry fields as 'trap crops' to reduce contamination by corn earworm. _(judge: The cited text suggests planting early maturing sweet corn cultivars at the edges of strawberry fields as 'trap crops' but does not specify the exact timing or method of planting.)_
- **What organic options are there for spider mite control?** — Release predatory mites such as Neoseiulus californicus or Amblyseius andersoni. _(judge: The text mentions Neoseiulus californicus and Amblyseius andersoni but does not specify the exact timing or conditions for their release as stated in the claim.)_
- **How do nematodes affect strawberries and how can they be managed?** — While biological control options are available, they have not shown success in controlling root beetle larvae infesting strawberry roots. _(judge: The cited text mentions that preliminary research did not show success using parasitic nematodes for control of beetle larvae infesting strawberry roots, but it does not specify that biological control options are available.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. They are brown to dark gray and _(judge: The cited text does not mention sowbugs scurrying away when disturbed, only that pillbugs curl into a ball.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Chemical control is not recommended as a first option. However, if necessary, consult a local agricultural extension for specific products and rates. _(judge: The cited text does not explicitly state that chemical control is not recommended as a first option, but it does suggest consulting a local agricultural extension for specific products and rates if necessary.)_
- **What do sowbugs look like and where do they hide?** — Pillbugs and sowbugs are distinguished by their seven pairs of legs and a hard, segmented covering. Pillbugs can curl into a ball, while sowbugs cannot. _(judge: The text does not mention seven pairs of legs for pillbugs and sowbugs, and it does not specify the exact number of legs. The text does state that pillbugs can curl into a ball, while sowbugs cannot, which is correct.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, specifically meadow spittlebugs (Philaenus spumarius). _(judge: The text confirms that spittlebugs produce foamy spittle but does not specify the species as meadow spittlebugs (Philaenus spumarius).)_
- **What can home gardeners do about strawberry crown moth?** — Damage includes wilting and stunted plants, foliage turning red, and plants separating from the root at the crown line when pulled. _(judge: The cited text describes the damage but does not explicitly link it to the strawberry crown moth.)_
- **What can home gardeners do about strawberry crown moth?** — Prune off runners to encourage single plants to produce several crowns. Remove all other runners as they begin to form. _(judge: The cited text provides additional details about the timing and purpose of pruning runners that the claim does not include.)_
- **What can home gardeners do about strawberry crown moth?** — Insecticides are usually not effective against strawberry crown moth. _(judge: The cited text states that insecticides are usually not effective, but it does not specify against which pest.)_

Unsupported steps:
- **local-ollama** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text does not specify a frequency of checking for aphids as 'at least twice a week when plants are growing rapidly'.)_
- **local-ollama** — There is no specific threshold for treating spittlebugs, so spot treating is recommended if the population is causing significant damage. _(judge: The cited text does not provide information about thresholds or spot treating for spittlebugs; it discusses cutworms instead.)_
