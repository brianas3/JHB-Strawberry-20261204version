# Answer-layer evaluation

Run 2026-11-09T20:38:30+00:00 on `eval/answer_queries.yaml`.

| metric | groq-qwen-exp |
|---|---|
| model | qwen/qwen3.8-27b |
| in_scope_answered | 26/28 |
| in_scope_right_pest_cited | 26/28 |
| in_scope_expected_category | 12/12 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 147 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 1.3 |
| latency_max_s | 2.05 |

## Wrong or failed items

- **groq-qwen-exp** — How do I control whiteflies on strawberries?: status not_found (expected answered)
- **groq-qwen-exp** — How do spittlebugs damage strawberry plants?: status not_found (expected answered); expected category missing

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-11-09T20:40:19+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| groq-qwen-exp | 26 | 107 | 25 | 0 | 0.811 |

Partial steps (what the judge says the source does not cover):
- **How can I tell if spider mites are on my strawberry plants?** — Observe the leaf surface for yellow stippling that may turn yellowish brown before the leaves dry up and fall off. _(judge: The cited text mentions yellow stippling and leaves turning yellowish brown before drying up and falling off, but it does not specify the exact sequence or timing as detailed in the claim.)_
- **What predatory mites can I release against twospotted spider mites?** — The commercially available predatory mites for release are Phytoseiulus persimilis, Neoseiulus (Amblyseius) californicus, Neoseiulus fallacis, and Galendromus o _(judge: The text lists the same four species but does not specify that the first three are the most commonly used for spider mite suppression.)_
- **What damage do aphids cause on strawberry plants?** — Aphids rarely reach damaging levels in California strawberry production fields, but they occasionally cause yield losses because honeydew deposition on fruit ca _(judge: The cited text mentions honeydew and white skins but does not explicitly state that these are the reasons for unmarketability.)_
- **How do I keep slugs from damaging ripe strawberries?** — Look for rough holes in ripe fruit and ragged holes in leaves, and confirm slug activity by finding silvery mucous trails to distinguish them from other pests l _(judge: The text mentions rough holes in fruit and ragged holes in leaves but does not specify silvery mucous trails to distinguish slugs from other pests.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply baits during fall and spring when slugs are most mobile on the ground surface in search of food and mates (S3). _(judge: The text mentions applying baits during fall and spring but does not specify the exact timing or conditions for metaldehyde baits.)_
- **What is the treatment threshold for western flower thrips?** — To determine if treatment is needed, shake flowers onto a flat dark-colored surface and count the thrips; consider spraying only if 10 thrips per blossom are fo _(judge: The cited text mentions the threshold of 10 thrips per blossom but does not specify the method of shaking flowers onto a dark surface as the only way to determine treatment need.)_
- **How do I monitor spotted-wing drosophila in my strawberry field?** — Alternatively, use a 1-quart plastic yogurt container with 10 to 16 holes that are 3/16-inch in diameter drilled around the upper side, baited with 1 to 2 inche _(judge: The text describes a different trap setup using apple cider vinegar and dish soap, but does not mention it as an alternative to the yeast-sugar-water mix.)_
- **What damage does cyclamen mite cause to strawberries?** — While feeding, the mites inject plant parts with toxic saliva, causing infested leaves to become cupped, curled, dwarfed, and thickened. _(judge: The cited text mentions that mites inject plant parts with toxic saliva but does not specify that this applies to cyclamen mites specifically.)_
- **How can I manage cutworms in strawberries?** — Watch the edges of fields to detect cutworm invasions and look for evidence of substantial leaf or stem cutting, noting that damage tends to be localized. _(judge: The cited text mentions watching field edges and looking for localized damage, but does not specify looking for substantial leaf or stem cutting.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Garden symphylans are slender and white, have 10 to 12 pairs of legs, and a pair of antennae; they are not insects and run rapidly when exposed to light. _(judge: The cited text does not specify the exact number of leg pairs (10 to 12 vs twelve pairs).)_
- **What are garden symphylans and how do they hurt strawberry plants?** — Use bait traps by cutting carrots or potatoes in half longitudinally, scratching the cut surface, placing them in shallow holes covered with a pot, and checking _(judge: The cited text does not specify the exact number of bait traps to use, only that at least a dozen should be used.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — In nonfumigated fields, continuous flooding for 3 weeks in the summer helps reduce infestations, and vigorously disturbing dry soil by rototilling just prior to _(judge: The cited text mentions rototilling to reduce populations through abrasion but does not specify the timing or condition of the soil as dry.)_
- **What can I do about leafrollers in strawberries?** — Note that larvae tie leaves together with white webbing to create shelters and may feed on fruit, causing small holes and contamination that can lead to seconda _(judge: The cited text mentions larvae tying leaves with white webbing and feeding on fruit, but it does not explicitly state that larvae feed on fruit causing small holes and contamination leading to secondary rots.)_
- **What can I do about leafrollers in strawberries?** — Begin monitoring in spring before harvest by examining plants for webbed leaves and larvae, searching thoroughly near initial finds since they aggregate, and ch _(judge: The cited text recommends examining plants for webbed leaves and larvae, searching thoroughly near initial finds since they aggregate, and checking fruit for webbing, frass, or holes, but it does not specify starting monitoring in spring…)_
- **How do earwigs damage strawberry fruit?** — Earwigs may attack soft fruit such as strawberries, causing shallow gouges or holes that extend deeply into the fruit. _(judge: The text states earwigs can attack soft fruit like strawberries but does not specify the extent of damage as 'shallow gouges or holes that extend deeply into the fruit'.)_
- **How do root weevils damage strawberry plants?** — Root weevil larvae have curved, white or pink bodies that are about 0.38 inch (9.7 mm) long when fully grown, with distinct brown heads and no legs. _(judge: The cited text does not specify the length of the larvae, only their color and head characteristics.)_
- **What organic options are there for spider mite control?** — Release predatory mites such as Neoseiulus californicus, N. fallacis, or Amblyseius andersoni early in the season before populations build up, using a rate of 4 _(judge: The text mentions releasing predatory mites early in the season and the rate for organic fields, but does not specify 40,000 or more per acre.)_
- **What organic options are there for spider mite control?** — Apply Organic JMS Stylet Oil at a rate of 72 fl oz in 75 gal per acre, ensuring a minimum spray pressure of 400 psi and using ceramic spray nozzles. _(judge: The text specifies the rate and pressure but does not mention ceramic spray nozzles.)_
- **How do nematodes affect strawberries and how can they be managed?** — Take plant or soil samples and send them to a diagnostic laboratory for identification, digging up entire suspected plants with surrounding soil in existing cro _(judge: The text provides instructions for taking samples but does not specify the exact number of subsamples or the volume of soil required.)_
- **How do I identify cabbage looper caterpillars?** — Note that they have a narrow white stripe along each side and several narrow lines down the back, moving with a looping motion using three pairs of true legs in _(judge: The cited text describes loopers with white stripes and looping motion but does not mention the specific leg details.)_
- **How do I identify cabbage looper caterpillars?** — Look for irregular holes in leaves, most often on older leaves, as well as feces and caterpillars feeding at the edge of a hole. _(judge: The cited text mentions irregular holes in leaves and signs of looper feeding, but does not specify the location (older leaves) or the presence of feces and caterpillars feeding at the edge of a hole.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are crustaceans, not insects, and are distinguished by having seven pairs of legs on their seven thoracic segments. _(judge: The text states that sowbugs are crustaceans with seven pairs of legs, but does not specify that they have seven pairs of legs on their thoracic segments.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Monitor for the presence of nymphs hidden beneath the foam masses on foliage and stems to assess population levels. _(judge: The cited text mentions nymphs hidden beneath the foam masses but does not specifically recommend monitoring for population levels.)_
- **What do wireworms look like?** — Wireworm larvae are slender, cylindrical insects that are usually yellowish and resemble mealworms. _(judge: The claim omits the mention of legs, which is part of the description in the cited text.)_
- **How can I trap wireworms before planting strawberries?** — Prior to planting, flood the area to help reduce wireworm populations. _(judge: The cited text mentions flooding but does not specify it as a method to reduce wireworm populations prior to planting.)_

Unsupported steps:
