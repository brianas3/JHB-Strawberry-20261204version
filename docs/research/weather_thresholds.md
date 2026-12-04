# Weather thresholds for the 21 strawberry pests: where every number comes from

Research note, 2026-11-10 (overnight weather-research worker). It answers the questions the owner of
`strawberry-weather/` asked on 2026-11-06: where do the rule numbers come from, which are real baselines, how can the
levels be trusted without inventing numbers, and why Open-Meteo rather than CIMIS.

- **Nothing in `strawberry-weather/` was changed.** The proposals are in `weather_thresholds.yaml` (same folder): one
  proposal per tier, modifier and default, in the same condition style as `rules.yaml`, ready for the owner to apply or
  reject.
- Sources: UC IPM pages (the strawberry Pest Management Guidelines and Pest Notes in `strawberry-rag/data/clean/docs/`,
  the phenology-model pages saved in `strawberry-weather/data/uc_ipm_evidence/`), USPEST.org, university extension
  publications and peer-reviewed papers. Every source was opened on 2026-11-10. Every DOI and PubMed ID was then
  checked against Crossref and NCBI (title, first author, year), and 33 of the quotes were re-checked word for word
  against the live page or PDF. Where only the abstract could be read, this says `abstract`.
- Not found means not found: each pest's "No source found" line lists what was searched.

## 1. Short answer

**Classification of every number in `rules.yaml` v2.** There are 89 numbers or ranges (a month window counts as one).

| Class | Meaning | Count |
|---|---|---|
| (a) | the number is stated by UC IPM (quote and URL below) | 21 |
| (b) | UC IPM gives words ("hot", "humid", "following rain", "mild winter") and the team turned them into a number | 63 |
| (c) | the team's own, with no UC IPM statement behind it (lygus spray-window widths 200-330 / 700-900 DD, the June end of the corn-earworm high season, the April-September thrips warm season) | 5 |

A (b) number has no source for its value. Only the words behind it are sourced. So 68 of 89 numbers are the team's.

**What the literature changes:**

1. **Some numbers can now be cited instead of invented.**
   - SWD humidity: 70% and 80% (Tochen et al. 2016).
   - Slug and snail activity: 5-20 °C (41-68 °F) (AHDB; UF/IFAS).
   - Strawberry root-knot nematode optimum: 20-25 °C (68-77 °F) (UF/IFAS, *M. hapla* on strawberry).
   - Cyclamen mite on strawberry: 60-80 °F with 70-90% RH (Virginia Tech).
   - Broad mite: 70-80 °F with 80-90% RH (UConn).
   - Thrips on strawberry: lower development threshold 9.9 °C (49.8 °F) (Nondillo et al. 2008).
   - Corn earworm: 55 °F base. UC IPM's own number, not used until now.
   - Armyworm: 54 °F base (UC IPM model).
   - Wireworms: soil 50-77 °F (WSU).
2. **Some current rules are contradicted by their own evidence or by the literature.**
   - **Thrips high tier:** the UC IPM sentence it quotes says the severe bronzing in hot May-July weather "is believed to have a physiological cause". That is a fruit disorder, not thrips. UC IPM also says thrips "rarely cause economic damage" in strawberry.
   - **Spider mites "about 14 days at 77°F":** that is the *Lewis* mite, egg to adult. The twospotted mite model the rule uses gives about 9 days at 77 °F.
   - **Earwig "humid = high":** high RH "seems to suppress movement" (Capinera, citing Chant & McLeod 1952).
   - **Snails "low below 50 °F high":** gray field slugs still feed and damage plants at +1 °C (Kozłowski et al. 2011).
   - **Nematodes "cannot penetrate below 64 °F":** *M. hapla*, the main California strawberry species, invades roots at 12 °C (54 °F) (Vrain et al. 1978).
3. **Lab and extension temperatures are means; the rules use daily highs.** Several sourced numbers (SWD "most active at 68°F" from constant-temperature lab work, the aphid 65-80 °F, the broad mite 77 °F) are compared in `rules.yaml` with `tmax5_f`, the 5-day mean of daily highs. Where the source is a development or rearing temperature, the YAML moves the condition to `tmean5_f`.
4. **No source anywhere links a weather cut-off to damage in California strawberry fields.** Even the sourced numbers describe *development or activity* (how fast a pest can build up, whether it is active), not whether it is present or will cause damage. This supports the session's proposal to call the output **weather suitability** (section 7).
5. **Proposed policy** (in the YAML header; the owner can change it):
   - `high` only from (a) numbers or cited values;
   - tiers resting on a team number are demoted to medium or removed;
   - modifiers with an unsourced cut-off become a note, without a level change.

   Applied to all tiers: 36 keep, 16 replace, 8 demote, 12 remove (`no_rule`), 2 additions (wireworms).

**Evidence label per pest after the proposals** (section 7 explains the labels):

| Pest | Basis now → proposed | Label | Team numbers still in the rule |
|---|---|---|---|
| Aphids | weather → weather | UC IPM number | no (RH 65% removed) |
| Armyworms | seasonal → seasonal | UC IPM number (54 °F model base) | no |
| Broad mite and cyclamen mite | weather → weather (max medium) | literature | no |
| Corn earworm | weather → weather | UC IPM number (55 °F) | June end of the high window |
| Cutworms | seasonal | UC IPM season | no |
| Earwigs | weather → seasonal | UC IPM season | 90 °F "too hot" (low tier) |
| Garden symphylans | none | no source | (no rule) |
| Hoplia beetle | seasonal | UC IPM season | no |
| Loopers | none | no source | (no rule) |
| Lygus bugs | weather | UC IPM number | biofix fallbacks Apr 15 / Mar 1, 7-day window |
| Nematodes | weather | literature (high) + UC IPM number (medium) | no |
| Pillbugs and sowbugs | weather (max medium) | no source | 5 mm in 3 days |
| Snails and slugs | weather (max medium) | literature | 2.5 mm rain, RH 80% |
| Spider mites | weather | UC IPM number | no |
| Spittlebugs | weather (max medium) | no source | 70 °F, RH 80% |
| Spotted-wing drosophila | weather | UC IPM number + literature (RH) | no |
| Strawberry crown moth | seasonal | UC IPM season | no |
| Strawberry leafrollers | seasonal | UC IPM season | no |
| Thrips | weather (max medium) | literature | 14 dry days |
| Weevils | seasonal | UC IPM season | no |
| Wireworms | none → weather (max medium), if JH agrees | literature | no |

## 2. Method

- **Inventory.** Every condition value in each tier, modifier and default of `rules.yaml` v2, plus the lygus biofix defaults, was classified (a)/(b)/(c). For (a), the UC IPM sentence is quoted from the knowledge-base copy of the page (the rules test already checks those quotes) or from the saved phenology-model page.
- **Literature.** Five parallel searches, one per pest group: mites; lygus and thrips; aphids and SWD; Lepidoptera; soil and moisture pests. Each source records authors, year, title, venue, link, study type, crop, region, the number with units, and a quote.
  - Order of preference: strawberry in California, then strawberry elsewhere, then the same pest on another crop.
  - Search tools: web search, PubMed / Europe PMC, journal pages, PMC full text, OpenAlex, USPEST.org, and the UC IPM, UF/IFAS, NC State, Virginia Tech, WSU, PNW Handbook and AHDB sites.
- **Verification**, run at the end:
  - Crossref returned the right title, first author and year for all 33 DOIs, and NCBI esummary did the same for all 23 PubMed IDs.
  - A script fetched the 129 URLs in the research notes. 99 answered HTTP 200. Most of the rest were publisher bot walls (403 behind doi.org redirects) for sources whose DOI the Crossref check had confirmed. The four UF/IFAS EDIS pages looped on redirects at first; fetched again with cookies, all four answered 200 and their quotes matched.
  - 33 quotes were found word for word in the live text or PDF:
    - literature (23): VT, NCSU (cyclamen mite and corn earworm), UConn, AHDB, NCAT, WSU, Praslička, Messelink, Dara, McDonald, the Tochen 2016 manuscript, USPEST SWD and LBAM, UCCE hoplia, the UC IPM hoplia PDF, the PNW crown moth page, Wisconsin degree-days, Varela, and UF/IFAS IN1224, IN396, IN875 and IN1099;
    - data-source and advisor pages (10), in sections 5 and 6.
  - Schneeberger et al. 2026 sat behind a JavaScript challenge for the script, so only its Crossref record and abstract were confirmed.
- **Caveat UC IPM prints on every model page:** "Before using a model that was not field tested in your location, you should test the model for one or more seasons under your conditions." Only the lygus model was built on strawberries (Santa Cruz County).

## 3. Per pest

Notation: °F = °C × 1.8 + 32; degree-days (DD) °F = DD °C × 1.8. Unit as in the source first. `tmax5_f` = 5-day mean
daily high; `tmean5_f` = 5-day mean of (high+low)/2; `rh5` = 5-day mean RH; `soil_t7_f` = 7-day mean soil temperature
(~6 cm). Citation keys match `citations:` in the YAML; full references are in section 8.

### 3.1 Spider mites (`spider_mites`, basis weather)

**Rule:**
- `mite_gen_days` = 216.9 DD ÷ the mean daily DD above 53.1 °F over the last 7 days.
- High if it is ≤ 7 days, or ≤ 10 days with ≥ 14 days without rain.
- Medium if ≤ 14 days, or if 7-day ET₀ ≥ 35 mm with `tmax5_f` ≥ 72.
- Modifier: one step down after ≥ 5 mm of rain in 3 days.

| Number | Class | Source |
|---|---|---|
| 53.1 °F base, 216.9 DD egg to egg | (a) | UC IPM model page, Carey & Bradley 1982 (lab, cotton, Five Points CA): "Lower developmental threshold: 53.1°F (11.7°C)"; "Generation time (egg to egg): 216.9 (°F) 120.5 (°C)" — https://ipm.ucanr.edu/weather/phenology-models-description/twospotted-spider-mite/ |
| ≤ 7 days | (b) | Pest Notes: "a generation can be completed in less than a week" |
| ≤ 10 days | (b) | Lewis mite PMG: "under ideal conditions of hot and dry weather, can take place in 10 days" (Lewis mite, not twospotted) |
| ≤ 14 days | (b) | Lewis mite PMG: "the lifecycle from egg to adult emergence occurs in about 14 days, at 77°F" (Lewis mite, egg to *adult*) |
| 14 days without rain | (b) | Pest Notes "hot, dusty conditions" |
| ET₀ ≥ 35 mm and 72 °F | (b) | Pest Notes "water-stressed plants" |
| 5 mm in 3 days | (b) | Pest Notes "decline … following rain" |

**What the twospotted-mite model means in temperatures.** With the daily DD ≈ mean − 53.1 °F:

| Generation time | DD per day | Mean temperature |
|---|---|---|
| ≤ 7 days | ≥ 31 | ≈ 84 °F |
| ≤ 10 days | ≥ 21.7 | ≈ 75 °F |
| ≤ 14 days | ≥ 15.5 | ≈ 69 °F |

At a constant 77 °F the model gives 216.9 ÷ 23.9 ≈ 9.1 days. UC IPM's "14 days at 77°F" belongs to another species and another stage.

**Literature:**
- `bayu2017` (lab, Japan, *T. urticae*, abstract) confirms the base: "The lower thermal thresholds (T) were 11.63 and 8.63 °C, and thermal constants (K) were 127.81 and 150.69 degree-days for egg-to-female adults at constant and fluctuating temperatures, respectively." That is 52.9 °F at constant temperatures. Under day/night swings the base is lower (47.5 °F), so the model probably under-predicts build-up on the cool coast.
- `praslicka2004` (lab, Slovakia, full text): "It developed fastest at 35°C (6.50 d) and 30°C (6.93 d), while at 15°C it took 16.23 d." Fecundity was highest at 30 °C and lower at 35 °C. This supports an optional 86 °F (30 °C) upper cutoff in the DD sum. Egg to adult took 9.27 days at 25 °C (77 °F), close to the model.
- `messelink2020` (greenhouse cucumber, Netherlands, full 2-page text): "Spider mite densities in our study were up to 3 times higher on plants in the greenhouse with low humidity levels than on plants with a high humidity level." Low meant 55-57% RH and high 78-80% RH.
- `shibuya2016` (lab, cucumber, abstract): "oviposition was accelerated under low humidity (high VPD) conditions", at VPD 0.4, 1.9 and 3.0 kPa.
- `okada2021` (field and lab, *T. kanzawai*, abstract): "eggs are washed off the host plants by wind and rain". `ubara2015` (lab, abstract): Tetranychus egg hatch is only suspended by high humidity or submergence. So rain lowers mites, but by how much is not known.
- `ximenez2017` (tomato, lab, abstract): "drought stress might favor outbreaks of T. urticae". No ET₀ link.
- `dara2017` (UCCE SLO/Santa Barbara, strawberry, full text):
  - "dusty conditions and water stress are some other factors that contribute to mite problems";
  - Lewis mite takes 12-14 days at 70 °F;
  - economic thresholds of 5 mites per mid-tier leaflet (fall plantings), 10 (summer plantings), and 15-20 after fruit set. These are counts, not weather.

**No source found:** a rain amount (mm), a number of rain-free days, or an ET₀ value tied to mite outbreaks; temperature thresholds for Lewis mite. Searched: Bounfour & Tanigoshi (only a 2001 host-plant paper, no thresholds); Boudreaux 1958 (publisher 403, known only as cited by Messelink); UCCE Lewis mite slides (no text layer).

**Proposal:**
- Keep the model and the ≤ 7 and ≤ 14 tiers, but fix the 14-day reason text.
- Tier 1: replace "14 days without rain" with `rh5 ≤ 55` (`messelink2020`, `shibuya2016`; greenhouse and lab values applied to the field).
- Remove the ET₀ tier.
- Turn `after_rain` into a note.

### 3.2 Lygus bugs (`lygus_bugs`, basis weather)

| Number | Class | Source |
|---|---|---|
| 54 °F lower threshold | (a) | PMG: "Accumulate degree-days for lygus bug using a lower threshold of 54°F." — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/ |
| 252 DD after the first adult | (a) | PMG: "apply the first spray 252 degree-days from the date you find the first adult in the field after April" |
| 799 DD after the first nymphs in weeds | (a) | PMG: "The second treatment period is at 799 degree-days (late June–early July) from the date the first nymphs are found in weeds (typically in March)" |
| 799 DD after the first spray | (a) | PMG: "it is about 799 degree-days (early August) after the first spray". The model page gives "Next time to treat: 1051.0 (°F)" from the adult biofix, which is 252 + 799. |
| Windows 200-330 and 700-900 DD | (c) | No source gives a window. The model page says only, after 799 DD: "TREAT 5-7 DAYS LATER". |
| Biofix Apr 15 (adults) | (b) | PMG: "Begin monitoring the strawberry plants in mid-April". This is the start of *monitoring*, not the date of the first adult. |
| Biofix Mar 1 (nymphs) | (b) | PMG: "Overwintered lygus bugs lay eggs in weeds in January that hatch in March." |
| Months 3-9, medium | (b) | Pest Notes: "6 to 10 overlapping generations per year"; PMG treatment periods run to early August |
| Wet winter ≥ 125% of normal | (b) | Pest Notes: "In general their abundance is highest after winters of higher rainfall." |
| Southern California / Central Valley one step down | (a) statement | PMG: "they rarely become a pest in Southern California and the Central Valley" |

- **Origin.** The UC IPM model page cites Pickel, C., N. C. Welch and D. B. Walsh (1990), *Timing Lygus sprays using degree-days in Central Coast Strawberries*, Santa Cruz County Agricultural Extension Publication: field study, Santa Cruz County, single sine, no upper threshold. The original county publication is not online; only UC IPM's summary is.
- **Literature.** `cooper2012` (lab, *L. hesperus*, USDA-ARS Shafter CA, abstract): development rate "decreased with increasing temperatures above 32.2 degrees C"; nymph mortality was > 90% at 12.8 °C and 35 °C. The USPEST lygus model is for alfalfa seed in Oregon and Idaho (52 °F base, biofix Jan 1) and does not transfer.
- **Validation lead.** UCCE (Dara, 2011, hosted by OSU) reports California Strawberry Commission temperature loggers "in about 35 strawberry fields" in Watsonville and Santa Maria for lygus degree-days from the first adult. See section 6.
- **No source found:** a rainfall number behind "wetter winters" (searched *Lygus hesperus* rainfall, weed hosts, abundance); any window width.
- **Proposal:**
  - High from the day 252 DD (adults), 799 DD (nymphs) or 1051 DD (adults; the third period) is reached until 7 days later. The 7 days borrow the model page's "TREAT 5-7 DAYS LATER", so they are class (b). The days before a target appear as the dated outlook the page already shows, not as high.
  - Keep the biofix dates only as labelled fallbacks.
  - Keep the region step-down.
  - Turn `wet_winter` into a note.
  - Add no upper threshold.

### 3.3 Western flower thrips (`thrips`, basis weather)

| Number | Class | Source |
|---|---|---|
| May-July (high) | (a) | PMG: "The most severe bronzing that covers the entire fruit is believed to have a physiological cause that is associated with hot temperatures occurring from May through July." — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/ |
| `tmax5_f` ≥ 80 "hot" | (b) | same sentence |
| March-June and 14 days without rain | (b) | PMG: thrips "may migrate into strawberries … when weeds dry up in spring" |
| April-September and ≥ 70 °F | (c) months, (b) temperature | Pest Notes: "When the weather is warm, the life cycle from egg to adult may be completed in as short a time as 2 weeks." |

- **Key point.** The high tier's own evidence describes a *physiological* disorder. The same PMG says: "Control is usually not necessary because western flower thrips rarely cause economic damage at densities that typically occur in strawberry fields."
- **Literature:**
  - `nondillo2008` (lab, **strawberry** leaflets, Brazil, abstract): "The best development rate was obtained when insects were reared at 25 ºC and 28 ºC. The lower threshold and the thermal requirements for the egg to adult stage were 9.9 ºC and 211.9 degree-days, respectively." That is 49.8 °F and 381 DD °F.
  - `mcdonald1998` (lab, chrysanthemum, UK, full text): "It was estimated that 268 degree-days, above a threshold temperature of 7.9°C, were required to complete development from egg to adult". Egg to adult took 21.6 days at 20 °C, and 96% of larvae died at 35 °C.
  - `uspest_wft` (model "under development", vegetables): 45 °F / 104 °F, 675 DD °F per generation.
  - `schneeberger2026` (field, 43 everbearing strawberry plots, Switzerland, full text as read by the search): "The thrips population decreased with … increasing temperature (− 32% per °C)", confounded with altitude; nearby meadows mattered more. Warmer did not mean more thrips.
- **No source found:** a days-without-rain number; any California study linking air temperature to thrips counts or bronzing. Gaum et al. 1994 and Lublinkhof & Foster 1977 were not opened; their values are known only as cited by McDonald.
- **Proposal:**
  - Remove the high tier; show heat bronzing, if at all, as a separate disorder note.
  - Keep the dry-spell medium, flagged as a team number.
  - Replace the ≥ 70 °F high with `tmean5_f` ≥ 50 (strawberry development threshold, `nondillo2008`).
  - Result: maximum medium.

### 3.4 Aphids (`aphids`, basis weather)

| Number | Class | Source |
|---|---|---|
| 65-80 °F | (a) | Pest Notes: "Many species of aphids cause the greatest damage in late spring when temperatures are warm but not hot (65°-80°F)." — https://ipm.ucanr.edu/home-and-landscape/aphids/. A generic home-garden statement; the team applies it to daily highs. |
| February-April (high), January-May (medium) | (b) | PMG: "Aphid numbers usually peak during late March in Central and Southern California and undergo a natural decline to economically insignificant levels during May and June." — https://ipm.ucanr.edu/agriculture/strawberry/aphids/ |
| `rh5` ≥ 65 | (b) | PMG: "Numbers may continue to increase to damaging levels when spring temperatures are moderate and humidity is high." |

- **Literature:**
  - `ucipm_gpa_model` (UC IPM page; potato, Pennsylvania): green peach aphid 39.2 °F / 86.0 °F, 233.6 DD °F nymph to nymph.
  - `parajulee2007` (cotton aphid, lab, abstract): "a nonlinear regression model estimated 28.6 degrees C to be the optimum temperature for overall cotton aphid development, reproduction, and population increase". Population growth was fastest at 25 °C, with heavy mortality at 35 °C.
  - `bernardi2012` (strawberry aphid on strawberry cultivars including Albion, Aromas and Camarosa; lab, abstract): reared at "25 ± 1 (°)C, 70 ± 10% RH". There is a single temperature, so no threshold can be derived.
  - `bernardi2013` (strawberry, field, Brazil, abstract): "The peak population of aphids in the state of Paraná occurred from September to November", i.e. southern-hemisphere spring.
  - `yuan2026` (lab, abstract): humidity changes aphid survival only at 38-42 °C.
- **No source found:** an RH value for aphid increase on any crop (Europe PMC title searches on aphid and humidity); temperature thresholds for *Chaetosiphon fragaefolii* or the potato aphid; a rain wash-off amount. The only washing study is hose washing on hibiscus (`stoyenoff2001`): "When the prewash coverage was 10% or greater, reduction in coverage ranged from 50 to 100% of the prewash amount". It is not rain.
- **Proposal:** demote the high tier to medium (drop RH 65%); keep the medium tier and the default.

### 3.5 Spotted-wing drosophila (`spotted_wing_drosophila`, basis weather)

| Number | Class | Source |
|---|---|---|
| ≥ 91 °F low; 86 °F upper limit of medium | (a) | PMG: "They are most active at 68°F; activity decreases at temperatures above 86°F, and egg laying stops at about 91°F." — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/. Pest Notes adds that 68 °F and 86 °F come from "laboratory studies at constant temperatures". |
| Highs 60-80 °F, spring and fall | (a) for inland valleys | Pest Notes: "In California's inland valleys the adult flies are most active during spring and fall when highs are between 60° and 80°F, especially when conditions are humid and food is available." — https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/ |
| RH ≥ 70 "humid" | (b) | same sentence |
| RH ≥ 80 and 2.5 mm rain "very moist" | (b) | Pest Notes: "strawberries also are susceptible in coastal climates under very moist conditions when fruit is not harvested frequently" |
| RH ≥ 60 (medium) | (b) | same |

- **Literature:**
  - `tochen2016` (lab at 20.6 °C plus Oregon field traps, blueberry; full-text accepted manuscript):
    - "Mean survivorship of females at 20 and 33% RH levels was less than 3 days, whereas at 71, 82 and 94% RH females survived an average of 20 or more days";
    - "The reproductive status of females, as indicated by the number of mature oocytes per female, was significantly greater at 82 and 94% RH, compared to 71% RH";
    - "In the field, low ambient humidity levels resulted in decreased trap captures."

    This sources the 70% and 80% RH cut-offs. Nothing was tested between 33% and 71%.
  - `tochen2014` (lab, cherry and blueberry, abstract): "The r(m) values were minimal, optimal, and maximal at 13.4, 21.0, and 29.3°C". The 21 °C (70 °F) optimum fits UC IPM's 68 °F.
  - `ryan2016` (lab, abstract): optimum 22.9 °C for reproduction; "No adult eclosion occurred below 8.1°C (Tlower) or above 30.9°C (Tupper)."
  - `uspest_swd`: 50 °F / 88 °F, 494 DD °F per generation.
  - `enriquez2017`: low RH reduced survival only under heat.
  - `wiman2014`: a temperature-driven model, with no RH.
- **No source found:** any rain amount; any coastal California strawberry study linking RH or rain to infestation.
- **Proposal:**
  - Keep 91 °F, 60-80 °F and 86 °F.
  - High tier 1: drop the 2.5 mm rain, keep RH ≥ 80 (now cited).
  - High tier 2: keep RH ≥ 70 (now cited).
  - Medium: raise RH 60 to 70 (the lowest humidity with normal survival).

### 3.6 Broad mite and cyclamen mite (`broad_and_cyclamen_mites`, basis weather)

**Current numbers, all (b).** UC IPM gives only words: "Broad mite is most abundant under warm, humid conditions" and "Cyclamen mite does best under cool, humid or moist conditions" (https://ipm.ucanr.edu/home-and-landscape/broad-mite-and-cyclamen-mite/). The cut-offs built on them are 77 °F / RH 75, < 70 °F / RH 80 / leaf wetness 40, 70 °F / RH 70, and < 70 °F / RH 75.

- **Literature:**
  - `vt2021_cyclamen` (Virginia Tech, **strawberry**, full text): "Optimal conditions for cyclamen mite development include high humidity (70-90%) and temperatures ranging from 60-80°F (15-27°C). Temperatures higher than 96°F would cause mite and egg death."
  - `ncsu_cyclamen` (NC State, strawberry): reproduction resumes "in spring when temperatures are above 50 ºF".
  - `uconn_broad_mite` (greenhouse crops): "High temperatures of 70o to 80o F and 80 to 90% relative humidity favor the development of broad mites."
  - `luypaert2014` (azalea, lab, abstract): tmin 10.0 °C, topt 30.1 °C and tmax 36.0 °C for broad mite.
  - `ferreira2006` (grape, lab, abstract): rm 0.10 at 18 °C, 0.31 at 25 °C and 0.12 at 32 °C; developed at 65% RH.
  - UC IPM cyclamen mite PMG: "Infested nursery plants are the major source of this pest in annual plantings".
- **No source found:** a temperature or RH study for either mite on strawberry; any leaf-wetness value; a primary study of RH and egg survival. Searched: the UF EDIS broad mite page (403/timeout), a ResearchGate paper on California cyclamen mite (403), Smith & Goldsmith 1936 (not opened).
- **Proposal:**
  - Broad mite: `tmean5_f` 70-80 with RH ≥ 80.
  - Cyclamen mite: `tmean5_f` 60-80 with RH ≥ 70.
  - Both capped at **medium**: presence depends on infested transplants, and no source is on strawberry in California.
  - Remove the two other medium tiers.

### 3.7 Earwigs (`earwigs`, basis weather)

| Number | Class | Source |
|---|---|---|
| `tmax5_f` ≥ 90 → low | (b) | Pest Notes: "In the hotter parts of California, earwigs may be relatively inactive during the summer." — https://ipm.ucanr.edu/home-and-landscape/earwigs/ |
| Mean 55-75 °F with RH ≥ 75 (high); 50-80 °F with RH ≥ 65 (medium) | (b), weak | Pest Notes: earwigs "seek out dark, cool, moist places to hide during the day". This describes daytime refuges, not the air. |
| April-July, one step up | (a) | PMG: "The pest becomes most destructive as nymphs approach maturity from April to July." — https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/ |

- **Literature:**
  - `capinera_earwig` (UF/IFAS, citing Chant & McLeod 1952): "activity is favored by higher minimum temperatures but discouraged by higher maximum temperatures. High relative humidity seems to suppress movement whereas higher wind velocities and greater cloud cover encourage earwig activity".
  - `binns2021`: lower development threshold for eggs 5.3 °C.
  - `lordan2015`: DD above 6 °C from 1 January. Both are phenology, not damage.
- **No source found:** any temperature band or RH value for earwig activity or damage (EDIS, PMC/Europe PMC, OpenAlex). UC IPM has no earwig model page.
- **Proposal:** the basis becomes **seasonal**: medium in April-July (UC IPM), low otherwise and low at ≥ 90 °F (direction sourced, value the team's). Remove the RH tiers, which are contradicted.

### 3.8 Snails and slugs (`snails_and_slugs`, basis weather)

**UC IPM statements behind the current (b) numbers:**
- "most active at night and on cloudy or foggy days";
- "sensitive to dryness";
- "During hot, dry periods snails estivate";
- "During cold weather, snails and slugs hibernate in the topsoil";
- "Apply baits during fall and spring when slugs are most mobile". This one is the source of the (a) season months.

The (b) numbers built on them: 50 °F high (cold), 2.5 mm rain, cloud ≥ 55%, RH 65/75/80%, and highs below 78/80/85 °F.

- **Literature:**
  - `ahdb_slugs` (UK extension): "The optimum temperature for slugs is 17°C. However, slugs are active between 5°C and 20°C, with the grey field slug even active when temperatures are close to freezing."
  - `dekle_cornu` (UF/IFAS, brown garden snail): "They normally feed only within the temperature range of 5°C to 21°C (41°F to 69.8°F)".
  - `kozlowski2011` (lab, *D. reticulatum*, abstract): "The slugs were also active at low temperatures (+1°C), and although their grazing was less intense, the amount of damage after seven days could reach an average of 34%."
  - `willis2008` (abstract): "most eggs being laid at a combination of 53% soil moisture and 18°C".
  - `willis2006` (abstract): activity "strongly driven by ambient temperature and soil moisture".
  - `price2024` (abstract): "no statistically significant effects of individual weather predictors emerged".
- **No source found:** values for rain (mm), cloud cover or RH. Choi et al. 2004, the daily temperature-and-rainfall slug model (doi 10.1016/j.agee.2003.11.012), was blocked by ScienceDirect and has no abstract on OpenAlex or Crossref, so it is not used. Young & Port 1991 and Wareing & Bailey 1985 had no accessible text.
- **Proposal:**
  - Low below a `tmean5_f` of 41 °F (instead of highs below 50 °F).
  - Medium in fall and spring at a `tmean5_f` of 41-70 °F (UC IPM season plus a sourced temperature).
  - Medium after rain or at RH ≥ 80 at 41-68 °F (rain and RH values remain the team's).
  - Remove the cloud tier. Maximum medium.

### 3.9 Nematodes (`nematodes`, basis weather)

| Number | Class | Source |
|---|---|---|
| Soil 64 °F | (a) | Pest Notes: "Most nematode species are active during warm summer months and can't penetrate roots at soil temperatures below 64°F." — https://ipm.ucanr.edu/home-and-landscape/nematodes/ |
| Soil 75 °F (high) | (b) | Pest Notes: "Damage is most serious in warm, irrigated, sandy soils." |

- **Literature:**
  - `goodell1989` (*M. incognita*, California, abstract): "Hatch occurred below the reported 18 C activity threshold, was restricted below 12 C, and was inhibited below 10 C". 18 °C = 64.4 °F; that this is the source of UC IPM's 64 °F is an inference, not stated anywhere.
  - `vrain1978` (abstract): "Larvae of both species invaded roots and developed at 20, 16, and 12 C, but not at 8 C." Minimum 8.8 °C for *M. hapla*.
  - `desaeger_mhapla` (UF/IFAS, **strawberry**): "The optimum temperature for invasion and development of M. hapla is in the range 20–25°C. A mean temperature of 27°C may prevent its development". The sentence goes on: "even if some populations of this nematode can develop and reproduce on alfalfa at 30°C under controlled environmental conditions".
  - `ploeg1999` (UC Riverside, tomato, abstract): base 10.1 °C, 400 DD °C per generation; "The life cycle was completed on tomato between average soil temperatures of 16.2°C and 30.0°C but not at 35.4°C."
  - `lamondia2002` (strawberry, Connecticut): at least four *M. hapla* generations a year.
- **Proposal:**
  - High at soil 68-80 °F (the *M. hapla* optimum); above 80 °F falls back to medium.
  - Keep medium ≥ 64 °F (UC IPM). Ask the agronomist whether to lower it to about 54 °F for *M. hapla*.

### 3.10 Corn earworm (`corn_earworm`, basis weather)

| Number | Class | Source |
|---|---|---|
| March-June medium | (a) | PMG: "adults emerge from overwintering pupae in large numbers each spring, often early March to mid-April." — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/ |
| April start of the high window | (b) | PMG: "Corn earworm becomes more of a problem as the season progresses, especially in April and later and when temperatures start to warm." |
| June end of the high window | (c) | no statement |
| `tmax5_f` ≥ 70 | (b) | same sentence |
| Mild winter: Dec-Feb ≥ 1.5 °F above normal | (b) | PMG: "especially following a mild winter" |
| **55 °F (not used today)** | (a) | PMG: "On average, it takes 147 degree-days greater than 55ºF for the larvae to develop from newly hatched larvae to fourth instars." The UC IPM model page (Hartstack et al. 1976, Texas field) gives 54.7 °F / 91.9 °F. |

- **Literature:**
  - `ncsu_cew` (strawberry, NC): "Damaging population outbreaks in strawberries are most likely to occur during periods of warmer-than-usual temperatures, such as warm, and dry springs."
  - `lawton2022` (PNAS, full text): "diapausing H. zea pupae had significantly higher mortality below 0 °C and minimal mortality at 5 °C". These are soil temperatures.
  - `morey2012` (abstract): "lethal to overwintering pupae not because of low temperature extremes, but rather the length of time spent at near-zero temperatures".
- **No source found:** an air-temperature anomaly for "mild winter"; any California strawberry study linking spring temperature to infestation.
- **Proposal:**
  - High in April-June at a `tmean5_f` of 55 °F or more (UC IPM's own base).
  - Keep March-June medium.
  - Turn `mild_winter` into a note. A sourced version would need a winter soil-minimum feature and would rarely fire on the South Coast; that last point is an inference.

### 3.11 Armyworms (`armyworms`, basis seasonal)

- **Current:** medium in March-October when `tmax5_f` ≥ 70.
  - Months (b): PMG "Moths from overwintering larvae lay eggs in spring (late winter in Southern California)"; summer plantings and "Fall populations".
  - 70 °F (b): Pest Notes "The life cycle takes about a month in warm weather".
- **UC IPM model** (`ucipm_baw_model`, Hogg & Gutierrez 1980, field, Corcoran CA): "Lower developmental threshold: 54.0°F (12.2°C)", 882 DD °F egg to adult (females).
  - By that arithmetic a one-month generation needs a daily mean of about 83 °F.
  - A 70 °F daily high on the coast (mean about 60 °F) gives about 6 DD °F a day.
  - So "warm weather" does not mean a 70 °F high.
- **Literature:** `capinera_edis_baw` (UF/IFAS, mirror copy): "It rarely overwinters in areas where frost kills its host plants." It gives no threshold.
- **No source found:** any data on the western yellowstriped armyworm; any temperature or rain link to armyworm damage in strawberry. The Hilgardia 1980 PDF is scanned and was not read.
- **Proposal:** replace the 70 °F high with `tmean5_f` ≥ 54 °F ("development possible"); keep the months.

### 3.12 Cutworms (`cutworms`, basis seasonal)

- Months 3-5 and 9-11 (b): PMG "Most damage occurs in fall and spring, with the fall attack being more destructive"; "Most cutworms overwinter in strawberries as young larvae".
- UC IPM models:
  - Black cutworm (Midwest corn): 50.7 °F from January, 225 DD to damaging larvae, and the warning "Black cutworm presence in the field was far ahead of the predictions of development based on laboratory data".
  - Variegated cutworm (Ohio): 45.0 °F / 80.1 °F.

  Both assume migrant moths, which does not match field-overwintering cutworms in California.
- **No source found:** a weather link to cutworm damage in strawberry.
- **Proposal:** keep (seasonal).

### 3.13 Loopers (`loopers`, basis none)

- **UC IPM model** (Toba et al. 1973, Riverside, lab): 50.0 °F / 90.0 °F, 791.5 DD °F egg to adult.
- **PMG:** "Cabbage looper is most likely to become a pest in strawberries when the field is planted next to lettuce fields."
- **Literature:**
  - `franklin2010`: loopers "are unable to survive over-winter when temperatures are 10oC or below". Coastal Oxnard and Santa Maria hold resident populations.
  - `capinera_cl`: "looper populations in Virginia were highest during dry weather because rainfall assisted the spread of NPV". Qualitative, on crucifers.
- **Proposal:** keep `no_rule`.

### 3.14 Strawberry leafrollers (`strawberry_leafrollers`, basis seasonal)

- Both month windows are UC IPM:
  - June-July (a): "During late June and July, contamination of south coast fields…";
  - May-July (b): "as numbers increase in late spring or early summer".
- The orange tortrix and omnivorous leafroller models (UC IPM, California grapes) need a trap biofix.
- `varela2008` (California Agriculture, light brown apple moth): "Hot, dry conditions may reduce populations significantly". No daily number.
- `coop2019_lbam` (USPEST): 45 °F / 88 °F, first-flight peak at 495 DD °F from 1 January (includes Santa Cruz trap data). It could drive a future LBAM tier.
- **Proposal:** keep both month windows.

### 3.15 Strawberry crown moth (`strawberry_crown_moth`, basis seasonal)

- March-May (b): Pest Notes "In the spring, larvae emerge and feed for a few more weeks before pupating in the late spring."
- `pnw_crown_moth` (Oregon strawberry): "They become active in April and May and feed for a short time before pupating."
- **No source found:** a degree-day model (UC IPM page 404; none in the PNW handbook).
- **Proposal:** keep.

### 3.16 Hoplia beetle (`hoplia_beetle`, basis seasonal)

- March-May (a): Pest Notes "It is a problem only from late March to May when the adult beetles feed on light-colored blossoms."
- `molinar2003` (UCCE Fresno and Merced, strawberry): "adults emerge from holes in the soil around the middle of April and complete their adult life cycle around the middle of May". Grub damage shows in October-November after an August planting, which depends on the field, not the weather.
- **Proposal:** keep.

### 3.17 Weevils (`weevils`, basis seasonal)

- March-August (b): Pest Notes Weevils "The peak abundance of adults commonly is during spring and summer."
- UC IPM black vine weevil page: "Peak adult populations and leaf chewing occur in summer and early fall."
- `pnw_root_weevil` (strawberry): "From April to June, larvae pupate and adult emergence occurs."
- A Wisconsin degree-day value (400-600 DD above 50 °F) was found but is not used: it is not calibrated for California.
- **Proposal:** months 3-9.

### 3.18 Pillbugs and sowbugs (`pillbugs_and_sowbugs`, basis weather)

- **Current:** 5 mm of rain in 3 days → high; 2.5 mm in 7 days → medium; RH ≥ 85 → medium. All (b), from UC IPM "damp soil" and "minimize wetness of the soil surface".
- **Literature** (qualitative only):
  - `franklin_pillbug`: "avoiding overwatering leading to moist soil conditions";
  - `smigel2008`: conglobation reduces water loss up to 53% RH, a physiology result and not an activity threshold;
  - UKY ENTFACT-439: "heavily reliant on ambient humidity to survive" (not in the YAML).
- **No source found:** any rain amount or RH value tied to isopod activity or fruit damage. Searched: OpenAlex, EDIS, USU, Kentucky, Clemson.
- **Proposal:** a single medium tier after rain (the 5 mm value stays the team's); remove the RH and 7-day tiers.

### 3.19 Spittlebugs (`spittlebugs`, basis weather)

- **Current:** high below 70 °F with RH ≥ 80; medium below 75 °F with RH ≥ 72. All (b), from Pest Notes: "Meadow spittlebug requires cool, humid or moist conditions so it historically has been common in coastal areas."
- **Literature:**
  - `chartois2023` (Corsica, field): "cool and moist conditions appear more favorable … Humidity promotes hatching and survival of nymphs". No values.
  - `beal2021` (California North Coast vineyards, abstract): "Spittlemasses were first observed in February or March, while the emergence of adult spittlebugs did not occur until April or May".
  - `lago2023` (Spain): egg hatch base 9.2 °C from 1 December.
- **Proposal:** a single medium tier from February to May; the temperature and RH values remain the team's.

### 3.20 Garden symphylans (`garden_symphylans`, basis none)

- **UC IPM:** "They occur mainly in moist soils with good structure and a high organic matter content…"
- **Literature:** `umble2006` (ATTRA, Oregon, Washington and California): "In Oregon, Washington, and California, garden symphylans are generally found in the surface soil from March through November, with the highest surface populations observed in May and June." It gives no damage link and no soil-temperature number for upward movement.
- **Proposal:** keep `no_rule`. Option for the agronomist: a seasonal medium in May-June.

### 3.21 Wireworms (`wireworms`, basis none)

- **UC IPM:** "The larvae move up and down in the soil in response to temperature and moisture." No values.
- **Literature:**
  - `brouwer2021` (WSU Extension): "Wireworms are most active in spring and late summer when soil temperatures are between 50°F and 77°F".
  - `barsics2013` (review): larvae are in the upper 20 cm when "soil temperatures are above 10 °C".
- **Proposal:** add a medium tier at soil 50-77 °F (`soil_t7_f` already exists), only if JH agrees: field history after sod or pasture decides the risk. Otherwise keep `no_rule`.

## 4. Problems that cut across pests

1. **Averaging windows are the team's.** No source states the 5-day means, 3- and 7-day rain sums, the 7-day soil mean, or "a rain day = 1 mm". They are reasonable smoothing choices; the page should say so in one line.
2. **Mean versus high.** Lab, rearing and development temperatures are means or constants. Use `tmean5_f` for them; use `tmax5_f` only where the source speaks of highs (SWD 60-80 °F highs, the earwig and SWD heat limits).
3. **One grid point per county.** Model weather on a 2-25 km grid at one strawberry town. Coastal and inland fields in the same county can differ by several °F. Section 5 explains how CIMIS could check this.
4. **Development is not damage.** Even fully sourced rules say "the weather lets this pest develop or be active". Presence comes from scouting (counts and thresholds in UC IPM), transplants (mites), field history (symphylans, wireworms, hoplia) and neighbouring crops (loopers, lygus).

## 5. Weather data: Open-Meteo, CIMIS and NWS

**Tests from this server, 2026-11-10, one request each:**

| Request | Result |
|---|---|
| CIMIS `GET https://et.water.ca.gov/api/data?appKey=test&targets=2&startDate=2026-11-01&endDate=2026-11-02` | **no HTTP response**: curl timed out after 25 s (code 000). DNS resolves (`et.water.ca.gov` → 136.200.243.50), and `https://cimis.water.ca.gov/` also timed out after 10 s. The DWR parent site `water.ca.gov` loads, so both CIMIS hosts appear to be blocked from this network (an inference). |
| NWS `GET https://api.weather.gov/points/36.6777,-121.6555` (Salinas) | **HTTP 200** in 0.18 s |

**CIMIS changed in 2026.** The legacy CIMIS home page (Internet Archive copy of 2026-08-11, https://web.archive.org/web/20260811211554/https://cimis-legacy.water.ca.gov/) says: "The current (legacy) website and web API will remain operational through July 31, 2026, running in parallel with the new website and new web API". The new system also defaults to ASCE Penman-Monteith ET₀. The `et.water.ca.gov` endpoint tested above is the legacy one, and `appKey=test` is not a registered key, so that call would have failed in any case. The new API documentation (`cimis.water.ca.gov/web-api/…`) could not be read from here.

| | Open-Meteo (used now) | CIMIS (DWR) | NWS api.weather.gov |
|---|---|---|---|
| History | ERA5 from 1940, ERA5-Land from 1950, IFS 9 km from 2017 ([docs](https://open-meteo.com/en/docs/historical-weather-api)) | Station data from 1982 (each station from its start date); Spatial CIMIS 2 km ET₀ and solar radiation grid ([data.ca.gov](https://data.ca.gov/dataset/cimis-weather-station-spatial-cimis-data-web-api)) | none: "only 7 days of observations are retained" ([docs](https://www.weather.gov/documentation/services-web-api)) |
| Forecast | up to 16 days (14 usable in this project) | none | 7 days, about 2.5 km grid |
| Station or grid | grid / reanalysis (9-25 km history) | **measured stations** (more than 150) plus a 2 km grid for ET₀ and radiation | gridded forecast |
| Variables the rules use | all: temperature, RH, ET₀, soil temperature, radiation, cloud; leaf wetness in the forecast only | temperature, RH, ASCE ET₀, soil temperature, solar radiation; no leaf wetness, no cloud | temperature, dew point, RH, sky cover, precipitation; **no ET₀, soil or radiation** |
| Key | none on the free tier | registered appKey required for weather data | none; a User-Agent with contact details |
| Limits | 600 per minute, 5,000 per hour, 10,000 per day | not published | not published ("generous") |
| Licence | free tier **non-commercial only**: "You may only use the free API services for non-commercial purposes" ([terms](https://open-meteo.com/en/terms)). Data CC BY 4.0. Paid history needs the Professional plan ([pricing](https://open-meteo.com/en/pricing)). | "No restrictions on public use" (data.ca.gov metadata) | public domain ([disclaimer](https://www.weather.gov/disclaimer)) |
| Reachable from here | yes | **no** | yes |

**UC IPM uses CIMIS.** The degree-day calculator says: "Use weather data from California Irrigation Management Information Systems (CIMIS) or UC IPM's PestCast stations." (https://ipm.ucanr.edu/weather/degree-day-calculator/). Advisors and PCAs therefore compute the lygus 252/799 DD from CIMIS station temperatures, while this project computes them from gridded data.

**Nearest active CIMIS stations** (DWR station CSV, status as of 2023-02-08; distances from the project's towns):

| Town | Station |
|---|---|
| Salinas | #116 Salinas North (5.4 km) |
| Watsonville | #129 Pajaro (1.6 km), #209 Watsonville West II |
| Santa Maria | #232 Santa Maria II (5.1 km) |
| Nipomo | #202 Nipomo (7.8 km) |
| Oxnard | **none on the Oxnard Plain** since #156 Oxnard closed in 2017; nearest #198 Santa Paula (15.6 km) and #152 Camarillo (17.1 km) |
| Irvine | #75 Irvine |
| Escondido | #153 Escondido SPV |
| Fresno | #80 Fresno State |

**Recommendation:**
1. **Capstone: keep Open-Meteo.** It is the only one of the three that is reachable from here and has both history and forecast plus every variable the rules use. A university capstone fits the terms' non-commercial examples ("Public research conducted at public institutions. Use in educational content."). Keep the CC BY attribution.
2. **Validation: add CIMIS observed data.** Use the stations above to check `tmax5_f`, `rh5`, `soil_t7_f`, ET₀ and the lygus degree-days the way UC IPM's calculator computes them. This needs:
   - an appKey on the **new** CIMIS system;
   - a network that reaches the CIMIS hosts (not this server);
   - reading the new API documentation.
3. **JH production: CIMIS plus a licensed forecast.** A JH-run tool is commercial use under the Open-Meteo terms. Options: Open-Meteo Professional (history is not in the Standard plan), or CIMIS for observed data with NWS for the forecast.
4. **NWS** is a no-key, public-domain forecast backup only. Without ET₀, soil temperature or leaf wetness, rules using those features would return `no_data`.

## 6. Questions for the experts

**Who** (public pages opened on 2026-11-10; ucanr.edu profile pages often answered 403 to automated requests, so some were read from dated Internet Archive copies):

| Region | Person | Role and page |
|---|---|---|
| Santa Cruz–Monterey–San Benito | **Mark P. Bolda** | Farm Advisor, Strawberries & Caneberries, UCCE Santa Cruz County (Watsonville); UC IPM strawberry PMG author — https://www.ucanr.edu/people/mark-p-bolda (live, updated Oct 2026) |
| Santa Cruz–Monterey–San Benito | **Dylan J. Beal** | IPM Entomology Farm Advisor, UCCE Monterey County (Salinas); arthropod pests of leafy greens, berries and cole crops — https://www.ucanr.edu/county/monterey-county/entomology ; profile (Archive 2026-01-09) https://web.archive.org/web/20260109024436/https://ucanr.edu/people/dylan-j-beal |
| Ventura | **Oleg Daugovish** | Strawberry and Vegetable Crop Advisor, UCCE Ventura County — profile (Archive 2026-05-11) https://web.archive.org/web/20260511143511/https://ucanr.edu/people/oleg-daugovish |
| Ventura | **Hamutahl Cohen** | Entomology Advisor, UCCE Ventura County (berries among her crops) — https://web.archive.org/web/20251015025559/https://ucanr.edu/people/hamutahl-cohen |
| Santa Barbara–San Luis Obispo | **Vacant.** UC ANR's 2026 position proposal: "Since the departure of CE advisor Dara in early 2022, there has been no CE advisor covering SLO and SB focused on vegetable and berry crop production issues." — https://ucanr.edu/sites/default/files/2026-06/20%20Veg%20and%20Berry.pdf | |
| SLO, Santa Barbara, Ventura | **Christopher A. Greer** | Area IPM Advisor (UCCE San Luis Obispo); research focused mainly on disease and insect pests of strawberry and other crops; the current contact for Santa Maria and Nipomo — https://web.archive.org/web/20260113144833/https://ucanr.edu/people/christopher-greer |

- Surendra Dara, the former SLO/SB advisor, is listed as "Retired" by Oregon State (https://extension.oregonstate.edu/people/surendra-dara).
- JH Biotech's contact page names no agronomist; it gives "Technical & Product Support" at (805) 218-9450 (https://jhbiotech.com/contact).

**For the JH agronomist:**
1. **Field data.** Do JH trials or customer visits record dated, located pest counts (mites per leaflet, lygus per 20 sweeps, thrips per flower)? Anonymised, these are the only way to test the levels (proposal 5 of the original session).
2. **Lygus.** Do your growers record the date of the first adult in the field? If so, we replace the 15 April fallback.
3. **Spider mites.** Does dry air (afternoon RH below about 55%) or heat precede your mite calls? Is water stress ever the trigger in drip-irrigated fields, or should the ET₀ tier go?
4. **Spider mites after rain.** Does a rain of 5 mm or more visibly reduce mite counts in plastic-mulched beds?
5. **Thrips.** In Ventura and Oxnard, do you treat thrips for fruit bronzing, or do you see the May-July heat bronzing as a disorder (UC IPM's reading)?
6. **Broad and cyclamen mites.** Are they still a problem in your territory, and in which months? Do they come with transplants?
7. **SWD.** In strawberry, is infestation tied to humid weeks, or mainly to picking interval?
8. **Slugs and pillbugs.** Do customers ever ask about them? If not, should the page hide these pests?
9. **Lead time.** For which pests would a weather outlook change a JH recommendation, and how many days ahead (3, 7 or 14)?
10. **Weather station.** Which source do JH agronomists trust for degree-days: CIMIS (e.g. #152 Camarillo, #232 Santa Maria II, #129 Pajaro), on-farm stations, or a model grid?

**For the UCCE strawberry advisors** (Bolda and Beal for the Central Coast; Daugovish and Cohen for Ventura; Greer for Santa Maria and Nipomo):
1. **Lygus biofix (Bolda, Beal).** Which biofix do Watsonville and Salinas PCAs use in practice: the first adult in strawberries, or the first nymphs on mustard or radish? Is a 7-day treatment window after 252/799/1051 DD right with weekly scouting?
2. **Lygus degree-days (Bolda, Beal).** Are they computed from CIMIS #129, #116 or #209 with the UC IPM calculator? Could we compare our grid degree-days with yours for 2023-2025?
3. **Lygus and wet winters (Bolda).** Is there a rainfall or weed-biomass figure behind UC IPM's "abundance is highest after winters of higher rainfall"?
4. **Validation data (all).** Can we access the California Strawberry Commission lygus logger network (about 35 fields, per Dara 2011), Cal Poly Strawberry Center weekly lygus and mite samples, or your own trial counts?
5. **Mites (Beal, Greer).** Does the UC IPM twospotted-mite model (53.1 °F, 216.9 DD) match when you see mite build-up on the coast? Is there a Lewis mite weather pattern in Oxnard worth modelling separately?
6. **Thrips bronzing (Cohen, Daugovish).** Does UC IPM's "physiological cause" reading of severe whole-fruit bronzing match what you see? Should a weather tool show it as a heat disorder rather than as thrips risk?
7. **Nematodes (all).** In California strawberry, does *M. hapla* activity start near 54 °F soil, rather than UC IPM's general 64 °F?
8. **SWD (Bolda, Greer).** Is SWD a field problem in day-neutral strawberries in Watsonville and Santa Maria, and in which months?
9. **Seasonal windows (Bolda, Daugovish).** Are hoplia (March-May), crown moth (March-May), leafrollers (May-July), cutworms (March-May and September-November) and weevils (March-September) right for both regions?
10. **No-rule pests (all).** Do you agree that loopers and garden symphylans have no useful weather signal? Is a soil temperature of 50-77 °F a sensible "wireworms active" window for California fields?
11. **Santa Maria (Greer).** With the SLO/SB berry post vacant, who collects pest data in Santa Maria and Nipomo, and could we get access?

## 7. Wording for the web page, API and paper

**Name.** Call the output **weather suitability**, not "pest risk" or "pest prediction".
- Web card title: **"Weather suitability: Lygus bugs — High"**.
- API: keep `level` for compatibility, add `kind: "weather_suitability"`, and rename the display string "risk" to "weather suitability" in the page and in RAG answers.
- Paper: "a rule-based weather-suitability index derived from UC IPM guidelines and published development thresholds".

**One sentence under every level** (page, API `message`, app card):
> Weather suitability says how favourable the recent and forecast weather is for this pest to develop or be active, according to UC IPM and published studies. It does not say the pest is in your field. Only scouting does.

**Level wording:**
- **High**: weather strongly favours this pest now (a UC IPM number or a published threshold is met). Scout this week.
- **Medium**: weather or season allows this pest. Keep to your normal scouting.
- **Low**: weather is unfavourable for this pest now.
- **No weather rule**: UC IPM and the literature give no weather condition for this pest (loopers, garden symphylans). Use field history and scouting.

**Evidence label per pest**, shown as a small tag next to the level (API field `evidence_label`):

| Tag | Shown text | When |
|---|---|---|
| `uc_ipm_number` | "UC IPM number" | the top tier rests on a number UC IPM publishes (e.g. lygus 54 °F / 252 DD; spider-mite model 53.1 °F / 216.9 DD; SWD 91 °F) |
| `uc_ipm_season` | "UC IPM season" | only the time of year UC IPM gives (cutworms, hoplia, crown moth, leafrollers, weevils, earwigs) |
| `literature` | "Published study" | a cited study or extension value outside UC IPM (cyclamen and broad mite, slugs, nematode high tier, thrips, wireworms) |
| `no_source` | "Team estimate" | the value is the team's or there is no rule (pillbugs, spittlebugs, loopers, symphylans) |

- When a rule still holds a team number, add "(includes a team estimate pending expert review)" and list the number in the detail view.
- The per-pest assignment is in the table in section 1 and in `evidence_label` / `team_numbers_remaining` in the YAML.

**Paper sentence:**
> Each level is labelled by the strength of its evidence (UC IPM number, UC IPM season, published study, team estimate). Levels were checked only for direction against the months UC IPM names (2023-2025, eight counties), not against field counts. Field validation is future work.

## 8. References

The full list, generated from `citations:` in `weather_thresholds.yaml` (key → reference). "abstract" means only the abstract was read.

- `ucipm_pn_aphids`: *Pest Notes: Aphids*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/aphids/> [extension]
- `ucipm_pmg_aphids`: *Strawberry PMG: Aphids*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/aphids/> [extension]
- `ucipm_gpa_model`: *Phenology model: Green Peach Aphid*. UC Statewide IPM Program. <https://ipm.ucanr.edu/weather/phenology-models-description/green-peach-aphid/> [model; potato (Pennsylvania)]
- `ucipm_pn_armyworms`: *Pest Notes: Armyworms*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/armyworms/> [extension]
- `ucipm_pmg_baw`: *Strawberry PMG: Beet Armyworm*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/> [extension]
- `ucipm_baw_model`: *Phenology model: Beet Armyworm (Hogg and Gutierrez 1980, Hilgardia 48:1-36)*. UC Statewide IPM Program. <https://ipm.ucanr.edu/weather/phenology-models-description/beet-armyworm/> [model; cotton, Corcoran CA (field)]
- `ucipm_pn_broad_cyclamen`: *Pest Notes: Broad Mite and Cyclamen Mite*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/broad-mite-and-cyclamen-mite/> [extension]
- `ucipm_pmg_cyclamen`: *Strawberry PMG: Cyclamen Mite*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/> [extension]
- `ucipm_pmg_cew`: *Strawberry PMG: Corn Earworm*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/> [extension]
- `ucipm_cew_model`: *Phenology model: Corn Earworm, Cotton Bollworm, Tomato Fruitworm (Hartstack et al. 1976)*. UC Statewide IPM Program. <https://ipm.ucanr.edu/weather/phenology-models-description/corn-earworm-cotton-bollworm-tomato-fruitworm/> [model; College Station TX (field)]
- `ucipm_pmg_cutworms`: *Strawberry PMG: Cutworms*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/cutworms/> [extension]
- `ucipm_pn_earwigs`: *Pest Notes: Earwigs*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/earwigs/> [extension]
- `ucipm_pmg_earwig`: *Strawberry PMG: European Earwig*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/> [extension]
- `ucipm_pmg_symphylans`: *Strawberry PMG: Garden Symphylans*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/garden-symphylans/> [extension]
- `ucipm_pn_hoplia`: *Pest Notes: Hoplia Beetle (Publication 7499)*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/hoplia-beetle/> [extension]
- `ucipm_pmg_looper`: *Strawberry PMG: Cabbage Looper*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/> [extension]
- `ucipm_pmg_lygus`: *Strawberry PMG: Lygus Bug*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/> [extension]
- `ucipm_pn_lygus`: *Pest Notes: Lygus Bugs*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/lygus-bugs/> [extension]
- `ucipm_lygus_model`: *Phenology model: Lygus Bug (Pickel, Welch and Walsh 1990, Santa Cruz County extension publication)*. UC Statewide IPM Program. <https://ipm.ucanr.edu/weather/phenology-models-description/lygus-bug/> [model; strawberry, Santa Cruz County CA (field)]
- `ucipm_pn_nematodes`: *Pest Notes: Nematodes*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/nematodes/> [extension]
- `ucipm_pn_pillbugs`: *Pest Notes: Pillbugs and Sowbugs*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/> [extension]
- `ucipm_pn_snails`: *Pest Notes: Snails and Slugs*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/> [extension]
- `ucipm_pmg_slugs`: *Strawberry PMG: Slugs*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/slugs/> [extension]
- `ucipm_pn_spider_mites`: *Pest Notes: Spider Mites*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/spider-mites/> [extension]
- `ucipm_pmg_lewis_mite`: *Strawberry PMG: Lewis Spider Mite*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/> [extension]
- `ucipm_pmg_spider_mites`: *Strawberry PMG: Spider Mites*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/> [extension]
- `ucipm_tssm_model`: *Phenology model: Twospotted Spider Mite (Carey and Bradley 1982, Acarologia 23:333-345)*. UC Statewide IPM Program. <https://ipm.ucanr.edu/weather/phenology-models-description/twospotted-spider-mite/> [model; cotton, Five Points CA (laboratory)]
- `ucipm_pn_spittlebugs`: *Pest Notes: Spittlebugs*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/spittlebugs/> [extension]
- `ucipm_pn_swd`: *Pest Notes: Spotted Wing Drosophila*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/> [extension]
- `ucipm_pmg_swd`: *Strawberry PMG: Spotted-Wing Drosophila*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/> [extension]
- `ucipm_pn_crown_moth`: *Pest Notes: Strawberry Crown Moth*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/> [extension]
- `ucipm_pmg_leafrollers`: *Strawberry PMG: Leafrollers*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/> [extension]
- `ucipm_pmg_wft`: *Strawberry PMG: Western Flower Thrips*. UC Statewide IPM Program. <https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/> [extension]
- `ucipm_pn_thrips`: *Pest Notes: Thrips*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/thrips/> [extension]
- `ucipm_pn_weevils`: *Pest Notes: Weevils*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/weevils/> [extension]
- `ucipm_pn_bvw`: *Pest Notes: Black Vine Weevil*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/black-vine-weevil/> [extension]
- `ucipm_pn_wireworms`: *Pest Notes: Wireworms*. UC Statewide IPM Program. <https://ipm.ucanr.edu/home-and-landscape/wireworms/> [extension]
- `bayu2017`: Bayu MSYI, Ullah MS, Takano Y, Gotoh T (2017). *Impact of constant versus fluctuating temperatures on the development and life history parameters of Tetranychus urticae*. Experimental and Applied Acarology 72(3):205-227. doi:10.1007/s10493-017-0151-9. <https://pubmed.ncbi.nlm.nih.gov/28707033> [lab; read: abstract]
- `praslicka2004`: Praslicka J, Huszar J (2004). *Influence of temperature and host plants on the development and fecundity of the spider mite Tetranychus urticae*. Plant Protection Science 40(4):141-144. <https://www.agriculturejournals.cz/pdfs/pps/2004/04/05.pdf> [lab; read: full_text]
- `messelink2020`: Messelink G, Leman A (2020). *Are low humidity levels a limiting factor for spider mite control by phytoseiid predators under fluctuating climatic conditions?*. IOBC-WPRS Bulletin 149:101-102. <https://edepot.wur.nl/519096> [greenhouse; read: full_text]
- `shibuya2016`: Shibuya T, Itagaki K, Ueyama S, Hirai N, Endo R (2016). *Atmospheric humidity influences oviposition rate of Tetranychus urticae through morphological responses of host Cucumis sativus leaves*. Journal of Economic Entomology 109(1):255-258. doi:10.1093/jee/tov312. <https://pubmed.ncbi.nlm.nih.gov/26511981> [lab; read: abstract]
- `ubara2015`: Ubara M, Osakabe M (2015). *Suspension of egg hatching caused by high humidity and submergence in spider mites*. Environmental Entomology 44(4):1210-1219. doi:10.1093/ee/nvv080. <https://pubmed.ncbi.nlm.nih.gov/26314067> [lab; read: abstract]
- `okada2021`: Okada S, Yano S (2021). *Oviposition-site shift in phytophagous mites reflects a trade-off between predator avoidance and rainstorm resistance*. Biology Letters 17(3):20200669. doi:10.1098/rsbl.2020.0669. <https://pubmed.ncbi.nlm.nih.gov/33653092> [field_and_lab; read: abstract]
- `ximenez2017`: Ximenez-Embun MG, Castanera P, Ortego F (2017). *Drought stress in tomato increases the performance of adapted and non-adapted strains of Tetranychus urticae*. Journal of Insect Physiology 96:73-81. doi:10.1016/j.jinsphys.2016.10.015. <https://pubmed.ncbi.nlm.nih.gov/27789296> [lab; read: abstract]
- `stoyenoff2001`: Stoyenoff JL (2001). *Plant washing as a pest management technique for control of aphids*. Journal of Economic Entomology 94(6):1492-1499. <https://pubmed.ncbi.nlm.nih.gov/11777054> [field; hibiscus (hose washing, not rain); read: abstract]
- `dara2017`: Dara SK, Fernandez de Soto J (2017). *Biology and Management of Spider Mites in Strawberry*. UC Cooperative Extension San Luis Obispo / Santa Barbara. <https://ucanr.edu/sites/default/files/2018-05/284203.pdf> [extension; read: full_text]
- `vt2021_cyclamen`: Lopez L, Samtani J, Flanagan R (2021). *Cyclamen Mite in Virginia Strawberries (ENTO-451NP)*. Virginia Cooperative Extension. <https://ext.vt.edu/content/pubs_ext_vt_edu/en/ENTO/ENTO-451/ENTO-451.html> [extension; read: full_text]
- `ncsu_cyclamen`: Lopez L, Burrack H, Toennisson A (2014, rev. 2024). *Cyclamen Mites in Strawberries*. NC State Extension. <https://content.ces.ncsu.edu/cyclamen-mites-in-strawberries> [extension; read: full_text]
- `uconn_broad_mite`: Pundt L (2001, rev. 2024). *Managing Broad Mites on Greenhouse Crops*. University of Connecticut IPM. <https://ipm.cahnr.uconn.edu/ipm-managing-broad-mites-on-greenhouse-crops/> [extension; read: full_text]
- `luypaert2014`: Luypaert G, Witters J, Van Huylenbroeck J, Maes M, De Riek J, De Clercq P (2014). *Temperature-dependent development of the broad mite Polyphagotarsonemus latus on Rhododendron simsii*. Experimental and Applied Acarology 63(3):389-400. doi:10.1007/s10493-014-9777-z. <https://pubmed.ncbi.nlm.nih.gov/24509789> [lab; read: abstract]
- `ferreira2006`: Ferreira RCF, de Oliveira JV, Haji FNP, Gondim MGC Jr (2006). *Biology, thermal requirements and fertility life table of the broad mite Polyphagotarsonemus latus in grape cv. Italia (in Portuguese)*. Neotropical Entomology 35(1):126-132. doi:10.1590/s1519-566x2006000100017. <https://pubmed.ncbi.nlm.nih.gov/17352078> [lab; read: abstract]
- `cooper2012`: Cooper WR, Spurgeon DW (2012). *Temperature dependent development of Lygus hesperus nymphs*. Journal of Economic Entomology 105(3):860-865. doi:10.1603/ec11312. <https://pubmed.ncbi.nlm.nih.gov/22812122> [lab; read: abstract]
- `mcdonald1998`: McDonald JR, Bale JS, Walters KFA (1998). *Effect of temperature on development of the Western Flower Thrips, Frankliniella occidentalis*. European Journal of Entomology 95:301-306. <https://www.eje.cz/pdfs/eje/1998/02/14.pdf> [lab; read: full_text]
- `nondillo2008`: Nondillo A, Redaelli LR, Botton M, Pinent SM, Gitz R (2008). *Thermal requirements and estimate of the annual number of generations of Frankliniella occidentalis on strawberry crop (in Portuguese)*. Neotropical Entomology 37(6):646-650. doi:10.1590/s1519-566x2008000600004. <https://pubmed.ncbi.nlm.nih.gov/19169551> [lab; strawberry; read: abstract]
- `uspest_wft`: Oregon State University IPPC (USPEST.org) (n.d.). *Western flower thrips degree-day model (vegetables), validation status: under development*. <http://www.uspest.org/cgi-bin/ddmodel2.pl?spp=wft&uco=1&shd=0&mkg=0> [model; read: extension_page]
- `schneeberger2026`: Schneeberger L, Mouratidis A, Dekumbis V, Norgrove L, Sutter L (2026). *Factors driving thrips pressure across strawberry-growing regions in Switzerland*. Journal of Pest Science. doi:10.1007/s10340-025-02000-2. <https://link.springer.com/article/10.1007/s10340-025-02000-2> [field; strawberry; read: full_text]
- `parajulee2007`: Parajulee MN (2007). *Influence of constant temperatures on life history parameters of the cotton aphid, Aphis gossypii, infesting cotton*. Environmental Entomology 36(4):666-672. doi:10.1603/0046-225x(2007)36[666:ioctol]2.0.co;2. <https://pubmed.ncbi.nlm.nih.gov/17716456> [lab; read: abstract]
- `bernardi2012`: Bernardi D, Garcia MS, Botton M, Nava DE (2012). *Biology and fertility life table of the green aphid Chaetosiphon fragaefolli on strawberry cultivars*. Journal of Insect Science 12:28. <https://pubmed.ncbi.nlm.nih.gov/22958325> [lab; strawberry; read: abstract]
- `bernardi2013`: Bernardi D, Araujo ES, Zawadneak MA, Botton M, Mogor AF, Garcia MS (2013). *Aphid species and population dynamics associated with strawberry*. Neotropical Entomology. <https://pubmed.ncbi.nlm.nih.gov/27193281> [field; strawberry; read: abstract]
- `yuan2026`: Yuan Q, Dong Z, Ly Z (2026). *Humidity modulates the effects of high temperature on the thermal tolerance of 4 aphid species*. Journal of Insect Science. <https://pubmed.ncbi.nlm.nih.gov/41707063> [lab; read: abstract]
- `tochen2014`: Tochen S, Dalton DT, Wiman N, Hamm C, Shearer PW, Walton VM (2014). *Temperature-related development and population parameters for Drosophila suzukii on cherry and blueberry*. Environmental Entomology 43(2):501-510. doi:10.1603/EN13200. <https://pubmed.ncbi.nlm.nih.gov/24612968> [lab; read: abstract]
- `tochen2016`: Tochen S, Woltz JM, Dalton DT, Lee JC, Wiman NG, Walton VM (2016). *Humidity affects populations of Drosophila suzukii in blueberry*. Journal of Applied Entomology. <https://ir.library.oregonstate.edu/downloads/qb98mh25h> [lab_and_field; read: full_text]
- `ryan2016`: Ryan GD, Emiljanowicz L, Wilkinson F, Kornya M, Newman JA (2016). *Thermal tolerances of the spotted-wing drosophila Drosophila suzukii*. Journal of Economic Entomology 109(2):746-752. doi:10.1093/jee/tow006. <https://pubmed.ncbi.nlm.nih.gov/26880397> [lab; read: abstract]
- `enriquez2017`: Enriquez T, Colinet H (2017). *Basal tolerance to heat and cold exposure of the spotted wing drosophila, Drosophila suzukii*. PeerJ 5:e3112. doi:10.7717/peerj.3112. <https://pubmed.ncbi.nlm.nih.gov/28348931> [lab; read: abstract]
- `wiman2014`: Wiman NG, Walton VM, Dalton DT, et al. (2014). *Integrating temperature-dependent life table data into a matrix projection model for Drosophila suzukii population estimation*. PLoS ONE 9(9):e106909. doi:10.1371/journal.pone.0106909. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4156384> [model; read: full_text]
- `uspest_swd`: Coop L, Dreves A (OSU IPPC) (2015). *Spotted Wing Drosophila Degree-Day Model (vers. 3)*. USPEST.org. <https://uspest.org/wea/swdmodel2.pdf> [model; read: full_text]
- `lawton2022`: Lawton D, Huseth AS, Kennedy GG, Morey AC, Hutchison WD, Reisig DD, et al. (2022). *Pest population dynamics are related to a continental overwintering gradient*. PNAS 119(37):e2203230119. doi:10.1073/pnas.2203230119. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9477387/> [model_and_field; read: full_text]
- `morey2012`: Morey AC, Hutchison WD, Venette RC, Burkness EC (2012). *Cold hardiness of Helicoverpa zea pupae*. Environmental Entomology 41(1):172-179. doi:10.1603/EN11026. <https://pubmed.ncbi.nlm.nih.gov/22525073> [lab; read: abstract]
- `ncsu_cew`: Lopez L (2014, rev. 2026). *Corn Earworm in Strawberries*. NC State Extension. <https://content.ces.ncsu.edu/corn-earworm-in-strawberries> [extension; strawberry; read: full_text]
- `capinera_cl`: Capinera JL (1999, rev. 2017). *Cabbage Looper, Trichoplusia ni (EENY-116)*. UF/IFAS EDIS (mirror copy). <https://www.growables.org/informationVeg/documents/CabbageLooper.pdf> [extension; read: full_text]
- `capinera_edis_baw`: Capinera JL (1999, rev. 2017). *Beet Armyworm, Spodoptera exigua (EENY105)*. UF/IFAS EDIS (mirror copy). <http://growables.org/informationVeg/documents/BeetArmyworm.pdf> [extension; read: full_text]
- `franklin2010`: Franklin MT, Ritland CE, Myers JH (2010). *Genetic analysis of cabbage loopers, Trichoplusia ni, a seasonal migrant in western North America*. Evolutionary Applications 4(1):89-99. doi:10.1111/j.1752-4571.2010.00135.x. <https://pmc.ncbi.nlm.nih.gov/articles/PMC3352513/> [field; read: full_text]
- `varela2008`: Varela LG, Johnson MW, Strand L, Wilen CA, Pickel C (2008). *Light brown apple moth's arrival in California worries commodity groups*. California Agriculture 62(2):57-61. <https://californiaagriculture.org/article/109235-light-brown-apple-moth-s-arrival-in-california-worries-commodity-groups.pdf> [review; read: full_text]
- `coop2019_lbam`: Coop L, Barker B (OSU IPPC) (2019). *IPPC Model Synthesis Summary: Light Brown Apple Moth Phenology (degree-day) Model v2.0*. <http://mint.ippc.orst.edu/wea/LBAM_model_analysis2.pdf> [model; read: full_text]
- `pnw_crown_moth`: Pacific Northwest Insect Management Handbook (2015, mod. 2026). *Strawberry - Strawberry crown moth*. <https://pnwhandbooks.org/insect/small-fruit/strawberry/strawberry-strawberry-crown-moth> [extension; strawberry; read: full_text]
- `capinera_earwig`: Capinera JL (2010). *European Earwig, Forficula auricularia (EENY483)*. UF/IFAS EDIS. doi:10.32473/edis-in875-2010. <https://ask.ifas.ufl.edu/publication/IN875> [review; read: full_text]
- `binns2021`: Binns M, Hoffmann AA, van Helden M, Heddle T, Hill MP, Macfadyen S, Nash MA, Umina PA (2021). *Lifecycle of the invasive omnivore, Forficula auricularia, in Australian grain growing environments*. Pest Management Science. doi:10.1002/ps.6206. <https://pmc.ncbi.nlm.nih.gov/articles/PMC7986395> [field; read: full_text]
- `lordan2015`: Lordan J, Alegre S, Moerkens R, Sarasua MJ, Alins G (2015). *Phenology and interspecific association of Forficula auricularia and Forficula pubescens in apple orchards*. Spanish Journal of Agricultural Research 13(1):e10-003. doi:10.5424/sjar/2015131-6814. <https://repository.uantwerpen.be/docman/irua/137f0b/470ba4dd.pdf> [field; read: full_text]
- `ahdb_slugs`: AHDB (UK) (n.d.). *What conditions favour slugs?*. AHDB Knowledge Library. <https://potatoes.ahdb.org.uk/knowledge-library/what-conditions-favour-slugs> [extension; read: full_text]
- `kozlowski2011`: Kozlowski J, Jaskulska M, Kaluski T, Kozlowska M (2011). *The effect of temperature and humidity on the grazing activity of Deroceras reticulatum and the damage to rape plants*. Folia Malacologica 19(4). doi:10.2478/v10125-011-0017-4. <https://doi.org/10.2478/v10125-011-0017-4> [lab; read: abstract]
- `willis2008`: Willis JC, Bohan DA, Powers SJ, Choi YH, Park J, Gussin E (2008). *The importance of temperature and moisture to the egg-laying behaviour of a pest slug, Deroceras reticulatum*. Annals of Applied Biology 153(1):105-115. doi:10.1111/j.1744-7348.2008.00242.x. <https://researchportal.ukhsa.gov.uk/en/publications/the-importance-of-temperature-and-moisture-to-the-egg-laying-beha> [lab; read: abstract]
- `willis2006`: Willis JC, Bohan DA, Choi YH, Conrad KF, Semenov MA (2006). *Use of an individual-based model to forecast the effect of climate change on the dynamics, abundance and geographical range of the pest slug Deroceras reticulatum in the UK*. Global Change Biology 12(9):1643-1657. doi:10.1111/j.1365-2486.2006.01201.x. <https://researchportal.ukhsa.gov.uk/en/publications/use-of-an-individual-based-model-to-forecast-the-effect-of-climat> [model; read: abstract]
- `price2024`: Price CSV, Harris WE, Forbes E, Walters KFA (2024). *Spatial aggregations of the grey field slug Deroceras reticulatum are unstable under abnormally high soil moisture conditions*. Insects 15(10):819. doi:10.3390/insects15100819. <https://doi.org/10.3390/insects15100819> [lab_and_field; read: abstract]
- `dekle_cornu`: Dekle GW, Fasulo TR (2001 (current web version)). *Brown Garden Snail, Cornu aspersum (EENY240)*. UF/IFAS EDIS. <https://ask.ifas.ufl.edu/publication/IN396> [extension; read: full_text]
- `smigel2008`: Smigel JT, Gibbs AG (2008). *Conglobation in the pill bug, Armadillidium vulgare, as a water conservation mechanism*. Journal of Insect Science 8:44. doi:10.1673/031.008.4401. <https://doi.org/10.1673/031.008.4401> [lab; read: abstract]
- `franklin_pillbug`: Franklin JA, Byron MA, Gillett-Kaufman JL (n.d.). *Pillbug, Roly-Poly, Woodlouse Armadillidium vulgare (EENY630)*. UF/IFAS EDIS. <https://edis.ifas.ufl.edu/publication/IN1099> [extension; read: full_text]
- `lago2023`: Lago C, Gimenez-Romero A, Morente M, Matias MA, Moreno A, Fereres A (2023). *Degree-day-based model to predict egg hatching of Philaenus spumarius*. Environmental Entomology. doi:10.1093/ee/nvad013. <https://pmc.ncbi.nlm.nih.gov/articles/PMC10272708> [field_and_model; read: full_text]
- `chartois2023`: Chartois M, Mesmin X, Quiquerez I, Borgomano S, Farigoule P, et al. (2023). *Environmental factors driving the abundance of Philaenus spumarius in mesomediterranean habitats of Corsica (France)*. Scientific Reports 13. doi:10.1038/s41598-023-28601-4. <https://www.nature.com/articles/s41598-023-28601-4> [field; read: full_text]
- `beal2021`: Beal DJ, Cooper ML, Daugherty MP, Purcell AH, Almeida RPP (2021). *Seasonal abundance and infectivity of Philaenus spumarius, a vector of Xylella fastidiosa in California vineyards*. Environmental Entomology 50(2):467-476. doi:10.1093/ee/nvaa178. <https://doi.org/10.1093/ee/nvaa178> [field; read: abstract]
- `umble2006`: Umble J, Dufour R, Fisher G, Fisher J, Leap J, Van Horn M (2006). *Symphylans: Soil Pest Management Options (ATTRA IP283)*. NCAT / ATTRA. <https://www.ncat.org/publication/symphylans> [extension; read: full_text]
- `brouwer2021`: Brouwer B, Diehl B, et al. (2021). *Biology and Management of Wireworms in Western Washington (FS364E)*. Washington State University Extension. <https://wpcdn.web.wsu.edu/wp-extension/uploads/sites/2056/2023/06/FS364E.pdf> [extension; read: full_text]
- `barsics2013`: Barsics F, Haubruge E, Verheggen FJ (2013). *Wireworms' management: an overview of the existing methods, with particular regards to Agriotes spp.*. Insects 4(1):117-152. doi:10.3390/insects4010117. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4553433/> [review; read: full_text]
- `goodell1989`: Goodell PB, Ferris H (1989). *Influence of environmental factors on the hatch and survival of Meloidogyne incognita*. Journal of Nematology 21(3):328-334. <https://pmc.ncbi.nlm.nih.gov/articles/PMC2618941> [lab; read: abstract]
- `vrain1978`: Vrain TC, Barker KR, Holtzman GI (1978). *Influence of low temperature on rate of development of Meloidogyne incognita and M. hapla larvae*. Journal of Nematology 10(2):166-171. <https://pubmed.ncbi.nlm.nih.gov/19305832> [lab_and_field; read: abstract]
- `ploeg1999`: Ploeg AT, Maris PC (1999). *Effects of temperature on the duration of the life cycle of a Meloidogyne incognita population*. Nematology 1(4):389-393. doi:10.1163/156854199508388. <https://doi.org/10.1163/156854199508388> [lab; read: abstract]
- `desaeger_mhapla`: Desaeger J (n.d. (current web version)). *Meloidogyne hapla, the Northern Root-Knot Nematode, in Florida Strawberries and Associated Double-Cropped Vegetables (ENY-070)*. UF/IFAS EDIS. <https://ask.ifas.ufl.edu/publication/IN1224> [extension; strawberry; read: full_text]
- `lamondia2002`: LaMondia JA (2002). *Seasonal populations of Pratylenchus penetrans and Meloidogyne hapla in strawberry roots*. Journal of Nematology 34(4):409-413. <https://pubmed.ncbi.nlm.nih.gov/19265965> [field; strawberry; read: abstract]
- `pnw_root_weevil`: Pacific Northwest Insect Management Handbook (n.d.). *Strawberry - Root weevil*. <https://pnwhandbooks.org/insect/small-fruit/strawberry/strawberry-root-weevil> [extension; strawberry; read: full_text]
- `molinar2003`: Molinar R, Norton M (2003). *Hoplia - A New Pest in Strawberries*. UC Cooperative Extension Fresno / Merced. <https://ucanr.edu/sites/default/files/2010-08/40473.pdf> [field_observation; strawberry; read: full_text]
