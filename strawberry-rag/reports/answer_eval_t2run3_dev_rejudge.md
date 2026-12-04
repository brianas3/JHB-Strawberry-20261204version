# Answer-layer evaluation

Run 2026-10-24T12:58:03+00:00 on `eval/answer_queries.yaml`.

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
| latency_median_s | 2.3 |
| latency_max_s | 18.36 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T12:59:18+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 19 | 63 | 16 | 0 | 0.797 |

Unsupported steps:

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-25T03:01:46+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 19 | 63 | 16 | 0 | 0.797 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis are the predatory mites that can be released against twospotted spider mites. _(judge: The text mentions Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis as commercially available for release against spider mites, but it does not specify they are all used against twospotted spider mites.)_
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries, with straw-colored, large and hollow seeds. _(judge: The text states that straw-colored, large and hollow seeds are a good indication of lygus bug damage, but it does not specify that all irregularly shaped, cat-faced strawberries will have these characteristics.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week when plants are growing rapidly, to catch infestations early. _(judge: The cited text suggests checking plants regularly for aphids, but does not specify at least twice a week when plants are growing rapidly.)_
- **What damage do aphids cause on strawberry plants?** — Insecticide applications may be necessary in Southern California if spring weather is conducive to aphid development, but are not typically required in Central  _(judge: The cited text states that insecticide applications may be necessary in Southern California and occasionally in Central Coast fields, but the claim specifies that they are not typically required in Central Coast fields, which is a stronger…)_
- **Which natural enemies help control aphids?** — Remove sources of aphids from surrounding areas, such as aphid-infested weeds. _(judge: The cited text mentions removing sources of aphids from surrounding areas, but it does not specifically mention aphid-infested weeds.)_
- **How do I keep slugs from damaging ripe strawberries?** — Make raised beds and ensure proper drainage to reduce slug habitat. _(judge: The text mentions making raised beds and ensuring proper drainage but does not explicitly state it is to reduce slug habitat.)_
- **How do I keep slugs from damaging ripe strawberries?** — Install copper barriers around the planting area to prevent slugs from entering. _(judge: The text specifies putting copper barriers around the box, not necessarily the entire planting area.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply metaldehyde baits during fall and spring when slugs are most active. _(judge: The text suggests applying baits during fall and spring but does not specify metaldehyde baits specifically.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom using the shaking method or the chemical-soaked container method. _(judge: The text mentions shaking flowers to count thrips but specifies a different threshold for the chemical-soaked container method.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Check the trap weekly for small flies with dark spots at the tip of their wings, which are male spotted-wing drosophila. _(judge: The text mentions checking for small flies with dark spots at the tip of their wings, but it does not specify that these are male spotted-wing drosophila.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for damage symptoms. _(judge: The cited text mentions monitoring newly unfolding leaves but does not specify this as the primary monitoring method.)_
- **How can I manage cutworms in strawberries?** — Use insecticidal baits or make spot treatments if damage is occurring, especially late in the day or evening. _(judge: The cited text advises using insecticidal baits or making spot treatments if damage is occurring, but it does not specify the timing of application as 'especially late in the day or evening'.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text mentions distinguishing earwig damage from slug damage by the absence of slime trails, but it does not specify small, deep holes in strawberry fruit.)_
- **How do root weevils damage strawberry plants?** — Larvae of root weevils feed on roots and crowns, causing significant damage. They can completely devour small rootlets and chew bark and cortex of larger roots. _(judge: The cited text supports that larvae feed on roots and crowns and can cause significant damage, but it does not specify that they 'completely devour small rootlets and chew bark and cortex of larger roots' as a general statement.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in spring. _(judge: The text mentions monitoring in spring but does not specify the exact timing of corn earworm eggs and larvae.)_
- **How do nematodes affect strawberries and how can they be managed?** — While biological control options are available, preliminary research did not show success using them for nematode control in strawberries. _(judge: The cited text mentions preliminary research did not show success using biological control options for control of beetle larvae infesting strawberry roots, but does not specifically address nematode control in strawberries.)_

Unsupported steps:
