# Answer-layer evaluation

Run 2026-11-09T20:08:12+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama@qwen2.5:7b |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 24/28 |
| in_scope_right_pest_cited | 24/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 119 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.008 |
| latency_median_s | 2.1 |
| latency_max_s | 4.14 |

## Wrong or failed items

- **local-ollama@qwen2.5:7b** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama@qwen2.5:7b** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama@qwen2.5:7b** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

Repair pass `selfcheck` (writer `local-ollama@qwen2.5:7b`) over `answer_eval_p5q7_r1_dev`: answers 24, flagged 23, rewritten 16, same_text 3, dropped 3, kept_original 1, unavailable 0, lost_answer 0.

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:10:18+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama@qwen2.5:7b | 24 | 92 | 14 | 1 | 0.86 |

Partial steps (what the judge says the source does not cover):
- **How do I keep slugs from damaging ripe strawberries?** — Choose resistant plant varieties, such as those with highly scented foliage, to reduce damage from slugs. _(judge: The text mentions choosing plants with highly scented foliage to reduce attractiveness to snails and slugs, but it does not specify that these plants reduce damage from slugs.)_
- **How do I keep slugs from damaging ripe strawberries?** — Choose resistant plant varieties, such as those with highly scented foliage. _(judge: The text mentions choosing plants with highly scented foliage to reduce attractiveness to snails and slugs, but it does not specify that these plants reduce damage from slugs.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface and thrips are counted. _(judge: The cited text suggests counting thrips after shaking flowers onto a dark surface, but also provides an alternative method with a higher threshold.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify this as the only or primary method of monitoring.)_
- **How can I manage cutworms in strawberries?** — Monitor edges of fields for evidence of substantial leaf or stem cutting, especially after weeding. _(judge: The cited text mentions monitoring after weeding but does not specify the edges of fields.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is observed. For best results, make applications immediately after weeding when evidence of substantial le _(judge: The cited text mentions applying baits after weeding but does not specify spot treatments.)_
- **What can I do about leafrollers in strawberries?** — Look for leaf rolls made by larvae, usually consisting of one or more strawberry leaves webbed together. _(judge: The text mentions leaf rolls made by larvae consisting of one or more strawberry leaves webbed together, but it does not specify that larvae always make leaf rolls consisting of one or more leaves.)_
- **What can I do about leafrollers in strawberries?** — Apply sprays of Bacillus thuringiensis or the Entrust formulation of spinosad on organically certified strawberries. _(judge: The text mentions using sprays of Bacillus thuringiensis and the Entrust formulation of spinosad on organically certified strawberries, but it does not specify applying both together.)_
- **How do earwigs damage strawberry fruit?** — Earwig feeding results in small deep holes in the fruit that can only be distinguished from slug damage by the absence of slime. _(judge: The text states earwigs cause small deep holes in fruit but does not specify that these holes can only be distinguished from slug damage by the absence of slime.)_
- **How do root weevils damage strawberry plants?** — Look for wilting, stunted, or reddish plants, and examine roots for C-shaped grubs to confirm root weevil larvae presence. _(judge: The text mentions wilting, stunted plants, and examining roots for C-shaped grubs, but does not mention reddish plants.)_
- **How do root weevils damage strawberry plants?** — Root weevil larvae feed on roots and crowns, causing extensive damage and wilting of plants. _(judge: The text states larvae feed on roots and crowns and cause wilting, but does not explicitly state extensive damage or stunting.)_
- **How do nematodes affect strawberries and how can they be managed?** — Consider using biological control methods, though preliminary research did not show success using them for control of beetle larvae infesting strawberry roots. _(judge: The cited text mentions biological control methods but also notes that preliminary research did not show success using them for control of beetle larvae infesting strawberry roots, which is a specific detail not mentioned in the claim.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Adult spittlebugs are robust and can be blackish, brown, tan, yellow, or a mottled mix of these colors. _(judge: The text states that meadow spittlebugs can be blackish, brown, tan, yellow, or a mottled mix, but it does not generalize this to all adult spittlebugs.)_
- **What can home gardeners do about strawberry crown moth?** — Insecticides are usually not effective against strawberry crown moth. _(judge: The cited text states that insecticides are usually not effective, but does not specify against which pest.)_

Unsupported steps:
- **local-ollama@qwen2.5:7b** — Monitor for signs of feeding such as leaflets with holes, feces, and caterpillars feeding at the edge of a hole. _(judge: The cited text does not mention signs of feeding such as leaflets with holes, feces, and caterpillars feeding at the edge of a hole.)_
