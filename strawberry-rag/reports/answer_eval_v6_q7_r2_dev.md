# Answer-layer evaluation

Run 2026-10-24T15:47:23+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 11/11 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 119 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 4.9 |
| latency_max_s | 16.09 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama** — What do wireworms look like?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T15:52:19+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 23 | 79 | 26 | 3 | 0.731 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis are the predatory mites that can be released against twospotted spider mites. _(judge: The text mentions Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis but does not explicitly state they are released against twospotted spider mites.)_
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs cause irregularly shaped, cat-faced strawberries and small, hollow seeds. _(judge: The text states that lygus bugs cause irregularly shaped, cat-faced strawberries and that they damage fruit by puncturing individual seeds, which can result in undeveloped seeds. However, it does not explicitly state that the seeds are…)_
- **What damage do aphids cause on strawberry plants?** — Aphids can be identified by their presence on the underside of leaves, especially in late spring when temperatures are warm but not hot (65°-80°F). _(judge: The cited text mentions that aphids are most prevalent in late spring when temperatures are warm but not hot (65°-80°F), but it does not specify that they can be identified by their presence on the underside of leaves at this time.)_
- **Which natural enemies help control aphids?** — Prune out aphid-infested areas and remove weeds that may harbor aphids. _(judge: The cited text suggests pruning out aphid-infested areas but does not specifically mention removing weeds harboring aphids.)_
- **Which natural enemies help control aphids?** — Use insecticidal soaps and oils if necessary, but apply them carefully to avoid harming natural enemies. _(judge: The cited text suggests using insecticidal soaps and oils but does not explicitly advise applying them carefully to avoid harming natural enemies.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most active, especially on the ground surface in search of food and mates. _(judge: The cited text suggests applying baits during fall and spring but does not specify the exact timing or conditions like avoiding cool, wet weather.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply metaldehyde baits during fall and spring when slugs are most active, but avoid using them during cool, wet weather. _(judge: The cited text advises applying metaldehyde baits during fall and spring but does not explicitly state to avoid cool, wet weather, though it mentions reduced efficacy in such conditions.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom using the shaking method or the chemical-soaked container method. _(judge: The text mentions counting thrips per blossom using shaking or chemical-soaked container methods, but it does not specify the exact number of thrips (10) or the method of shaking onto a flat dark-colored surface.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves and spray the area of the field where infestation is expected when densities of one cyclamen mite in 10 leaves are found. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify the exact density of cyclamen mites (one mite in 10 leaves) for initiating a spray application.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions. Look for signs of leaf or stem cutting, especially after weeding. _(judge: The cited text mentions watching edges of fields to detect cutworm invasions and looking for signs of leaf or stem cutting, but it does not specify looking for these signs especially after weeding.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring. For best results, spray late in the day or evening. _(judge: The cited text advises applying insecticidal baits or spot treatments if damage is occurring and suggests spraying late in the day or evening for best results, but it does not specify the exact timing as late in the day or evening.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender and white, with 12 pairs of legs and a pair of antennae. _(judge: The text states 10 to 12 pairs of legs, not exactly 12 pairs.)_
- **What can I do about leafrollers in strawberries?** — Apply sprays of Bacillus thuringiensis and the Entrust formulation of spinosad on organically certified strawberries. Apply multiple times at close intervals fo _(judge: The cited text supports using Bacillus thuringiensis and Entrust formulation of spinosad on organically certified strawberries but does not explicitly state to apply multiple times at close intervals for better efficacy.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries and distinguishes damage from slugs by the absence of slime trails, but it does not specify the holes are 'small' in relation to distinguishing from slug damage.)_
- **How do root weevils damage strawberry plants?** — Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, which can be distinguished by their appearance. _(judge: The text mentions Fuller rose beetle, black vine weevil, and woods weevil but does not state they can be distinguished by appearance.)_
- **How do root weevils damage strawberry plants?** — Look for wilting, stunted, or reddish plants, and examine roots for C-shaped grubs to confirm root weevil larvae presence. _(judge: The text mentions wilting, stunted, or reddish plants and C-shaped grubs but does not explicitly link all these symptoms to root weevil larvae.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in April and warmer temperatures. _(judge: The text mentions monitoring in spring and April, but does not specify April and warmer temperatures specifically.)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The cited text describes loopers as having several white stripes down their backs, not a narrow white stripe along each side and several narrow lines down the back.)_
- **How do I identify cabbage looper caterpillars?** — Use a leaf-brushing machine to find eggs and observe when egg hatch begins. _(judge: The cited text suggests using a leaf-brushing machine to find eggs and observing when egg hatch begins, but it does not specify using a leaf-brushing machine to find eggs and observe egg hatch as a single step.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. They are brown to dark gray and _(judge: The cited text does not mention the specific behaviors of curling into a ball or scurrying away when disturbed, nor does it specify the exact colors of pillbugs and sowbugs.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Monitor the strawberry plants for signs of damage, such as rough holes in ripe fruit and ragged holes in leaves. Check for pillbugs and sowbugs under organic li _(judge: The cited text mentions checking for pillbugs and sowbugs under organic litter or other debris on the ground, but does not explicitly mention monitoring for signs of damage such as rough holes in ripe fruit and ragged holes in leaves.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with an oval, arched back and seven pairs of legs. _(judge: The text states sowbugs have an oval, arched back and seven pairs of legs, but does not specify they are soil-dwelling crustaceans.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, which can be identified by their nymphs hidden beneath the spittle and their adults, which are robust and blackish _(judge: The cited text does not mention the color blackish for adult spittlebugs, only brown, gray, or tan.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Monitor for abundant spittlebugs, as they may be important vectors of plant pathogens. Check for signs of leaf or stem cutting, especially in the fall and sprin _(judge: The cited text mentions the importance of monitoring spittlebugs for plant pathogens but does not specify checking for leaf or stem cutting.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Spittlebugs develop through three life stages: egg, nymph, and adult. Adults can be up to 1/2 inch long and can feed and move among plant parts for up to 6 mont _(judge: The cited text mentions adult spittlebugs can be up to 1/2 inch long, but does not specify the exact length of 1/2 inch.)_
- **What can home gardeners do about strawberry crown moth?** — Remove damaged plants or prune out infestations. Clean up any debris underneath plants to reduce the overwintering population. _(judge: The cited text does not explicitly mention reducing the overwintering population.)_

Unsupported steps:
- **local-ollama** — Once established on perennials, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are applied that kill the predators. _(judge: The cited text does not provide information about indefinite biological control without further augmentation.)_
- **local-ollama** — Cultural practices such as vernalization of transplants that favor vigorous plants are key to minimizing damage from spittlebugs. _(judge: The cited text discusses cultural practices for spider mites, not spittlebugs.)_
- **local-ollama** — For best results when applying foliar sprays, spray late in the day or evening. When using insecticidal baits, make applications immediately after weeding when evidence of substantial leaf or stem cutting is noted in order to prevent migration to the crop plants. _(judge: The cited text discusses application timing for cutworms, not spittlebugs.)_
