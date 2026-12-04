# Answer-layer evaluation

Run 2026-10-24T12:43:25+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 19/20 |
| in_scope_right_pest_cited | 19/20 |
| in_scope_expected_category | 10/10 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 91 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.011 |
| latency_median_s | 3.6 |
| latency_max_s | 8.0 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T12:46:42+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 19 | 65 | 20 | 0 | 0.765 |

Unsupported steps:

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-25T02:59:17+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 19 | 63 | 22 | 0 | 0.741 |

Partial steps (what the judge says the source does not cover):
- **How can I tell if spider mites are on my strawberry plants?** — Use a hand lens or mite-brushing machine to count mites on the undersurface of mid-tier leaves. _(judge: The text mentions using a hand lens or a mite-brushing machine to count mites, but it does not specify counting on the undersurface of mid-tier leaves or using a mite-brushing machine to count mites specifically.)_
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis is the most commonly used and effective for twospotted spider mite suppression. _(judge: The cited text states that Phytoseiulus persimilis is the most commonly used for spider mite suppression but does not explicitly state it is the most effective for twospotted spider mite suppression.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **How do I keep slugs from damaging ripe strawberries?** — Make raised beds and ensure proper drainage to reduce slug habitat. _(judge: The text mentions making raised beds and ensuring proper drainage but does not explicitly state it is to reduce slug habitat.)_
- **How do I keep slugs from damaging ripe strawberries?** — Install copper barriers around the planting area to prevent slugs from accessing the plants. _(judge: The text mentions putting copper barriers around planter boxes to keep snails and slugs out, but not necessarily around the entire planting area.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply slug baits during fall and spring when slugs are most active on the ground surface. _(judge: The text suggests applying baits during fall and spring when slugs are most active, but does not specify fall and spring as the only times.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom when flowers are shaken onto a flat dark-colored surface to determine the treatment threshold. _(judge: The text states to consider spraying if 10 thrips per blossom are found, but it also provides an alternative method that finds more thrips and thus has a higher threshold.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Check the trap weekly for small flies with dark spots at the tip of their wings. _(judge: The text mentions checking traps weekly for small flies with dark spots at the tip of their wings, but it does not specify this for the yeast-sugar-water mix trap specifically.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify it as a primary recommendation.)_
- **How can I manage cutworms in strawberries?** — Watch field edges for cutworm invasions and monitor for damage, especially on young plants. _(judge: The cited text advises watching field edges for cutworm invasions and monitoring for damage, but it does not specify focusing on young plants.)_
- **How can I manage cutworms in strawberries?** — Make spot treatments or foliar sprays late in the day or evening if damage is occurring. _(judge: The cited text advises making spot treatments or foliar sprays late in the day or evening if damage is occurring, but it does not specify the exact timing for all treatments.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Symphylans damage strawberry roots, retarding plant growth and causing slow growth in larger plants. _(judge: The cited text states that symphylans damage strawberry roots and retard plant growth, but it does not specifically mention causing slow growth in larger plants.)_
- **What can I do about leafrollers in strawberries?** — Look for leaf rolls made by larvae, usually consisting of one or more mid-aged strawberry leaves webbed together. _(judge: The cited text mentions leaf rolls made by larvae consisting of one or more mid-aged strawberry leaves webbed together, but it does not specify that these are always made of mid-aged leaves or that they are the only type of shelters larvae…)_
- **What can I do about leafrollers in strawberries?** — Apply sprays of Bacillus thuringiensis or the Entrust formulation of spinosad on organically certified strawberries. _(judge: The cited text mentions using sprays of Bacillus thuringiensis and the Entrust formulation of spinosad on organically certified strawberries, but it does not specify that these are the only options or that they should be applied together.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states that earwig damage can be distinguished from slug damage by the absence of slime trails, but it does not specify small, deep holes in strawberry fruit.)_
- **How do root weevils damage strawberry plants?** — Larvae feed on roots and crowns, causing wilting and stunting. Adults feed on foliage, creating scalloped leaf damage. _(judge: The cited text states that larvae feed on roots and crowns, causing wilting and stunting, and adults feed on foliage, creating scalloped leaf damage, but it does not specify that this applies to root weevils specifically.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in spring. _(judge: The text mentions monitoring for corn earworm in spring but does not specify the need to monitor for eggs and larvae specifically in spring.)_
- **How should I manage corn earworm on strawberries?** — Larvae damage strawberries by burrowing into fruit, causing visible brown patches and seedy appearance. _(judge: The text states larvae cause damage but does not mention visible brown patches and seedy appearance specifically.)_
- **How should I manage corn earworm on strawberries?** — Plant early maturing sweet corn as trap crops to reduce contamination by corn earworm. _(judge: The text suggests planting early maturing sweet corn as trap crops but does not specify reducing contamination by corn earworm.)_
- **How do nematodes affect strawberries and how can they be managed?** — Discuss possible biological control solutions with local farm advisors, as preliminary research did not show success using commercially available parasitic nema _(judge: The cited text mentions preliminary research did not show success using commercially available parasitic nematodes for control of beetle larvae infesting strawberry roots, but it does not specifically mention discussing biological control…)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The cited text describes loopers as having several white stripes down their backs, not specifically a narrow white stripe along each side and several narrow lines down the back.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for signs of feeding such as irregular holes in leaves, especially older leaves. _(judge: The cited text mentions that loopers eat irregular holes in leaves, most often older leaves, but does not specify monitoring for signs of feeding.)_

Unsupported steps:
