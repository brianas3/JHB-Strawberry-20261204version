# Answer-layer evaluation

Run 2026-11-09T17:56:13+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 105 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 2.5 |
| latency_max_s | 4.35 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — What can home gardeners do about strawberry crown moth?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T18:01:20+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 23 | 71 | 23 | 3 | 0.732 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis are the predatory mites that can be released against twospotted spider mites. _(judge: The text lists Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis as commonly used for spider mite suppression, but it does not specify they are used against twospotted spider mites specifically.)_
- **When should I spray for lygus bugs in strawberries?** — Apply a third spray around 799 degree-days after the first spray, which is early August. _(judge: The cited text specifies the third spray is around 799 degree-days after the first spray, but it does not specify early August as the exact timing.)_
- **How do weeds around the field affect lygus bug problems?** — Sample four 200-foot lengths of row in each block by using a beat sheet and checking one plant every 20 feet for lygus nymphs. _(judge: The cited text describes the monitoring method but does not specify the exact timing of checking one plant every 20 feet for lygus nymphs as stated in the claim.)_
- **Which natural enemies help control aphids?** — Among the most important natural enemies are various species of parasitic wasps that lay their eggs inside aphids, turning them into discolored, round 'mummies' _(judge: The text states that parasitic wasps lay eggs inside aphids, turning them into mummies, but does not specify the color or roundness of the mummies.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most mobile on the ground surface in search of food and mates. _(judge: The cited text mentions applying baits during fall and spring when slugs are most mobile, but it does not specify the exact timing or conditions for bait application as detailed in the claim.)_
- **How do I keep slugs from damaging ripe strawberries?** — Place copper barriers around the beds to keep slugs from crawling in. _(judge: The cited text mentions placing copper barriers around the box to keep snails and slugs from crawling in, but the claim generalizes this to placing barriers around the beds.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface. _(judge: The text states to count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface, but it also mentions an alternative method with a higher threshold.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for any damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as the only or primary method.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions. Monitor for signs of leaf or stem cutting, especially after weeding. _(judge: The cited text mentions monitoring for signs of leaf or stem cutting after weeding but does not specify watching edges of fields to detect cutworm invasions.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is detected. For best results, spray late in the day or evening. _(judge: The cited text recommends applying insecticidal baits or spot treatments if damage is detected but specifies that for best results, foliar sprays should be applied late in the day or evening, not baits.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — They damage strawberry roots, slowing plant growth and retarding overall plant development. _(judge: The cited text states that symphylans damage roots and retard plant growth, but it does not specifically mention strawberries or slow plant growth and retarding overall plant development.)_
- **What can I do about leafrollers in strawberries?** — Look for larvae rolling leaves and creating webbing, or small holes in fruit. _(judge: The text mentions larvae rolling leaves and creating webbing, but does not explicitly mention small holes in fruit.)_
- **What can I do about leafrollers in strawberries?** — Remove dead vegetation from fields to reduce overwintering populations. _(judge: The text suggests removing dead vegetation to reduce overwintering populations, but does not specify it is for all leafrollers.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries and distinguishes damage from slugs by the absence of slime trails, but it does not specify 'small, deep holes' as the distinguishing feature.)_
- **How do root weevils damage strawberry plants?** — Root weevils damage strawberry plants by feeding on roots and crowns, causing wilting and stunting. _(judge: The text states larvae feed on roots and cause wilting, but does not explicitly state they cause stunting.)_
- **How do root weevils damage strawberry plants?** — Root weevil larvae have curved, white or pink bodies that are about 0.38 inch (9.7 mm) long when fully grown. They have distinct brown heads and no legs. _(judge: The text describes larvae but does not specify the species or provide a range of sizes for all species.)_
- **How should I manage corn earworm on strawberries?** — Maintain proper pH of the spray tank water to ensure maximum efficacy of the insecticides. _(judge: The cited text mentions maintaining proper pH of the spray tank water for maximum efficacy of spinosad, but not for all insecticides.)_
- **What organic options are there for spider mite control?** — Apply Organic JMS Stylet oil at 72 fl oz per 75 gal of water. _(judge: The cited text mentions Organic JMS Stylet oil but does not specify the exact rate of 72 fl oz per 75 gal of water.)_
- **How do I identify cabbage looper caterpillars?** — Use a leaf-brushing machine to find eggs and observe when egg hatch begins. _(judge: The cited text mentions using a leaf-brushing machine to find eggs, but it does not specify using it to observe when egg hatch begins.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. _(judge: The text states that pillbugs curl into a ball and sowbugs scurry away, but it does not specify that sowbugs cannot roll into a ball.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with an oval, flattened body, 1/3 to 3/4 inch long, and a hard, segmented covering. _(judge: The text supports the body shape and covering but does not specify sowbugs are soil-dwelling.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, which can be identified by their nymphs hidden beneath the spittle and their adults, which are robust and blackish _(judge: The text describes the nymphs and adults of spittlebugs, but the specific coloration of adults is detailed only for the meadow spittlebug, not all spittlebugs.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects. They are usually yellowish and resemble mealworms. _(judge: The claim omits the detail about legs.)_
- **What do wireworms look like?** — Adults are click beetles. _(judge: The claim omits the detail about not weakening older plants.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — For non-organic fields, use directed sprays that penetrate the foliage canopy at a sufficient volume. _(judge: The text does not provide specific instructions for non-organic fields regarding directed sprays.)_
- **local-ollama@qwen2.5:7b** — Monitor for signs of damage, such as irregular holes in the foliage and the central growing point of young plants being eaten. _(judge: The cited text does not mention monitoring for damage such as irregular holes or eating of the central growing point; these details are about cutworm damage, not spittlebugs.)_
- **local-ollama@qwen2.5:7b** — Cultural practices such as vernalization of transplants that favor vigorous plants are key to minimizing damage from spittlebugs. _(judge: The cited text discusses cultural practices for minimizing damage from spider mites, not spittlebugs.)_

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T18:44:11+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 23 | 72 | 22 | 3 | 0.742 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis are the predatory mites that can be released against twospotted spider mites. _(judge: The text lists Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis as commonly used for spider mite suppression, but it does not specify they are used against twospotted spider mites specifically.)_
- **When should I spray for lygus bugs in strawberries?** — Apply a third spray around 799 degree-days after the first spray, which is early August. _(judge: The cited text specifies the third spray is around 799 degree-days after the first spray, but it does not specify early August as the exact timing.)_
- **How do weeds around the field affect lygus bug problems?** — Sample four 200-foot lengths of row in each block by using a beat sheet and checking one plant every 20 feet for lygus nymphs. _(judge: The cited text describes the method of sampling for lygus nymphs but does not specify the exact method of checking one plant every 20 feet as stated in the claim.)_
- **Which natural enemies help control aphids?** — Among the most important natural enemies are various species of parasitic wasps that lay their eggs inside aphids, turning them into discolored, round 'mummies' _(judge: The text describes parasitic wasps laying eggs inside aphids and turning them into mummies, but it does not specify that the mummies are discolored and round.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most mobile on the ground surface in search of food and mates. _(judge: The cited text mentions applying baits during fall and spring but does not specify the exact timing or conditions for application as detailed in the claim.)_
- **How do I keep slugs from damaging ripe strawberries?** — Place copper barriers around the beds to keep slugs from crawling in. _(judge: The cited text mentions placing copper barriers around the box to keep snails and slugs from crawling in, but the claim generalizes this to around the beds.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface. _(judge: The text mentions counting 10 thrips per blossom when flowers are shaken onto a dark surface, but it also provides an alternative method that is more accurate and requires a higher threshold.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for any damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as the only or primary method of monitoring.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions. Monitor for signs of leaf or stem cutting, especially after weeding. _(judge: The cited text mentions monitoring for signs of leaf or stem cutting after weeding but does not specify watching edges of fields to detect cutworm invasions.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is detected. For best results, spray late in the day or evening. _(judge: The cited text recommends applying insecticidal baits or spot treatments if damage is detected but specifies that for best results, foliar sprays should be applied late in the day or evening, not baits.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — They damage strawberry roots, slowing plant growth and retarding overall plant development. _(judge: The cited text states that symphylans damage roots and retard plant growth, but it does not specifically mention strawberries or slow plant growth and retarding overall plant development.)_
- **What can I do about leafrollers in strawberries?** — Look for larvae rolling leaves and creating webbing, or small holes in fruit. _(judge: The text mentions larvae rolling leaves and creating webbing, but does not explicitly mention small holes in fruit.)_
- **What can I do about leafrollers in strawberries?** — Remove dead vegetation from fields to reduce overwintering populations. _(judge: The text suggests removing dead vegetation to reduce overwintering populations, but does not specify it is for all leafrollers.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries and distinguishes damage from slugs by the absence of slime trails, but it does not specify the holes are 'small' in relation to distinguishing from slug damage.)_
- **How do root weevils damage strawberry plants?** — Root weevils damage strawberry plants by feeding on roots and crowns, causing wilting and stunting. _(judge: The text states larvae feed on roots and cause wilting, but does not explicitly state they cause stunting.)_
- **How do root weevils damage strawberry plants?** — Root weevil larvae have curved, white or pink bodies that are about 0.38 inch (9.7 mm) long when fully grown. They have distinct brown heads and no legs. _(judge: The text describes larvae as curved, white or pink, about 0.38 inch long, with distinct brown heads and no legs, but does not specify the species of weevil.)_
- **How should I manage corn earworm on strawberries?** — Maintain proper pH of the spray tank water to ensure maximum efficacy of the insecticides. _(judge: The cited text mentions maintaining proper pH of the spray tank water for maximum efficacy of spinosad, but not for all insecticides.)_
- **What organic options are there for spider mite control?** — Apply Organic JMS Stylet oil at 72 fl oz per 75 gal of water. _(judge: The cited text mentions Organic JMS Stylet oil but does not specify the exact rate of 72 fl oz per 75 gal of water.)_
- **How do I identify cabbage looper caterpillars?** — Use a leaf-brushing machine to find eggs and observe when egg hatch begins. _(judge: The cited text mentions using a leaf-brushing machine to find eggs, but it does not specify using it to observe when egg hatch begins.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. _(judge: The text states that pillbugs curl into a ball and sowbugs scurry away, but it does not specify that sowbugs cannot roll into a ball.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with an oval, flattened body, 1/3 to 3/4 inch long, and a hard, segmented covering. _(judge: The text supports the body shape and size but does not specify sowbugs are soil-dwelling or mention their exact body covering description.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, which can be identified by their nymphs hidden beneath the spittle and their adults, which are robust and blackish _(judge: The text describes the nymphs and adults of spittlebugs, but does not mention the robust and blackish, brown, tan, yellow, or mottled mix of colors for adults in the context of meadow spittlebug only, not generally.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects. They are usually yellowish and resemble mealworms. _(judge: Adds detail about legs not mentioned)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — For non-organic fields, use directed sprays that penetrate the foliage canopy at a sufficient volume. _(judge: The text does not mention directed sprays for non-organic fields.)_
- **local-ollama@qwen2.5:7b** — Monitor for signs of damage, such as irregular holes in the foliage and the central growing point of young plants being eaten. _(judge: The cited text does not mention spittlebugs causing irregular holes or eating the central growing point of young plants; these are described for cutworms.)_
- **local-ollama@qwen2.5:7b** — Cultural practices such as vernalization of transplants that favor vigorous plants are key to minimizing damage from spittlebugs. _(judge: The cited text discusses cultural practices for minimizing damage from spider mites, not spittlebugs.)_
