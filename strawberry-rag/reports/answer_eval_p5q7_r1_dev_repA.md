# Answer-layer evaluation

Run 2026-11-09T20:08:10+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 24/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 121 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.008 |
| latency_median_s | 2.1 |
| latency_max_s | 4.14 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

Repair pass `rewrite` (writer `local-ollama@qwen2.5:7b`) over `answer_eval_p5q7_r1_dev`: answers 24, flagged 21, rewritten 6, same_text 10, dropped 1, kept_original 4, unavailable 0, lost_answer 0.

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:10:24+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 24 | 87 | 19 | 3 | 0.798 |

Partial steps (what the judge says the source does not cover):
- **How do weeds around the field affect lygus bug problems?** — Divide the field into blocks and sample four 200-foot lengths of row in each block using a beat sheet. _(judge: The cited text describes the method of dividing the field into blocks and sampling four 200-foot lengths of row in each block using a beat sheet, but it does not specify the exact timing of this action as February or the exact purpose of…)_
- **What damage do aphids cause on strawberry plants?** — Aphids can be identified by their presence on the underside of leaves, especially in late spring when temperatures are 65°-80°F. _(judge: The text states aphids are prevalent on the underside of leaves and cause damage in late spring at 65°-80°F, but it does not specify identifying aphids solely by these conditions.)_
- **Which natural enemies help control aphids?** — Prune out aphid-infested areas to reduce habitat and improve pesticide application. _(judge: The cited text mentions pruning out aphid-infested areas to reduce habitat and improve pesticide application, but the claim adds the detail about improving pesticide application, which is not explicitly stated in the text.)_
- **How do I keep slugs from damaging ripe strawberries?** — Choose plants that are not attractive to snails and slugs, such as those with highly scented foliage. _(judge: The text suggests choosing plants that are not attractive to snails and slugs, but it does not specify highly scented foliage.)_
- **How do I keep slugs from damaging ripe strawberries?** — Choose resistant plant varieties, such as those with highly scented foliage. _(judge: The text suggests choosing plants that are not attractive to snails and slugs, but it does not specify highly scented foliage.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface. _(judge: The cited text mentions counting 10 thrips per blossom when flowers are shaken onto a dark surface, but it also provides an alternative method that is more effective and requires a higher threshold.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Check the trap weekly for small flies with dark spots at the tip of their wings, which confirm the presence of spotted-wing drosophila. _(judge: The cited text mentions checking for small flies with dark spots at the tip of their wings, but it does not specify the frequency (weekly) or the exact trap type (yeast-sugar-water mix).)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as a primary action for damage symptoms.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is observed. For best results, spray late in the day or evening. _(judge: The cited text recommends spot treating and spraying late in the day or evening, but it specifies different conditions for using insecticidal baits and foliar sprays.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is observed. For best results, spray late in the day or evening. _(judge: The cited text recommends spot treating and spraying late in the day or evening, but it specifies different conditions for using insecticidal baits and foliar sprays.)_
- **What can I do about leafrollers in strawberries?** — Apply sprays of Bacillus thuringiensis or the Entrust formulation of spinosad on organically certified strawberries. _(judge: The cited text mentions using sprays of Bacillus thuringiensis and the Entrust formulation of spinosad on organically certified strawberries, but it does not specify that these are the only options or that they should be used together.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries and distinguishes damage from slugs by the absence of slime trails, but it does not specify 'small, deep holes' as the distinguishing feature.)_
- **How do root weevils damage strawberry plants?** — Look for wilting, stunted, or reddish plants, and examine roots for C-shaped grubs to confirm root weevil larvae presence. _(judge: The text mentions wilting, stunted plants, and examining roots for C-shaped grubs, but does not mention reddish plants.)_
- **How do root weevils damage strawberry plants?** — Root weevil larvae feed on roots and crowns, causing extensive damage and wilting of plants. _(judge: The text states larvae feed on roots and crowns and cause wilting, but does not explicitly state extensive damage or stunting.)_
- **How do nematodes affect strawberries and how can they be managed?** — Consider using biological control methods. _(judge: The cited text lists biological control as a nonchemical alternative to nematicides, but it also mentions that preliminary research did not show success using them for control of beetle larvae infesting strawberry roots.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with a flattened back, about 1/3 to 3/4 inch long, and can be brown to dark gray. _(judge: The text describes sowbugs as having a flattened back, but does not specify they are soil-dwelling or their exact color range.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Spittlebugs produce foamy spittle when nymphs feed on plant tissue. Adults are robust and can be blackish, brown, tan, yellow, or a mix of these colors. _(judge: The cited text describes the nymphs producing spittle and the adults' colors but does not mention the adults being blackish, brown, tan, yellow, or a mix of these colors.)_
- **What can home gardeners do about strawberry crown moth?** — Prune off runners to encourage single plants to produce several crowns. Remove old, diseased leaves and discard them away from the planting area. _(judge: The cited text supports pruning runners and removing diseased leaves but does not mention encouraging single plants to produce several crowns or the timing of leaf removal.)_
- **What can home gardeners do about strawberry crown moth?** — Insecticides are usually not effective against strawberry crown moth, so they are not recommended. _(judge: The cited text states insecticides are usually not effective but does not specify they are not recommended for strawberry crown moth specifically.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Monitor for signs of feeding such as leaflets with holes, feces, and caterpillars feeding at the edge of a hole. _(judge: The cited text does not mention signs of feeding such as leaflets with holes, feces, and caterpillars feeding at the edge of a hole.)_
- **local-ollama@qwen2.5:7b** — Monitor for signs of damage, such as small, webless perforations in the newly expanding crown leaves, and larger, irregular holes in the foliage. _(judge: The cited text does not mention spittlebugs causing small, webless perforations or larger, irregular holes in foliage; it describes cutworm damage.)_
- **local-ollama@qwen2.5:7b** — Cultural practices such as vernalization of transplants that favor vigorous plants are key to minimizing damage from spittlebugs. _(judge: The cited text discusses cultural practices for spider mites, not spittlebugs.)_
