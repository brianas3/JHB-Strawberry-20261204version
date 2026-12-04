# Answer-layer evaluation

Run 2026-10-24T12:32:06+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 19/20 |
| in_scope_right_pest_cited | 19/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 94 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 4.1 |
| latency_max_s | 10.97 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T12:34:23+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 19 | 63 | 19 | 2 | 0.75 |

Unsupported steps:
- **local-ollama** — Once established on perennials, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are applied that kill the predators. _(judge: The cited text does not provide information about the indefinite reproduction and biological control of predatory mites on perennials without further augmentation.)_
- **local-ollama** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text does not specify a frequency of checking for aphids as 'at least twice a week' when plants are growing rapidly.)_

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-25T02:56:32+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 19 | 63 | 19 | 2 | 0.75 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis are the predatory mites that can be released against twospotted spider mites. _(judge: The text mentions Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis as commonly used for spider mite suppression, but it does not explicitly state they are released against twospotted spider mites specifically.)_
- **What damage do aphids cause on strawberry plants?** — A complex of at least seven species of primary parasites and generalist predators such as syrphid fly or green lacewing larvae can help control aphid population _(judge: The cited text mentions a complex of at least seven species of primary parasites and generalist predators such as syrphid fly or green lacewing larvae, but it does not explicitly state that they can help control aphid populations.)_
- **Which natural enemies help control aphids?** — Look for signs of natural enemies like lady beetles, lacewings, syrphid fly larvae, and parasitic wasps. _(judge: The text mentions natural enemies but does not explicitly advise looking for them.)_
- **Which natural enemies help control aphids?** — Check plants regularly, especially in late spring when temperatures are 65°-80°F, for aphids and natural enemies. _(judge: The text advises checking plants regularly and mentions temperatures but does not specify exactly 65°-80°F.)_
- **How do I keep slugs from damaging ripe strawberries?** — Slugs feed on ripe fruit and leaves, creating rough holes and ragged edges. _(judge: The text states slugs create rough holes in fruit and ragged holes in leaves, but does not specify rough holes in leaves.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most active. _(judge: The text suggests applying baits in fall and spring but does not specify the exact products or rates mentioned in the claim.)_
- **How do I keep slugs from damaging ripe strawberries?** — Choose resistant plant varieties, such as those with highly scented foliage. _(judge: The text mentions choosing plants with highly scented foliage to deter snails and slugs, but does not specify resistant strawberry varieties.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface. _(judge: The text mentions counting 10 thrips per blossom when flowers are shaken onto a dark surface, but it also provides an alternative method that is more accurate and requires a higher threshold.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Use yeast-sugar-water mix in a 500-ml Nalgene bottle with holes drilled in the lid to trap flies. _(judge: The text describes using a yeast-sugar-water mix in a bottle trap but does not specify a 500-ml Nalgene bottle or holes drilled in the lid.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Inspect cherry or blueberry fruit for premature ripening or punctures, indicating spotted-wing drosophila activity. _(judge: The text advises inspecting cherry or blueberry fruit for damage but does not explicitly mention premature ripening or punctures for strawberries.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for cyclamen mites. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as a specific action for cyclamen mites alone.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring, especially late in the day or evening. _(judge: The cited text advises using insecticidal baits or spot treatments if damage is occurring, but it does not specify applying them late in the day or evening.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — They damage strawberry roots, slowing plant growth and retarding overall plant development. _(judge: The cited text states that symphylans damage roots and retard plant growth, but it does not specifically mention strawberry roots or retarding overall plant development.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create holes in strawberries but does not specify them as 'small and deep'. It also mentions checking for slime trails to distinguish from slug damage, but does not specify the absence of slime trails as a…)_
- **How do root weevils damage strawberry plants?** — Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, distinguished by their appearance and behavior. _(judge: The text mentions Fuller rose beetle, black vine weevil, and woods weevil but does not explicitly state they are root weevils or distinguish them by appearance and behavior.)_
- **How do root weevils damage strawberry plants?** — Examine roots for C-shaped grubs if plants wilt, appear stunted, or reddish. Cold temperatures can also cause reddening. _(judge: The text suggests examining roots for C-shaped grubs if plants wilt, appear stunted, or reddish, but it does not specify that cold temperatures can cause reddening.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in spring. _(judge: The cited text mentions monitoring for corn earworm in spring but does not specify monitoring for eggs and larvae specifically in spring.)_
- **What organic options are there for spider mite control?** — Release predatory mites like Neoseiulus californicus or Amblyseius andersoni. _(judge: The cited text recommends releasing predatory mites like Neoseiulus californicus and Amblyseius andersoni, but does not specify the exact release rate or conditions (cool mornings, avoiding high dry winds) mentioned in the claim.)_
- **How do nematodes affect strawberries and how can they be managed?** — For growers not satisfied with nonchemical methods, use of additional techniques such as fumigation can provide better control but may not be as cost-effective. _(judge: The cited text mentions that additional techniques such as fumigation can provide better control but does not explicitly state that they may not be as cost-effective.)_

Unsupported steps:
- **local-ollama** — Once established on perennials, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are applied that kill the predators. _(judge: The cited text does not provide information about the indefinite reproduction and biological control of predatory mites on perennials without further augmentation.)_
- **local-ollama** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text does not specify a frequency of checking for aphids as 'at least twice a week when plants are growing rapidly'.)_
