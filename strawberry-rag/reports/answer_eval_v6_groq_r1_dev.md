# Answer-layer evaluation

Run 2026-10-24T16:11:19+00:00 on `eval/answer_queries.yaml`.

| metric | groq |
|---|---|
| model | openai/gpt-oss-120b |
| in_scope_answered | 27/28 |
| in_scope_right_pest_cited | 27/28 |
| in_scope_expected_category | 13/13 |
| out_of_scope_declined | 10/10 |
| llm_unavailable | 0 |
| steps_kept | 119 |
| steps_dropped_by_validator | 0 |
| drop_rate | 0.0 |
| latency_median_s | 1.4 |
| latency_max_s | 2.16 |

## Wrong or failed items

- **groq** — How do I control whiteflies on strawberries?: status not_found (expected answered)

## Claim check (judge: `local-ollama@qwen2.5:14b`, 2026-10-24T16:12:52+00:00)

| provider | answers | steps supported | partial | unsupported | supported rate |
|---|---|---|---|---|---|
| groq | 27 | 91 | 23 | 0 | 0.798 |

Partial steps (what the judge says the source does not cover):
- **How can I tell if spider mites are on my strawberry plants?** — Feeding causes yellow stippling on leaf surfaces, which can progress to bronzing, scarring and leaf drying as mite numbers increase. _(judge: The cited text states that feeding causes yellow stippling, scarring, and bronzing, but it does not specify the exact progression as the claim does.)_
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis, Neoseiulus (Amblyseius) californicus, Neoseiulus fallacis, and Galendromus occidentalis are the commercially available predatory mites  _(judge: The text lists the same mites but notes that only the first three are commonly used for spider mite suppression.)_
- **What predatory mites can I release against twospotted spider mites?** — Phytoseiulus persimilis and Neoseiulus (Amblyseius) californicus naturally occur in coastal strawberry areas and can maintain low spider mite populations. _(judge: The text mentions that Phytoseiulus persimilis and Neoseiulus (Amblyseius) californicus naturally occur in coastal strawberry areas but does not explicitly state they maintain low spider mite populations.)_
- **How do I keep slugs from damaging ripe strawberries?** — Apply slug baits during fall and spring when slugs are most mobile on the ground surface in search of food and mates. _(judge: The cited text mentions applying baits during fall and spring but does not specify the timing for all slug baits, and it does not mention the mobility of slugs specifically.)_
- **What is the treatment threshold for western flower thrips?** — Consider spraying only if 10 thrips per blossom are found when flowers are shaken onto a flat dark‑colored surface and thrips are counted. _(judge: The cited text states to consider spraying if 10 thrips per blossom are found when flowers are shaken onto a dark surface, but it also provides an alternative method that finds more thrips and thus has a higher treatment threshold.)_
- **How can I manage cutworms in strawberries?** — Watch the edges of fields for cutworm invasions and look for leaf or stem cutting at the base of plants. _(judge: The cited text advises watching the edges of fields for cutworm invasions but does not specify looking for leaf or stem cutting at the base of plants.)_
- **What are garden symphylans and how do they hurt strawberry plants?** — They feed on roots of many crops, including strawberries, retarding plant growth and may damage seedlings before or after emergence. _(judge: The cited text mentions feeding on roots and retarding plant growth but does not specifically mention strawberries or the association with non-fumigated fields.)_
- **What can I do about leafrollers in strawberries?** — Larvae roll leaves together with white webbing, may feed inside leaves or fruit, creating shallow holes and allowing secondary rot. _(judge: The cited text mentions larvae rolling leaves with white webbing and feeding inside leaves or fruit, but it does not explicitly state that they create shallow holes and allow secondary rot.)_
- **How do earwigs damage strawberry fruit?** — Earwigs may also create shallow gouges or holes that extend deeply into the fruit. _(judge: The cited text mentions shallow gouges or holes that extend deeply into the fruit for stone fruits, but not specifically for strawberries.)_
- **What organic options are there for spider mite control?** — Use plant‑based oils (neem, canola, cottonseed) or extracts (garlic, clove, mint, rosemary, cinnamon) as acaricides, ensuring good coverage and avoiding water‑s _(judge: The cited text mentions using plant-based oils and extracts as acaricides but does not specify the exact types of plant-based oils or extracts listed in the claim, nor does it mention the temperature condition of 90°F.)_
- **How do nematodes affect strawberries and how can they be managed?** — Take plant or soil samples (or both) and send them to a diagnostic laboratory for identification; collect at least 10 subsamples from different parts of the fie _(judge: The cited text provides instructions for taking plant or soil samples and sending them to a diagnostic laboratory, but it does not specify the exact number of subsamples or the volume of soil to be collected.)_
- **How do nematodes affect strawberries and how can they be managed?** — Consider biological control options, though specific commercially available parasitic nematodes have not shown success for strawberry root beetle larvae. _(judge: The cited text mentions that preliminary research did not show success using parasitic nematodes for control of beetle larvae infesting strawberry roots, but it does not provide a comprehensive evaluation of biological control options.)_
- **How do I identify cabbage looper caterpillars?** — Loopers are green caterpillars with a narrow white stripe along each side and several narrow lines down the back; they arch their backs as they crawl, giving a  _(judge: The cited text describes loopers as having several white stripes down their backs, not a narrow white stripe along each side and several narrow lines down the back.)_
- **What do sowbugs look like and where do they hide?** — Adult sowbugs have a flattened, oblong to oval body with a hard, segmented shell, are 1/3 to 3/4 inch long, brown to dark gray (sometimes blue or purplish after _(judge: The cited text does not mention the antennae length or the specific color variations after molting for sowbugs.)_
- **What do sowbugs look like and where do they hide?** — Sowbugs are typically found hidden under organic litter, mulch, other debris on the ground, and beneath low‑growing plant parts where the soil is damp. _(judge: The cited text mentions that they are found hidden under organic litter or other debris on the ground and beneath low-growing plant parts, but does not specifically mention damp soil conditions.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — The white foam on your strawberry stems is produced by spittlebug nymphs, which are pale green to yellow and hide beneath the spittle mass. _(judge: The cited text confirms that spittlebug nymphs produce foam and are pale green to yellow, but it does not specify that they hide beneath the foam.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Feeding by abundant spittlebugs can distort host tissue and slow plant growth, but the foam itself is generally only an annoyance and does not seriously harm es _(judge: The cited text confirms that feeding by spittlebugs can distort host tissue and slow plant growth, but it specifies this is primarily a problem on herbaceous species, not just an annoyance.)_
- **I see foamy spittle on my strawberry stems. What is it and do I need t** — Because spittlebugs prefer cool, humid conditions, planting in well‑drained, sunny sites can reduce their populations. _(judge: The cited text confirms that spittlebugs prefer cool, humid conditions, but it does not explicitly state that planting in well-drained, sunny sites can reduce their populations.)_
- **How do spittlebugs damage strawberry plants?** — Spittlebugs’ obvious and occasionally abundant masses of white foam on foliage and stems may be annoying, but they do not seriously harm established plants. _(judge: The cited text states that spittlebugs do not seriously harm established woody plants in landscapes, but the claim generalizes this to all established plants.)_
- **How can I tell if strawberry crown moth larvae are in my plants?** — Plants wilt and become stunted; foliage turns red and plants may separate from the root at the crown line when pulled. _(judge: The cited text mentions plants wilting, becoming stunted, and foliage turning red, but it does not explicitly state that plants separate from the root at the crown line when pulled, except in strawberries.)_
- **How can I tell if strawberry crown moth larvae are in my plants?** — Examine the crown and roots of several plants for white larvae, especially if wilting, stunting, or red foliage is observed. _(judge: The cited text advises examining the crown and roots for larvae if plants show signs of wilting, stunting, or red foliage, but it does not specify the exact wording or mention chemigation as a treatment option.)_
- **What can home gardeners do about strawberry crown moth?** — Larvae feed on the crown and root tissue, causing plants to wilt, become stunted, foliage to turn red, and the plant to separate from the root at the crown line _(judge: The cited text does not specify that foliage turns red, only that plants wilt, become stunted, and separate from the root at the crown line when pulled in strawberries.)_
- **How can I trap wireworms before planting strawberries?** — Prior to planting, flood the field to help reduce wireworm populations. _(judge: The text mentions flooding can help reduce populations but does not specify wireworms specifically.)_

Unsupported steps:
