# Answer-layer evaluation

Run 2026-10-24T15:35:40+00:00 on `eval/answer_queries.yaml`.

| metric | local-ollama |
|---|---|
| model | qwen2.5:7b |
| in_scope_answered | 23/28 |
| in_scope_right_pest_cited | 23/28 |
| in_scope_expected_category | 11/11 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 117 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 8.6 |
| latency_max_s | 13.51 |

## Wrong or failed items

- **local-ollama** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **local-ollama** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I tell if strawberry crown moth larvae are in my plants?: status not_found (expected answered)
- **local-ollama** — What do wireworms look like?: status not_found (expected answered); expected category missing
- **local-ollama** — How can I trap wireworms before planting strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T15:39:42+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| local-ollama | 23 | 75 | 28 | 3 | 0.708 |

Partial steps (what the judge says the source does not cover):
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis are the predatory mites that can be released against twospotted spider mites. _(judge: The text mentions Phytoseiulus persimilis, Neoseiulus californicus, and Neoseiulus fallacis but does not explicitly state they are released against twospotted spider mites.)_
- **How do weeds around the field affect lygus bug problems?** — Lygus bugs can cause irregularly shaped, cat-faced strawberries, with straw-colored, large and hollow seeds. _(judge: The text states that lygus bugs cause irregularly shaped, cat-faced strawberries and straw-colored, large and hollow seeds, but it does not explicitly state that the seeds are 'large and hollow' due to lygus bug damage.)_
- **How do weeds around the field affect lygus bug problems?** — Sample four 200-foot lengths of row in each block, beating one plant every 20 feet, and apply sprays when one lygus nymph is found in 20 plants sampled. _(judge: The text describes the sampling method and threshold for applying sprays but does not specify the exact number of plants to sample or the exact threshold of one nymph in 20 plants.)_
- **What damage do aphids cause on strawberry plants?** — Check plants regularly for aphids, at least twice a week, especially in late spring when temperatures are warm but not hot (65°-80°F). _(judge: The cited text suggests checking plants regularly for aphids, especially in late spring when temperatures are warm but not hot, but does not specify at least twice a week.)_
- **Which natural enemies help control aphids?** — Use nonchemical methods first, such as insecticidal soaps and oils, to manage aphids. _(judge: The text advises using nonchemical methods first, but it does not specify insecticidal soaps and oils as nonchemical methods; these are mentioned as less toxic chemical options.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most active on the ground surface. _(judge: The cited text mentions applying baits during fall and spring but does not specify avoiding cool, wet weather.)_
- **What is the treatment threshold for western flower thrips?** — Count 10 thrips per blossom using the shaking method or a chemical extraction method. _(judge: The text mentions counting 10 thrips per blossom using the shaking method but also describes a chemical extraction method that finds more thrips and has a higher threshold.)_
- **What damage does cyclamen mite cause to strawberries?** — Apply abamectin (Agri-Mek SC) at 3.5 fl oz per acre in up to 600 gal water/acre, making two applications 7 to 10 days apart when mites reach detectable levels u _(judge: The cited text provides the application details for abamectin but does not specify the exact timing or volume of water as stated in the claim.)_
- **How can I manage cutworms in strawberries?** — Watch edges of fields to detect cutworm invasions. Monitor for signs of leaf or stem cutting, especially after weeding. _(judge: The cited text advises monitoring for signs of damage after weeding but does not specify watching edges of fields.)_
- **How can I manage cutworms in strawberries?** — Apply insecticidal baits or spot treatments if damage is occurring. For best results, spray late in the day or evening. _(judge: The cited text recommends spot treating and spraying late in the day, but it specifies using baits immediately after weeding, not foliar sprays.)_
- **How can I manage cutworms in strawberries?** — Spot treating is recommended if using foliar sprays. Make applications immediately after weeding when evidence of substantial leaf or stem cutting is noted. _(judge: The cited text recommends spot treating and specifies timing for bait application, not foliar sprays.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender and white, with 12 pairs of legs and a pair of antennae. _(judge: The text states 10 to 12 pairs of legs, not exactly 12 pairs.)_
- **How do earwigs damage strawberry fruit?** — Earwigs create small, deep holes in strawberry fruit that can be distinguished from slug damage by the absence of slime trails. _(judge: The text states earwigs create small, deep holes in strawberries and distinguishes damage from slugs by the absence of slime trails, but it does not specify 'small, deep holes' as the characteristic damage.)_
- **How do root weevils damage strawberry plants?** — Root weevils include the Fuller rose beetle, black vine weevil, and woods weevil, distinguished by their larvae's curved, white or pink bodies and distinct brow _(judge: The cited text describes the larvae's characteristics but does not mention the Fuller rose beetle, black vine weevil, and woods weevil specifically in one place.)_
- **How do root weevils damage strawberry plants?** — Wilting and stunting of plants are the first indications of root weevil damage, as roots can no longer provide moisture for leaves. _(judge: The cited text mentions wilting and stunting but does not explicitly state these are the first indications of root weevil damage.)_
- **How do root weevils damage strawberry plants?** — Examine roots for C-shaped grubs if plants wilt or appear stunted or reddish, as cold temperatures can also induce reddening. _(judge: The cited text suggests examining roots for C-shaped grubs if plants wilt or appear stunted or reddish, but it does not specify cold temperatures as the cause of reddening.)_
- **How should I manage corn earworm on strawberries?** — Monitor for corn earworm eggs and larvae, especially in spring. _(judge: The text mentions monitoring in spring but does not specify it is especially in spring.)_
- **How should I manage corn earworm on strawberries?** — Larvae burrow into fruit, causing visible damage and preventing marketability. _(judge: The text states larvae burrow into fruit but does not specify visible damage or marketability issues.)_
- **How should I manage corn earworm on strawberries?** — Apply spinosad-based insecticides like Entrust or Success at 1.25–2 oz or 4–6 fl oz per acre, respectively, with a REI of 4 hours and PHI of 1 day. Repeat appli _(judge: The text provides the application rates and intervals but does not specify repeating applications at 10- to 14-day intervals.)_
- **What organic options are there for spider mite control?** — Release predatory mites, such as Neoseiulus californicus or Amblyseius andersoni, in organic fields at a rate of 40,000 or more per acre. _(judge: The cited text supports releasing predatory mites such as Neoseiulus californicus or Amblyseius andersoni in organic fields, but it specifies the rate as 40,000 or more per acre, which is correct. However, the claim does not include the…)_
- **How do I identify cabbage looper caterpillars?** — Look for green caterpillars with a narrow, white stripe along each side and several narrow lines down the back. _(judge: The cited text describes loopers as having several white stripes down their backs, not specifically a narrow white stripe along each side and several narrow lines down the back.)_
- **How do I identify cabbage looper caterpillars?** — Monitor for signs of feeding such as irregular holes in leaves, especially older leaves. _(judge: The cited text mentions that loopers eat irregular holes in leaves, most often older leaves, but does not specify monitoring for signs of feeding.)_
- **Are pillbugs and sowbugs a problem for strawberry fruit, and how do I ** — Pillbugs and sowbugs are soil-dwelling crustaceans that can curl into a ball (pillbugs) or scurry away (sowbugs) when disturbed. _(judge: The text states that pillbugs curl into a ball and sowbugs scurry away when disturbed, but it does not specify that sowbugs cannot roll into a ball.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are soil-dwelling crustaceans with a flattened back, about 1/3 to 3/4 inch long, and can be distinguished from pillbugs by their inability to curl into  _(judge: The text states sowbugs have a flattened back and cannot roll into a ball, but does not specify the exact size range or the distinct appendages at the rear.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — If necessary, supplement natural enemies by releasing predatory mites, but only as a last resort. _(judge: The cited text suggests supplementing natural enemies by releasing predatory mites if necessary, but does not specify it as a last resort.)_
- **What can home gardeners do about strawberry crown moth?** — Larvae are white with a brown head, and adult moths have a black body with two or three bright yellow marks on its thorax and abdomen. Its wings are transparent _(judge: The cited text does not mention the wings being transparent for the larvae.)_
- **What can home gardeners do about strawberry crown moth?** — Larvae feed on the crown and root tissue of plants, causing plants to wilt and become stunted. Foliage turns red, and plants separate from the root at the crown _(judge: The cited text does not explicitly state that foliage turns red due to larvae feeding, but infers it from context.)_
- **What can home gardeners do about strawberry crown moth?** — Remove damaged plants or prune out infestations. Clean up any debris underneath plants. _(judge: The cited text includes additional advice about insecticides which is not included in the claim.)_

Unsupported steps:
- **local-ollama** — Once established on perennials, predatory mites may reproduce and provide biological control indefinitely without further augmentation unless nonselective insecticides are applied that kill the predators. _(judge: The cited text does not provide information about the indefinite reproduction and control of predatory mites on perennials without further augmentation.)_
- **local-ollama** — Monitor for signs of spittlebug damage, such as irregular holes in foliage and stem cutting, especially in the spring and fall. _(judge: The cited text does not mention monitoring for irregular holes in foliage and stem cutting as signs of spittlebug damage.)_
- **local-ollama** — Cultural practices such as vernalization of transplants can help minimize damage from spittlebugs. _(judge: The cited text mentions vernalization of transplants for minimizing damage from spider mites, not spittlebugs.)_
