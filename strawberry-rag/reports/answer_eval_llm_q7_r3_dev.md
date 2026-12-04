# Answer-layer evaluation

Run 2026-10-24T14:54:47+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 24/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 121 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 2.0 |
| latency_max_s | 3.88 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T14:56:24+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 24 | 85 | 24 | 1 | 0.773 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Once established, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are ap _(judge: The cited text does not explicitly state that predatory mites will provide biological control indefinitely without further augmentation unless nonselective insecticides are applied. It only mentions that insecticides, miticides, and…)_
- **How do weeds around the field affect lygus bug problems?** — Divide the field into blocks and sample four 200-foot lengths of row in each block using a beat sheet. _(judge: The cited text describes the method of dividing the field into blocks and sampling four 200-foot lengths of row in each block using a beat sheet, but it does not specify the exact timing or the condition of using a beat sheet as stated in…)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **What damage do aphids cause on strawberry plants?** — Insecticide applications may be necessary in Southern California if spring weather is conducive to aphid development, but are rarely needed in Central Coast fie _(judge: The cited text states that insecticide applications may be necessary in Southern California and occasionally in Central Coast fields, but the claim specifies 'rarely needed in Central Coast fields' which is not explicitly stated.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most active. _(judge: The cited text supports applying baits during fall and spring but does not specify metaldehyde baits specifically.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply metaldehyde baits if damaging numbers of slugs are present. _(judge: The cited text supports applying baits if damaging numbers of slugs are present but does not specify metaldehyde baits specifically.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom using the shaking method or the chemical-soaked container method. _(judge: The text describes two methods for sampling thrips but does not specify the shaking method as the only or primary method for counting thrips per blossom.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Check the trap weekly for small flies with dark spots at the tip of their wings, which are male spotted-wing drosophila. _(judge: The cited text mentions checking the trap for small flies with dark spots at the tip of their wings, but it does not specify that these are male spotted-wing drosophila.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves, but it does not specify this as the only or primary method of monitoring.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions. Look for signs of leaf or stem cutting, especially after weeding. _(judge: The cited text mentions looking for signs of leaf or stem cutting after weeding, but it does not specifically mention watching edges of fields.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring. For best results, spray late in the day or evening. _(judge: The cited text recommends spot treating and spraying late in the day or evening, but it specifies that baits should be applied immediately after weeding, not foliar sprays.)_
- **How can I manage cutworms in strawberries?** — Spot treating is recommended if using foliar sprays. Make applications immediately after weeding when evidence of substantial leaf or stem cutting is noted. _(judge: The cited text recommends spot treating and specifies when to apply baits after weeding, but it does not mention applying foliar sprays immediately after weeding.)_
- **What can I do about leafrollers in strawberries?** — Look for leaf rolls made by larvae, usually consisting of one or more mid-aged strawberry leaves webbed together. _(judge: The text mentions leaf rolls made by larvae consisting of one or more mid-aged strawberry leaves webbed together, but it does not specify that these are the only or primary form of leaf rolls.)_
- **What can I do about leafrollers in strawberries?** — Apply sprays of Bacillus thuringiensis or the Entrust formulation of spinosad on organically certified strawberries. _(judge: The text mentions using sprays of Bacillus thuringiensis and the Entrust formulation of spinosad on organically certified strawberries, but it does not specify that these are the only options or that they should be applied together.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries but does not specify that these holes can be distinguished from slug damage by the absence of slime trails.)_
- **How do root weevils damage strawberry plants?** — Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, which can be distinguished by their appearance. _(judge: The text mentions Fuller rose beetle, black vine weevil, and woods weevil but does not explicitly state they can be distinguished by appearance.)_
- **How do root weevils damage strawberry plants?** — Wilting, stunting, and reddening of plants are the first signs of root weevil damage. _(judge: The text mentions wilting, stunting, and reddening as signs of damage but does not explicitly state they are the first signs.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae in strawberries, especially in April and warmer temperatures. _(judge: The text mentions monitoring corn earworms in spring and when temperatures warm, but does not specify April or warmer temperatures specifically.)_
- **How should I manage corn earworm on strawberries?** — Most effective against younger larvae, as it takes 147 degree-days greater than 55ºF for the larvae to develop from newly hatched larvae to fourth instars. _(judge: The text states that most insecticides are more effective against early instars and provides the degree-day information, but it does not specify that spinosad is the most effective against younger larvae.)_
- **How do nematodes affect strawberries and how can they be managed?** — Biological control options are limited, and preliminary research did not show success using commercially available parasitic nematodes for control of beetle lar _(judge: The cited text mentions preliminary research did not show success using commercially available parasitic nematodes for control of beetle larvae infesting strawberry roots, but it does not specify that biological control options are limited.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. _(judge: The text supports that pillbugs curl into a ball and sowbugs scurry away when disturbed, but it does not specify that sowbugs 'scurry away' as a defining characteristic.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with a flattened back, about 1/3 to 3/4 inch long, and can be distinguished from pillbugs by their inability to curl into  _(judge: The cited text does not specify the back being flattened for sowbugs, only that it is more flattened compared to pillbugs. The rest of the claim is supported.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, which can be identified by their nymphs hidden beneath the spittle and their adults, which are robust and blackish _(judge: The text describes the color and appearance of adults but does not mention the robustness or the specific colors (blackish, tan, yellow) for all spittlebugs.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Spittlebugs develop through three life stages: egg, nymph, and adult. Adults can be up to 1/2 inch long and can feed and move among plant parts for up to 6 mont _(judge: The text supports the three life stages and the length of time adults can feed and move among plant parts, but it does not specify that adults can be up to 1/2 inch long.)_

Unsupported steps:
- **local-ollama** — No specific treatment is recommended unless the population is high. If necessary, cultural practices such as vernalization of transplants can be used to favor vigorous plants. _(judge: The cited text discusses treatment for spider mites, not spittlebugs, and does not mention vernalization of transplants for spittlebugs.)_
