# Answer-layer evaluation

Run 2026-10-24T14:49:28+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 24/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 115 |
| steps_dropped_by_validator | 2 |
| drop_rate | 0.017 |
| latency_median_s | 2.0 |
| latency_max_s | 4.02 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T14:51:02+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 24 | 78 | 25 | 1 | 0.75 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis are the predatory mites that can be released against twospotted spider mites. _(judge: The text lists Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis as commonly used for spider mite suppression, but it does not specify they are used against twospotted spider mites specifically.)_
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries, with straw-colored, large and hollow seeds. _(judge: The text states that straw-colored, large and hollow seeds are a good indication of lygus bug damage, but it does not specify that all irregularly shaped, cat-faced strawberries have these characteristics.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **Which natural enemies help control aphids?** — Look for signs of natural enemies like lady beetles, lacewings, syrphid fly larvae, and parasitic wasps. _(judge: The text mentions specific natural enemies but does not explicitly advise looking for them.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most mobile on the ground surface in search of food and mates. _(judge: The cited text supports applying baits during fall and spring when slugs are most mobile, but it does not specify the exact products or their application rates and timings.)_
- **How do I keep slugs from damaging ripe strawberries?** — Make raised beds about 6 inches high and 10 inches wide, and orient them in a north-south direction. _(judge: The cited text supports making raised beds about 6 inches high and 10 inches wide, and orienting them in a north-south direction, but it does not specify the exact dimensions for beds with one row of strawberries.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface to determine the treatment threshold. _(judge: The text states to consider spraying if 10 thrips per blossom are found, but it also suggests a more thorough sampling method that would find more thrips and thus has a higher treatment threshold.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Use a yeast-sugar-water mix in a jar or bottle trap to monitor spotted-wing drosophila. Mix 12 oz of water with 0.25 oz of baker's yeast and 4 teaspoons of suga _(judge: The text provides the recipe for the yeast-sugar-water mix but specifies transferring 3 to 4 fl oz of the liquid to the trap, not the entire 12 oz mix.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as a primary recommendation.)_
- **How can I manage cutworms in strawberries?** — Watch field edges for cutworm invasions and monitor for damage, especially on young plants. _(judge: The cited text advises watching field edges for cutworm invasions and monitoring for damage, but does not specify the timing (late in the day or evening) or the focus on young plants.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is noted, especially late in the day or evening. _(judge: The cited text advises applying insecticidal baits or spot treatments if damage is noted, but the timing (late in the day or evening) is not specified in the cited text.)_
- **What can I do about leafrollers in strawberries?** — Look for larvae rolling leaves and creating webbing, especially in late spring and early summer. _(judge: The text mentions larvae rolling leaves and creating webbing, but it does not specify the timing as 'late spring and early summer'.)_
- **How do root weevils damage strawberry plants?** — Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, distinguished by their appearance and feeding habits. _(judge: The text mentions Fuller rose beetle, black vine weevil, and woods weevil but does not explicitly state they are root weevils or provide details on their appearance and feeding habits.)_
- **How do root weevils damage strawberry plants?** — Examine roots for C-shaped grubs if plants wilt, appear stunted, or reddish. Cold temperatures can also cause reddening. _(judge: The text mentions examining roots for C-shaped grubs if plants wilt, appear stunted, or reddish, but it does not specify that cold temperatures can cause reddening.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in spring. _(judge: The cited text mentions monitoring for corn earworms in spring but does not specify monitoring for eggs and larvae specifically in spring.)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The cited text describes loopers as having several white stripes down their backs, not specifically a narrow white stripe along each side and several narrow lines down the back.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for signs of feeding such as irregular holes in leaves, especially older leaves. _(judge: The cited text mentions that loopers eat irregular holes in leaves, most often older leaves, but does not specify monitoring for signs of feeding.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. They are brown to dark gray and _(judge: The cited text does not mention the specific behaviors of curling into a ball or scurrying away when disturbed, nor does it specify the exact colors of pillbugs and sowbugs.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Monitor the strawberry bed for signs of damage, such as rough holes in ripe fruit and ragged holes in leaves. Check for pillbugs and sowbugs in the soil and aro _(judge: The cited text does not explicitly mention monitoring for signs of damage such as rough holes in ripe fruit and ragged holes in leaves, but it does mention that they feed on seedlings, new roots, lower leaves, and fruits or vegetables…)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Chemical control is not recommended for pillbugs and sowbugs, as cultural and biological methods are usually sufficient. However, if necessary, consult a local  _(judge: The cited text does not explicitly state that chemical control is not recommended, but it does suggest that cultural and biological methods are usually sufficient and advises consulting a local agricultural extension for appropriate…)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are not insects but soil-dwelling crustaceans that can occasionally damage strawberry fruits and other plant parts. They are primarily deco _(judge: The cited text confirms that pillbugs and sowbugs are not insects but soil-dwelling crustaceans and that they feed on decaying plant material and can damage plants, but it does not explicitly state that they can be controlled through…)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with a flattened back, about 1/3 to 3/4 inch long, and can be distinguished from pillbugs by their inability to curl into  _(judge: The text states sowbugs have a flattened back and cannot roll into a ball, but does not specify the exact size range or the distinct appendages at the rear as clearly for sowbugs.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is from spittlebugs, which can be identified by their nymphs producing and surrounding their body with spittle during the second instar. _(judge: The cited text confirms that spittlebug nymphs produce spittle, but it does not specify that this occurs only during the second instar.)_
- **What can home gardeners do about strawberry crown moth?** — Prune off runners to encourage single plants to produce several crowns, and remove older leaves that are turning color. _(judge: The cited text supports pruning runners and removing older leaves, but does not mention encouraging single plants to produce several crowns or the timing of removing older leaves.)_
- **What can home gardeners do about strawberry crown moth?** — Insecticides are usually not effective against strawberry crown moth, so cultural controls are recommended. _(judge: The cited text supports that insecticides are usually not effective, but does not specify the type of pest or recommend cultural controls.)_

Unsupported steps:
- **local-ollama** — No specific treatment is recommended unless the population is abundant. If treatment is necessary, choose the most selective miticide and alternate it with a miticide of a different chemistry or mode of action to avoid the development of resistance. _(judge: The cited text discusses treatment for spider mites, not spittlebugs, and the claim incorrectly applies this advice to spittlebugs.)_
