# Answer-layer evaluation

Run 2026-11-09T18:09:44+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 111 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.009 |
| latency_median_s | 3.1 |
| latency_max_s | 17.85 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — What can home gardeners do about strawberry crown moth?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T18:11:14+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 23 | 76 | 20 | 5 | 0.752 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis are the predatory mites that can be released against twospotted spider mites. _(judge: The text mentions Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis but does not explicitly state they are released against twospotted spider mites.)_
- **How do weeds around the field affect lygus bug problems?** — Sample four 200-foot lengths of row in each block by using a beat sheet and checking one plant every 20 feet. _(judge: The cited text describes the sampling method but does not specify the exact timing of 'February' or the exact detail of checking one plant every 20 feet.)_
- **What damage do aphids cause on strawberry plants?** — Check your plants regularly for aphids—at least twice a week when plants are growing rapidly—in order to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify the exact frequency of 'at least twice a week' or the condition of 'when plants are growing rapidly'.)_
- **Which natural enemies help control aphids?** — Among the most important natural enemies are various species of parasitic wasps that lay their eggs inside aphids, turning them into discolored, round 'mummies' _(judge: The text describes parasitic wasps laying eggs inside aphids and turning them into mummies, but it does not specify that the mummies are 'discolored, round'.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most active on the ground surface. _(judge: The cited text mentions applying baits during fall and spring when slugs are most active, but it does not specify the exact timing or conditions for application.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface. _(judge: The text suggests counting 10 thrips per blossom when shaken onto a dark surface, but it also recommends a more thorough sampling method with a higher threshold.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Use traps with a yeast-sugar-water mix or commercial fruit fly traps. _(judge: The text mentions yeast-sugar-water mix and commercial fruit fly traps, but does not specify using both together.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for any damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves, but it does not specify this as the only or primary method of monitoring.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or foliar sprays late in the day or evening for best results. _(judge: The cited text mentions applying foliar sprays late in the day or evening for best results, but it does not specify the same timing for insecticidal baits.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Flooding the soil for 3 weeks can reduce symphylan populations, but only if the soil can hold water. _(judge: The cited text mentions that flooding for 3 weeks can reduce symphylan populations, but it does not specify that the soil must hold water.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries and distinguishes damage from slugs by the absence of slime trails, but it does not specify the holes as 'small' in relation to distinguishing from slug damage.)_
- **How do root weevils damage strawberry plants?** — Root weevils damage strawberry plants by feeding on roots and crowns, causing wilting and stunting. _(judge: The text states larvae feed on roots and cause wilting, but does not explicitly state adults cause stunting.)_
- **How do root weevils damage strawberry plants?** — Larvae have curved, white or pink bodies that are about 0.38 inch (9.7 mm) long when fully grown. They have distinct brown heads and no legs. _(judge: The text describes the larvae but does not specify the species, and the claim does not mention the species-specific details provided in the text.)_
- **How should I manage corn earworm on strawberries?** — Plant early maturing sweet corn cultivars at the edges of strawberry fields as 'trap crops' to reduce contamination by corn earworm. _(judge: The cited text suggests planting early maturing sweet corn cultivars at the edges of strawberry fields as 'trap crops' to reduce contamination by corn earworm, but it does not specify the exact timing or necessity of planting corn at…)_
- **How do nematodes affect strawberries and how can they be managed?** — Biological control options for nematodes are limited and not recommended for root beetle larvae control. _(judge: The cited text mentions biological control as a nonchemical alternative to nematicides but does not provide information about its effectiveness for root beetle larvae control.)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The cited text describes loopers as having several white stripes down their backs, not just a narrow white stripe along each side and several narrow lines down the back.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. _(judge: The text states that pillbugs curl into a ball and sowbugs scurry away, but it does not specify that sowbugs cannot roll into a ball.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Reduce soil moisture by irrigating early in the day and using drip or furrow irrigation instead of sprinklers. _(judge: The text suggests reducing soil moisture by irrigating early in the day and using drip or furrow irrigation, but it does not specifically mention using drip or furrow irrigation instead of sprinklers.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with an oval, flattened body, seven pairs of legs, and a hard, segmented covering. _(judge: The text states sowbugs have seven pairs of legs, a hard segmented covering, and an oval body, but does not specify a flattened body or seven pairs of legs in the context of sowbugs alone.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, such as the meadow spittlebug (Philaenus spumarius) or western pine spittlebug (Aphrophora permutata). _(judge: The text confirms that spittlebugs produce foamy spittle and mentions specific species like Philaenus spumarius and Aphrophora permutata, but it does not explicitly state that these species produce the foamy spittle.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Once established on perennials, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are applied that kill the predators. _(judge: The cited text does not provide information about indefinite biological control without further augmentation.)_
- **local-ollama@qwen2.5:7b** — Choose resistant plants and avoid planting susceptible ones like strawberries. _(judge: The cited text does not mention choosing resistant plants and avoiding planting susceptible ones like strawberries; it only lists strawberries as susceptible plants.)_
- **local-ollama@qwen2.5:7b** — Monitor for signs of spittlebug activity, such as the presence of spittle masses and any visible damage to the plants. _(judge: The cited text does not mention monitoring for spittlebug activity or the presence of spittle masses and visible damage to plants.)_
- **local-ollama@qwen2.5:7b** — Maintain vigorous plants through proper cultural practices, such as vernalization of transplants. _(judge: The cited text discusses cultural practices for minimizing damage from spider mites, not spittlebugs.)_
- **local-ollama@qwen2.5:7b** — If necessary, apply insecticides or miticides to control spittlebugs. Choose the most selective product and alternate with a different chemistry to avoid resistance. _(judge: The cited text discusses treatment for spider mites, not spittlebugs.)_
