# Answer-layer evaluation

Run 2026-10-24T16:00:30+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 11/11 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 117 |
| steps_dropped_by_validator | 1 |
| drop_rate | 0.008 |
| latency_median_s | 8.2 |
| latency_max_s | 13.08 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama** — What do wireworms look like?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T16:02:10+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 23 | 78 | 27 | 2 | 0.729 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — The predatory mites that can be released against twospotted spider mites are Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis. _(judge: The text lists Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis as commercially available for release against spider mites, but Galendromus occidentalis is also mentioned as commercially available. The claim omits…)_
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries, with straw-colored, large and hollow seeds. _(judge: The cited text states that lygus bugs cause irregularly shaped, cat-faced strawberries and straw-colored, large and hollow seeds, but it does not explicitly state that the seeds are 'large' in comparison to other seeds or that they are…)_
- **What damage do aphids cause on strawberry plants?** — Aphids can be identified by their presence on the underside of leaves, especially in late spring when temperatures are 65°-80°F. _(judge: The text states aphids are prevalent on the underside of leaves and are most damaging in late spring at 65°-80°F, but it does not specify they can be identified by their presence on the underside of leaves.)_
- **What damage do aphids cause on strawberry plants?** — Insecticidal soap can be applied if aphid numbers reach an average of 10 per leaf, but this should be done with minimal damage to natural enemies. _(judge: The text states that insecticidal soap should be applied if aphid numbers reach an average of 10 per leaf, but it does not specify the need to minimize damage to natural enemies.)_
- **Which natural enemies help control aphids?** — Look for lady beetles, lacewings, syrphid fly larvae, and parasitic wasps, which turn aphids into discolored, round 'mummies'. _(judge: The text mentions mummies but does not explicitly state that lady beetles, lacewings, syrphid fly larvae, and parasitic wasps turn aphids into mummies.)_
- **Which natural enemies help control aphids?** — Prune out aphid-infested areas and remove weeds that may harbor aphids or their natural enemies. _(judge: The text suggests pruning out aphid-infested areas but does not mention removing weeds that harbor natural enemies.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most mobile on the ground surface in search of food and mates. _(judge: The cited text mentions applying baits during fall and spring but does not specify the exact timing or conditions for bait efficacy.)_
- **How do I keep slugs from damaging ripe strawberries?** — Place copper barriers around the strawberry beds to keep slugs from crawling in. _(judge: The cited text mentions placing copper barriers around the box, not necessarily around the strawberry beds.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom using the shaking method or the chemical extraction method. _(judge: The text mentions counting thrips per blossom using shaking or chemical extraction methods, but it does not specify the exact method of counting as 'shaking' or 'chemical extraction' as the only methods.)_
- **What damage does cyclamen mite cause to strawberries?** — Monitor newly unfolding leaves for signs of cyclamen mite damage. _(judge: The cited text mentions monitoring newly unfolding leaves, but it does not specify this as a specific action for cyclamen mite damage.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions. Monitor for evidence of substantial leaf or stem cutting, especially after weeding. _(judge: The cited text mentions monitoring for substantial leaf or stem cutting after weeding, but does not specify watching edges of fields.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring. For best results, spray late in the day or evening. _(judge: The cited text suggests using insecticidal baits or spot treatments if damage is occurring, but does not specify the timing of application.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender and white, with 12 pairs of legs and a pair of antennae. _(judge: The text states 10 to 12 pairs of legs, not exactly 12 pairs.)_
- **What can I do about leafrollers in strawberries?** — Look for larvae rolling leaves and creating webbing. They can also be found in fruit, causing small holes. _(judge: The text mentions larvae rolling leaves and creating webbing, but it does not explicitly state that larvae can be found in fruit causing small holes.)_
- **What can I do about leafrollers in strawberries?** — Remove dead vegetation from fields to reduce overwintering populations. _(judge: The text suggests removing accumulated trash in spring to limit potential for a large increase in leafroller numbers, but it does not specifically mention removing dead vegetation to reduce overwintering populations.)_
- **What can I do about leafrollers in strawberries?** — Use sprays of Bacillus thuringiensis and the Entrust formulation of spinosad on organically certified strawberries. Apply multiple times at close intervals for  _(judge: The text mentions using sprays of Bacillus thuringiensis and Entrust formulation of spinosad on organically certified strawberries, but it does not explicitly state to apply multiple times at close intervals for better effectiveness.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries but does not specify that these holes can be distinguished from slug damage by the absence of slime trails.)_
- **How do root weevils damage strawberry plants?** — Root weevils are occasional problems on California strawberries, primarily in nonfumigated and/or second-year plantings in the San Joaquin Valley. _(judge: The cited text mentions root beetles, not specifically root weevils, as occasional problems in California strawberries.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae in strawberries, especially in April and warmer temperatures. _(judge: The text mentions monitoring corn earworms in spring and April, but does not specify April and warmer temperatures as the only times to monitor.)_
- **What organic options are there for spider mite control?** — Release predatory mites, such as Neoseiulus californicus or Amblyseius andersoni, in organic fields at a rate of 40,000 or more per acre. _(judge: The cited text supports releasing predatory mites such as Neoseiulus californicus or Amblyseius andersoni in organic fields, but it specifies the rate as 40,000 or more per acre, which is correct. However, the claim does not include the…)_
- **How do I identify cabbage looper caterpillars?** — Cabbage looper caterpillars are green with several white stripes down their backs. _(judge: The text states loopers are green with white stripes but does not specify they are cabbage loopers.)_
- **How do I identify cabbage looper caterpillars?** — Look for irregular holes in leaves, most often on older leaves, as evidence of looper feeding. _(judge: The text mentions irregular holes in leaves but does not specify they are most often on older leaves.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. They are about 1/12 inch long w _(judge: The text does not mention the specific behaviors of curling into a ball or scurrying away when disturbed, nor does it mention identifying them by copulatory organs or pouches.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Chemical control is not recommended unless pillbugs and sowbugs become a serious problem. Cultural and biological methods are preferred. _(judge: The cited text does not explicitly state that chemical control is not recommended unless the problem is serious, but it does emphasize cultural and biological methods as preferred.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with an oval, arched back, and can be distinguished from pillbugs by their inability to curl into a ball and the presence  _(judge: The text states that sowbugs have an arched back and cannot curl into a ball, but it does not mention the presence of appendages at the rear for sowbugs specifically.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Monitor for signs of spittlebug activity, such as the presence of nymphs and spittle, especially in cool, humid or moist conditions. _(judge: The cited text mentions monitoring for spittlebug nymphs and spittle but does not specifically mention cool, humid or moist conditions as a condition for monitoring.)_
- **What can home gardeners do about strawberry crown moth?** — Remove damaged plants or prune out infestations. Clean up any debris underneath plants to reduce overwintering sites. _(judge: The cited text does not specify 'reduce overwintering sites' as a reason for cleaning up debris.)_

Unsupported steps:
- **local-ollama** — Monitor the strawberry patch for signs of pillbugs and sowbugs, and take action if they become a nuisance or start causing significant damage. _(judge: The cited text does not mention monitoring for pillbugs and sowbugs or taking action if they become a nuisance or cause damage.)_
- **local-ollama** — No specific treatment is recommended unless the population is high. If necessary, cultural practices such as vernalization of transplants can help minimize damage. _(judge: The cited text does not mention spittlebugs or recommend any specific treatment for them. The text discusses spider mites and cultural practices for them, not spittlebugs.)_
