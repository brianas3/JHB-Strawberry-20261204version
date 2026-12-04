# Answer-layer evaluation

Run 2026-11-09T18:23:20+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 24/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 122 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.008 |
| latency_median_s | 2.1 |
| latency_max_s | 4.14 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T18:24:58+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 24 | 88 | 21 | 2 | 0.793 |

Partial steps (what the judge says the source does not cover):
- **What damage do aphids cause on strawberry plants?** — Aphids can be identified by their presence on the underside of leaves, especially in late spring when temperatures are 65°-80°F. _(judge: The text states aphids are often found on the underside of leaves and are prevalent in late spring when temperatures are 65°-80°F, but it does not specify that these conditions are definitive for identifying aphids.)_
- **Which natural enemies help control aphids?** — Prune out aphid-infested areas to reduce habitat and improve pesticide application. _(judge: The cited text mentions pruning out aphid-infested areas to reduce habitat, but it does not specifically mention improving pesticide application.)_
- **How do I keep slugs from damaging ripe strawberries?** — Slugs feed on ripe fruit and leaves, creating rough holes and ragged edges. _(judge: The text states slugs create rough holes in fruit and ragged holes in leaves, but does not mention rough holes in leaves.)_
- **How do I keep slugs from damaging ripe strawberries?** — Choose resistant plant varieties, such as those with highly scented foliage. _(judge: The text mentions choosing plants with highly scented foliage as resistant, but does not specify this for strawberries.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface. _(judge: The text mentions shaking flowers onto a dark surface to count thrips but also provides an alternative method with ethyl acetate or methyl isobutyl ketone, which is more accurate but has a higher threshold. The claim does not include this…)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Check the trap weekly for small flies with dark spots at the tip of their wings, which confirm the presence of spotted-wing drosophila. _(judge: The cited text mentions checking the trap for small flies with dark spots at the tip of their wings, but it does not specify that this confirms the presence of spotted-wing drosophila.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves, but it does not specify this as the only or primary method of monitoring.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions. Monitor for evidence of substantial leaf or stem cutting, especially after weeding. _(judge: The cited text mentions monitoring for substantial leaf or stem cutting after weeding, but does not specify watching edges of fields.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is observed. For best results, spray late in the day or evening. _(judge: The cited text mentions applying baits or spot treatments if damage is observed, but specifies timing after weeding rather than just late in the day or evening.)_
- **What can I do about leafrollers in strawberries?** — Look for leaf rolls made by larvae, usually consisting of one or more mid-aged strawberry leaves webbed together. _(judge: The text mentions leaf rolls made by larvae consisting of one or more mid-aged strawberry leaves webbed together, but it does not specify that these are always made of mid-aged leaves.)_
- **What can I do about leafrollers in strawberries?** — Apply sprays of Bacillus thuringiensis or the Entrust formulation of spinosad on organically certified strawberries. _(judge: The text mentions using sprays of Bacillus thuringiensis and the Entrust formulation of spinosad on organically certified strawberries, but it does not specify applying both together.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries but does not mention distinguishing them from slug damage by the absence of slime trails.)_
- **How do root weevils damage strawberry plants?** — Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, which can be distinguished by their appearance. _(judge: The text mentions Fuller rose beetle, black vine weevil, and woods weevil but does not explicitly state they can be distinguished by appearance.)_
- **How do root weevils damage strawberry plants?** — Look for wilting, stunted, or reddish plants, and examine roots for C-shaped grubs to confirm root weevil larvae presence. _(judge: The text suggests looking for wilting, stunted, or reddish plants and examining roots for C-shaped grubs, but it does not explicitly mention reddish plants as a symptom of root weevil larvae presence.)_
- **How do nematodes affect strawberries and how can they be managed?** — Consider using biological control methods, though their effectiveness is not well-established. _(judge: The cited text lists biological control as an alternative but also mentions that preliminary research did not show success using them for control of beetle larvae infesting strawberry roots, indicating that their effectiveness is not…)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The claim describes the appearance of loopers but does not mention the characteristic arching or looping motion or the leg details.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for signs of feeding such as leaflets with holes, feces, and caterpillars feeding at the edge of a hole. _(judge: The cited text mentions signs of feeding but does not specify the exact signs listed in the claim.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with a flattened back, about 1/3 to 3/4 inch long, and can be brown to dark gray. _(judge: The text does not specify that sowbugs are soil-dwelling or have a flattened back, though it does describe their size and color range.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The foamy spittle is produced by spittlebugs, which can be identified by their nymphs hidden beneath the spittle and their adults, which are robust and blackish _(judge: The text describes the nymphs and adults but does not specify the exact colors of the adults as robust and blackish, brown, tan, yellow, or a mottled mix of these colors.)_
- **What can home gardeners do about strawberry crown moth?** — Prune off runners to encourage single plants to produce several crowns. Remove old, diseased leaves and discard them away from the planting area. _(judge: The cited text supports pruning runners and removing diseased leaves but does not mention encouraging single plants to produce several crowns or the timing of leaf removal.)_
- **What can home gardeners do about strawberry crown moth?** — Insecticides are usually not effective against strawberry crown moth, so they are not recommended. _(judge: The cited text states insecticides are usually not effective, but does not specify they are not recommended for strawberry crown moth specifically.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Monitor for signs of damage, such as small, webless perforations in the newly expanding crown leaves, and larger, irregular holes in the foliage. _(judge: The cited text does not mention spittlebugs causing small, webless perforations or larger, irregular holes in foliage; these are described for cutworms.)_
- **local-ollama@qwen2.5:7b** — Cultural practices such as vernalization of transplants that favor vigorous plants are key to minimizing damage from spittlebugs. _(judge: The cited text discusses cultural practices for minimizing damage from spider mites, not spittlebugs.)_
