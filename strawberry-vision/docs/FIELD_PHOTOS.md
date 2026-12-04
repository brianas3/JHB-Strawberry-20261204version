# Public sources of real field photos (PLAN #17)

Date: 2026-11-10

PLAN item #17 asks where to find real field photos for the photo pests: a pest on a strawberry plant in the field, taken the way a grower would take it, not a studio or lab macro. Spider-mite recall on the reviewed strawberry-context photos (`test_context`, README) was 0.80, against a target of 0.85. The JH Dropbox photos do not fill the gap: their pest photos are UC IPM reference photos (`docs/JH_PHOTOS.md`). This note is links only. Nothing was downloaded and nothing was installed. All counts come from reading web pages and public JSON APIs (iNaturalist, GBIF, Bugwood, Zenodo, DataCite, Kaggle, GitHub, Hugging Face) on 2026-11-10; four of them were re-checked independently (iNat RG *T. urticae* 307, *Tetranychus* 1,107, *Lygus* 12,385; Bugwood Tetranychidae on *Fragaria* 7). Downloading anything, or using any new dataset, needs the owner's explicit approval first, under the dependency gate in `strawberry-vision/CLAUDE.md`. Each approved source must also get a D-number in `DEPENDENCIES.md`.

**Already in use (approved):** iNaturalist research-grade photos (D4, plus the "description mentions strawberry" pass and the host-plant-field context photos), and the Afzaal Kaggle disease set (D3). `DEPENDENCIES.md` already lists the IP102 subset and the OSU spider-mite dataset as "Not used". Current manifest (`data/manifest.csv`, read-only check):

| Class | Photos | iNat observations |
|---|---|---|
| spider mite | 721 | 352 |
| lygus | 863 | 843 |
| aphids | 1,139 | 720 |
| thrips | 718 | 350 |
| cyclamen mite | 40 | 19 |

**How to read the counts**
- iNat numbers are **observations**, not photos: `total_results` from `api.inaturalist.org/v1/observations?...&per_page=0`.
- "RG" means `quality_grade=research`. "all" means every quality grade with `photos=true`.
- Licence split: `photo_license=cc0,cc-by` versus `photo_license=cc-by-nc`. Each counts observations that have at least one photo under that licence.
- GBIF numbers are occurrences with `mediaType=StillImage`, from `api.gbif.org/v1/occurrence/search?...&limit=0`, split by `facet=datasetKey` or `basisOfRecord`.
- Bugwood numbers come from `api.bugwoodcloud.org/v2/image?subject=<id>` (subject counts include child taxa) and from `/v2/image/<num>` for image type and licence.
- Bugwood licence codes come from the site's own JS: `commercial` 1 or 4 is CC BY-NC 3.0 US; 2 or 3 is CC BY 3.0 US.
- "Commercial yes" means the licence itself allows commercial use. Bugwood's caveat is under Bugwood below.

## 1. Spider mites (`strawberry_spider_mite`: *T. urticae*, *T. cinnabarinus*, *T. turkestani*, *E. lewisi*)

| Source | Link | Approx. count (with query/date) | Licence (commercial yes/no) | Field vs lab | Strawberry host? | Notes |
|---|---|---|---|---|---|---|
| iNaturalist, species | `api.inaturalist.org/v1/observations?taxon_id=203333&quality_grade=research&per_page=0` (T. urticae); taxa 263191, 263198, 297561 | *T. urticae*: 307 RG (1,557 all). *T. cinnabarinus*: 9 RG (79 all). *T. turkestani*: 0 RG (2 all). *E. lewisi*: 0 RG (2 all). 2026-11-10 | *T. urticae* RG: 110 obs CC0/CC-BY (yes), 132 CC-BY-NC (no) | Mixed: mostly macro photos of garden or house plants | Mostly not strawberry | Already the main source (D4). The manifest already holds 352 spider-mite observations. |
| iNaturalist, genus *Tetranychus* (incl. species) | `...?taxon_id=203334&quality_grade=research&per_page=0` | 1,107 RG (3,523 all). 2026-11-10 | 310 CC0/CC-BY (yes), 585 CC-BY-NC (no) | Mixed | Mostly not strawberry | Extended tier in `config.json` |
| iNaturalist, host-plant observation fields | `...?taxon_id=203334&field:Host%20Plant%20ID=` (also `Host plant`, `Host`, `Insect Host Plant`, `Host Plant Genus`, `Interaction->Herbivore of`) | Observations with the field set: Host Plant ID 45, Host plant 42, Host 43, Herbivore of 91, Insect Host Plant 1, Host Plant Genus 1. Of these, **1** has a *Fragaria* value: obs 341802248 (needs-ID, Kaohsiung TW). 2026-11-10 | That 1 observation is CC0 (yes) | Field | Yes (1) | The `field:` filter works, but values are taxon IDs and must match exactly, so values were checked against the 48 *Fragaria* taxon IDs. The interaction fields hold no strawberry. Obs 341802248 is **not** in the manifest (needs-ID). |
| iNaturalist, text "strawberry" | `...?taxon_id=203334&q=strawberry&search_on=description` | 12 obs (2 RG, 9 needs-ID, 1 casual). 10 of 12 are already in the manifest. The other 2 (38678696, 111574302) are all-rights-reserved. 2026-11-10 | Of the 12: 8 CC-BY-NC, 1 CC-BY, 1 CC0, 2 none | Field | Mentions strawberry | Use `search_on=description`. Plain `q=strawberry` also matches taxon common names such as "strawberry spider mite". |
| GBIF, *T. urticae* | `api.gbif.org/v1/occurrence/search?taxonKey=2130185&mediaType=StillImage&limit=0&facet=datasetKey` | 6,646 occurrences; 778 with images. By dataset: Naturalis Chelicerata (slides) 341, **iNat 249**, iBOL 94, Illinois NHS 49. By basis: 394 preserved specimen, 290 human observation, 94 material sample. Non-iNat human observations: Observation.org 22, NABU naturgucker 3. 2026-11-10 | Dataset licences: Naturalis CC0, iNat CC BY-NC, Observation.org CC BY-NC, iBOL CC BY. Per-image licence varies | Mostly lab: slides and barcode specimens. Field photos ≈ iNat | `q=Fragaria`: 24 images, all Naturalis microscope slides | **Most GBIF images are not from iNat, but the non-iNat ones are specimens, not field photos.** *T. cinnabarinus*: 56 images (48 Naturalis, 8 iNat). *T. turkestani*: 33 (all Naturalis). *E. lewisi*: 11 (8 Naturalis, 3 iBOL). |
| Bugwood / InsectImages, *T. urticae* (subject 2519) | `api.bugwoodcloud.org/v2/image?subject=2519` · `www.insectimages.org/browse/subject/2519` | 86 images: 60 Field (41 CC BY, 19 CC BY-NC), 20 Laboratory, 6 other. 2026-11-10 | Per image: CC BY 3.0 US (yes*) or CC BY-NC 3.0 US (no) | Mostly field | Field hosts: cucumber 18, bean 10, hemp 8, hops 7, peanut 7, corn 7, strawberry 7 (genus level) | *See the Bugwood caveat below. |
| Bugwood, strawberry host | `api.bugwoodcloud.org/v2/image?subject=496&host=13415` (Tetranychidae on *Fragaria*) | **7 images**: *T. urticae* 4 and *T. turkestani* 3. 2026-11-10 | 5629368, 5629370, 5629372 (W. Cranshaw, CSU, 2024, "Indicator(s)"): **CC BY**. 5639710 (G. Holmes, Cal Poly, 2026, "Inspection"): CC BY-NC. 5384492–94 (N. Hummel, LSU, 2008, damage/infestation, *T. turkestani*): CC BY-NC | All "Field" | **Yes** | Best public strawberry-field spider-mite photos found, but very few |
| Bugwood, genus *Tetranychus* (subject 16978, incl. species) | `api.bugwoodcloud.org/v2/image?subject=16978` | 186 images: 129 Field (**84 CC BY**, 45 CC BY-NC), 50 Laboratory. 2026-11-10 | Mixed (see left) | Mostly field | 7 on strawberry (above) | Includes 17 gorse spider mite photos (not a strawberry pest). *E. lewisi* (subject 10143): 5 images, none on strawberry. |
| UC IPM, strawberry spider mites | https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/ · https://ipm.ucanr.edu/PMG/C734/m734lpinvert.html | About 10 linked photo pages on the guideline page (some are natural enemies); 8 images on the planting ID page. 2026-11-10 | © UC Regents. https://ipm.ucanr.edu/GENERAL/copyright.html prohibits use "in software, photo sets, or other electronic media" without written consent, and any commercial promotion. **No** | Field | Yes | Good reference for the target look (stippling, bronzing, leaf underside). Not trainable without written permission. |
| EPPO Global Database | https://gd.eppo.int/taxon/TETRUR/photos | 12 photos ("Courtesy" credits). 2026-11-10 | "Can only be used for educational purposes"; publication needs photographer permission. **No** | Mixed (damage, adult, egg) | No strawberry captions found | Reference only |
| NC State Extension | https://content.ces.ncsu.edu/twospotted-spider-mite-3 | 6 content images. 2026-11-10 | No licence stated (credits "Photo by …"). Unknown, treat as no | Field and macro | Text covers strawberry; photos include marigold | Reference only |
| Univ. of Maryland Extension | https://extension.umd.edu/resource/two-spotted-spider-mites-and-cyclamen-mites-found-strawberries | 4 images (Jerry_mite_1–3 …). 2026-11-10 | No licence stated; some credited to UC IPM / OMAFRA. Unknown, treat as no | Field (high tunnels) | Yes | Reference only |
| Dataset: Gent lab / OSU TSSM life stages (PLOS One 2025) | https://pmc.ncbi.nlm.nih.gov/articles/PMC12747362 · https://zenodo.org/records/16945379 · Roboflow `universe.roboflow.com/gent-lab/tssm-detection-v2` | >1,500 annotated images, about 32,000 boxes, 5 classes (adult female/male, dead, immature, egg), 10 hosts incl. strawberry. The Zenodo test set is one 4.0 GB zip. 2026-11-10 | Article CC0; Zenodo test set **CC BY 4.0** (yes); Roboflow terms not verified | **Lab**: robot microscope z-stacks of leaves or leaf discs, mostly hop and bean | Partly | Already "Not used" in DEPENDENCIES. Boxes on single mites at 1.2 µm/pixel, unlike grower photos. |
| Dataset: Zhou et al. 2023, UF (Smart Agric. Technol. 4:100229) | https://doi.org/10.1016/j.atech.2023.100229 | 3,013 smartphone images with a 25× macro lens (TSSM and predatory mites, 3 seasons, field and lab). Figures come from search snippets; the publisher page returned 403, **not verified** | Unknown | Field and lab | Yes | No public data link found. DEPENDENCIES lists it as non-public (contacting authors would be outward-facing). |
| Dataset: Lee et al. 2022, KAIST/Sherpa (Front. Plant Sci. 13:991134) | https://pmc.ncbi.nlm.nih.gov/articles/PMC9597313/ | 13,393 images from a rail camera over strawberry beds; **12,081 spider-mite (leaf-symptom) boxes**. 2026-11-10 | Article CC BY. Data "will be made available by the authors": on request, licence unknown | Greenhouse / production beds, top-down | Yes | Closest public match to field spider-mite damage, but on request only (outward-facing) |
| Dataset: PlantVillage | https://github.com/spMohanty/PlantVillage-Dataset · HF card `mohanty/PlantVillage` | `Tomato___Spider_mites Two-spotted_spider_mite`: 1,676 images. Strawberry classes: Leaf_scorch 1,109 and healthy 456 only. 2026-11-10 | CC BY-SA 3.0 (HF card): commercial yes, share-alike | **Lab** (detached leaves, uniform background) | No (tomato) | No pest classes other than tomato spider-mite damage |
| Dataset: IP102 | https://github.com/xpwu95/IP102 (classes.txt) | Classes 22 "red spider", 33 "longlegged spider mite", 64 *Polyphagotarsonemus latus*. Per-class counts unknown (not in repo or paper text) | "Free for academic usage"; other uses: contact author. **No** | Web-scraped (search engines) | No | Already "Not used" |
| Dataset: Kaggle "Pest Dataset V2" | https://www.kaggle.com/datasets/ibrahimagabardiop/pestaidatasetv2 | 16 classes incl. "Red Spider Mite" and "Mites"; 2.0 GB; counts per class unknown. 2026-11-10 | Declared CC0, but rebuilt from other Kaggle sets with augmentation: provenance unclear | Unknown / mixed | Unknown | Not recommended: licence laundering risk, duplicates |
| Dataset: Kaggle "Tomato Spider Mites Dataset" | https://www.kaggle.com/datasets/mohammeda5/tomato-spider-mites-dataset | 8 MB; count unknown. 2026-11-10 | Declared Apache 2.0 | Unknown | No (tomato) | Low value |

**Bugwood caveat.** https://www.insectimages.org/about/image-usage was opened 2026-11-10. Site-wide: 114,960 images are CC BY 3.0 US and 212,341 are CC BY-NC 3.0 US. The same page also says "If you plan to use the images commercially, you must request permission … The photographer decides." Downloads go through a free account and a request form. Treat even CC BY Bugwood images as "ask the photographer" before commercial training.

## 2. Lygus bugs (`strawberry_lygus_damage`: *L. hesperus*, *L. elisus*, *Lygus* spp., nymphs)

| Source | Link | Approx. count (with query/date) | Licence (commercial yes/no) | Field vs lab | Strawberry host? | Notes |
|---|---|---|---|---|---|---|
| iNaturalist, species | `api.inaturalist.org/v1/observations?taxon_id=243755&quality_grade=research&per_page=0` (*L. hesperus*); 243754 (*L. elisus*) | *L. hesperus*: 35 RG (223 all). *L. elisus*: 43 RG (157 all). 2026-11-10 | *L. hesperus* 6 CC0/CC-BY, 20 CC-BY-NC. *L. elisus* 10 / 30 | Field | Mostly weeds or wild plants | Small, because most *Lygus* stay at genus level |
| iNaturalist, genus *Lygus* | `...?taxon_id=61886&quality_grade=research&per_page=0` | 12,385 RG (81,075 all). Nymphs (`term_id=1&term_value_id=5`): 158 RG (3,586 all). 2026-11-10 | 1,695 CC0/CC-BY (yes), 7,868 CC-BY-NC (no) | Field | Mostly not strawberry | Manifest already holds 863 lygus photos (843 obs) |
| iNaturalist, host fields | `...?taxon_id=61886&field:Host%20Plant%20ID=` (and the other fields) | With field: Host Plant ID 152, Host plant 45, Host 6, Insect Host Plant 1, Herbivore of 1. With a *Fragaria* value: **0**. 2026-11-10 | – | – | No | Host filter gives nothing for lygus |
| iNaturalist, text "strawberry" | `...?taxon_id=61886&q=strawberry&search_on=description` | 24 obs, all needs-ID; 17 already in the manifest. Of the 7 others, 6 are all-rights-reserved; 362844755 is CC-BY-NC. 2026-11-10 | 16 CC-BY-NC, 2 CC-BY, 6 none | Field | Mentions strawberry | Needs-ID only, so train-only under the D6 rule; practically exhausted |
| GBIF, *Lygus* | `api.gbif.org/v1/occurrence/search?taxonKey=2010563&mediaType=StillImage&limit=0&facet=datasetKey` | 92,274 occurrences; 20,754 with images. Top datasets: **iNat 9,705**, **Observation.org 6,126**, NABU naturgucker 1,687, iBOL 1,074, Norwegian Species Observation Service 806. Human observations: 18,869. `q=strawberry`: 2 images. 2026-11-10 | Dataset licences: iNat CC BY-NC, Observation.org CC BY-NC, naturgucker CC BY, Norwegian CC BY. Per-image varies | Mostly field | Not filterable | **Observation.org is the largest non-iNat field-photo pool.** Its photographers do not overlap with iNat, which reduces near-duplicates. [INFERENCE] Mostly European *Lygus* species, not *L. hesperus*. |
| GBIF, *L. hesperus* / *L. elisus* | `...?taxonKey=5152824&mediaType=StillImage...` / `taxonKey=5152834` | *L. hesperus*: 122 images (92 Univ. Arizona Insect Collection specimens, 28 iNat). *L. elisus*: 54 images (40 iNat, 13 Univ. Hawaii museum). 2026-11-10 | Specimen datasets CC0 / CC BY-NC | Mostly specimens | No | Little field value beyond iNat |
| Bugwood, *Lygus* (subject 17683, incl. species) | `api.bugwoodcloud.org/v2/image?subject=17683` | 78 images: 65 Field (**46 CC BY**, 19 CC BY-NC), 8 Laboratory. *L. hesperus* (8023): 4 field (3 CC BY). *L. elisus* (8022): 5 field (5 CC BY). 2026-11-10 | Per image (Bugwood caveat applies) | Field | Field hosts: cotton 18, bean 5, sunflower 4, broccoli 3, strawberry 1 | Strawberry-host image 5639711 (*L. hesperus*, G. Holmes, 2026) is tagged "Equipment" and is CC BY-NC: probably a bug-vac, not a bug |
| UC IPM, strawberry lygus | https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/ | About 8 linked photo pages (adult, nymph, fruit damage I-HM-LHES-CD.090, monitoring). 2026-11-10 | © UC Regents. **No** (see copyright page) | Field | Yes | Best reference for "catfaced" fruit damage |
| NC State Extension | https://content.ces.ncsu.edu/tarnished-plant-bug-in-strawberries | 7 images. 2026-11-10 | No licence stated. Unknown, treat as no | Field | Yes (*L. lineolaris*, eastern US) | Reference only |
| Cornell IPM factsheet | https://cals.cornell.edu/integrated-pest-management/outreach-education/fact-sheets/tarnished-plant-bug-lygus-lineolaris-fruit-fact-sheet | 14 images ("Photo: NYSAES"). 2026-11-10 | Not stated. Unknown, treat as no | Field | No (tree fruit) | Low value |
| EPPO | `gd.eppo.int/taxon/LYGUHE/photos`, `LYGUEL` | Pages returned 404; no EPPO Lygus photo page found | – | – | – | Not verified |
| Dataset: IP102 | https://github.com/xpwu95/IP102 | Classes 47 "alfalfa plant bug", 48 "tarnished plant bug", 58 *Apolygus lucorum*, 71 Miridae. Counts unknown | Academic only. **No** | Web-scraped | No | Already "Not used" |
| Kaggle search | `www.kaggle.com/api/v1/datasets/list?search=lygus` | 0 results ("tarnished plant bug": 1 unrelated multi-crop set). 2026-11-10 | – | – | – | No public lygus dataset found |

## 3. Aphids on strawberry (*Chaetosiphon fragaefolii*, *Aphis gossypii*, *Macrosiphum euphorbiae*, *Myzus persicae*)

| Source | Link | Approx. count (with query/date) | Licence (commercial yes/no) | Field vs lab | Strawberry host? | Notes |
|---|---|---|---|---|---|---|
| iNaturalist, species | `api.inaturalist.org/v1/observations?taxon_id=<id>&quality_grade=research&per_page=0`: 407903, 309466, 53859, 243745 | *C. fragaefolii*: 0 RG (9 all). *A. gossypii*: 348 RG (3,803). *M. euphorbiae*: 318 RG (4,927). *M. persicae*: 76 RG (1,202). Aphididae: 113,258 RG. 2026-11-10 | CC0/CC-BY vs CC-BY-NC: *A. gossypii* 105/182, *M. euphorbiae* 55/191, *M. persicae* 27/33, Aphididae 15,885 CC0/CC-BY | Field | Mostly not strawberry | Manifest: 1,139 photos / 720 obs |
| iNaturalist, host fields | `...&field:Host%20Plant%20ID=` etc. | With field: *A. gossypii* 59/63/48 (Host Plant ID / Host plant / Host); *M. euphorbiae* 25/16/9; *M. persicae* 19/12/6. With *Fragaria*: **1**, *A. gossypii* obs 341802268 (needs-ID, CC0, Kaohsiung TW, not in manifest). 2026-11-10 | CC0 (yes) | Field | Yes (1) | – |
| iNaturalist, text "strawberry" | `...?taxon_id=52381&q=strawberry&search_on=description` | 80 obs (6 RG, 73 needs-ID, 1 casual); 58 already in manifest. Of the 22 others, most are all-rights-reserved or CC-BY-NC needs-ID. 2026-11-10 | 47 CC-BY-NC, 10 CC-BY, 7 CC0, 16 none | Field | Mentions strawberry | Mostly exhausted |
| GBIF | `api.gbif.org/v1/occurrence/search?taxonKey=<key>&mediaType=StillImage&limit=0&facet=datasetKey`: 2076486, 9083295, 2077747, 2076179 | Images: *C. fragaefolii* 508 (481 NHM London, 4 Observation.org). *A. gossypii* 6,413 (5,534 NHM, 293 iNat, 153 Obs.org). *M. euphorbiae* 4,549 (4,091 NHM, 249 iNat, 87 Obs.org). *M. persicae* 9,016 (7,862 NHM, 675 iBOL, 98 Obs.org, 62 iNat). 2026-11-10 | NHM CC0; iNat / Obs.org CC BY-NC | **Mostly lab** (NHM slide specimens) | `q=strawberry` on *C. fragaefolii*: 5 (4 Obs.org, 1 Naturalis) | Big image counts, but slides |
| Bugwood | `api.bugwoodcloud.org/v2/image?subject=8137` / `2459` / `2589` / `8167` | *C. fragaefolii* 11 (4 lab CC BY, 7 museum CC BY-NC). *A. gossypii* 51 (16 field). *M. persicae* 168 (63 field, 61 of them CC BY). *M. euphorbiae* 34 (4 field). Strawberry host: 0 for all four. 2026-11-10 | Per image | Mixed | No | – |
| UC IPM, strawberry aphids | https://ipm.ucanr.edu/agriculture/strawberry/aphids/ | About 8 linked photo pages (incl. *C. fragaefolii* adult, colony, damage). 2026-11-10 | © UC Regents. **No** | Field | Yes | Reference only |
| EPPO | https://gd.eppo.int/taxon/CHTSFR/photos | 2 photos, captioned "aphids on strawberry" (credit M. Echarhbili). 2026-11-10 | Educational only. **No** | Field | Yes | Reference only |
| Dataset: AphidCV (UPF / Embrapa) | https://zenodo.org/records/20138625 | 75,780 images, YOLO, 4 classes (winged, wingless, false, nymph), 6 cereal/brassica species incl. *M. persicae* 9,840. Zenodo API lists no files. 2026-11-10 | CC BY 4.0 (yes) | Not stated (unknown) | No | Availability not verified (no files listed) |
| Dataset: Kaggle "Aphid_Dataset" | https://www.kaggle.com/datasets/alielhenidy/aphid-dataset | 198 images, 980 boxes (G1200 digital microscope, eggplant leaves). 2026-11-10 | Declared CC0 | **Lab** (microscope) | No | Low value |
| Dataset: IP102 | https://github.com/xpwu95/IP102 | Classes 25 "aphids", 28 English grain aphid, 30 bird cherry-oat aphid, 53, 90–92 (citrus aphids). Counts unknown | Academic only. **No** | Web-scraped | No | – |

## 4. Thrips (*Frankliniella occidentalis*)

| Source | Link | Approx. count (with query/date) | Licence (commercial yes/no) | Field vs lab | Strawberry host? | Notes |
|---|---|---|---|---|---|---|
| iNaturalist | `api.inaturalist.org/v1/observations?taxon_id=243760&quality_grade=research&per_page=0` | *F. occidentalis*: 30 RG (144 all). *Frankliniella*: 56 RG. Thripidae: 1,056 RG. 2026-11-10 | *F. occidentalis* 5 CC0/CC-BY, 20 CC-BY-NC. *Frankliniella* 20 CC0/CC-BY. Thripidae 394 CC0/CC-BY | Field macro | Mostly not | Manifest: 718 photos / 350 obs |
| iNaturalist, host fields / text | `...&field:Host%20plant=`; `taxon_id=83443&q=strawberry&search_on=description` | Host fields: 1 / 1 / 2 observations, 0 *Fragaria*. Text: 7 Thripidae obs, all needs-ID, all 7 already in manifest. 2026-11-10 | – | Field | – | Exhausted |
| GBIF | `api.gbif.org/v1/occurrence/search?taxonKey=8351995&mediaType=StillImage&limit=0&facet=datasetKey` | 9,104 occurrences; 1,752 images: iBOL 1,141, NHM 333, Illinois NHS 182, BYU 58. Human observations 30 (iNat 27). 2026-11-10 | Mostly CC BY / CC0 specimen datasets | **Lab** (specimens) | `q=strawberry`: 1 (iBOL) | Not field |
| Bugwood | `api.bugwoodcloud.org/v2/image?subject=2528` | 40 images: 23 Field (11 CC BY, 12 CC BY-NC), 13 Laboratory. Strawberry host: 0 (1 Thripidae image on strawberry). 2026-11-10 | Per image | Mixed | No | – |
| UC IPM, strawberry WFT | https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/ | About 4 linked photo pages. 2026-11-10 | © UC Regents. **No** | Field | Yes | Reference only |
| EPPO | https://gd.eppo.int/taxon/FRANOC/photos | 15 photos. 2026-11-10 | Educational only. **No** | Mixed | No strawberry captions found | Reference only |
| Dataset: Monash WFT vs plague thrips | https://bridges.monash.edu/articles/dataset/Image_dataset_of_two_morphologically_close_microscopic_insect_pest_species_Western_Flower_Thrips_and_Plague_Thrips/21547650/3 (DOI 10.26180/21547650.v3) · COCO-polygon version https://zenodo.org/records/13919602 | 536 images (Zenodo version: 550 annotated images in Petri dishes). 680 MB (Monash), 110 MB (Zenodo). 2026-11-10 | **CC BY 4.0** (yes) | **Lab** (DinoLite microscope) | Collected on a strawberry farm (flowers and sticky traps, Boneo, Australia) | Species-level crops, not grower photos |
| Dataset: Yellow sticky trap (Iowa State) | https://zenodo.org/records/12747496 | images.zip 316 MB, labels 0.6 MB; no description, classes unknown. 2026-11-10 | CC BY 4.0 (yes) | Trap | No | Classes not verified |
| Dataset: IP102 | https://github.com/xpwu95/IP102 | Classes 13, 34, 54, 55 "Thrips", 93 *Scirtothrips dorsalis*. Counts unknown | Academic only. **No** | Web-scraped | No | – |

## 5. Cyclamen mite (*Phytonemus pallidus*), in scope but too few photos for a class

| Source | Link | Approx. count (with query/date) | Licence (commercial yes/no) | Field vs lab | Strawberry host? | Notes |
|---|---|---|---|---|---|---|
| iNaturalist | `api.inaturalist.org/v1/observations?taxon_id=395197&quality_grade=research&per_page=0` | *P. pallidus*: 0 RG (3 all; 1 with a host field, not *Fragaria*). *P. latus*: 21 RG (34 all; 13 CC0/CC-BY). 2026-11-10 | – | Field | – | Manifest: 40 photos / 19 obs |
| GBIF | `api.gbif.org/v1/occurrence/search?taxonKey=2131862&mediaType=StillImage&limit=0` | 105 occurrences; 34 images (17 Naturalis slides, 16 Illinois NHS, 1 iNat). 2026-11-10 | CC0 / CC BY | Lab | – | – |
| Bugwood | `api.bugwoodcloud.org/v2/image/5027022` | 1 image: field, **strawberry**, "Damage", J. Fetzer. 2026-11-10 | CC BY (yes*) | Field | Yes | Only one |
| UC IPM / UMD | https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/ · UMD page in §1 | UC IPM: about 2 linked photo pages. 2026-11-10 | No | Field | Yes | Growers see the damage (stunted, crinkled leaves), not the mite |

## Other sources checked, not useful for these pests

| Source | Link | Finding (2026-11-10) |
|---|---|---|
| YOLOv8n-DSLW greenhouse set (Sensors 2026) | https://pmc.ncbi.nlm.nih.gov/articles/PMC13469153/ · https://github.com/dataset-review-2026/strawberry-dataset | 3,000 greenhouse images, 7 **disease** classes, no pests; no licence in the repo |
| SmartBerry (Nigeria) | https://zenodo.org/records/22056372 | CC BY 4.0, 9 classes: healthy, disease and stress; no pest classes |
| Zhao et al. 2025, Agronomy 15:2252 | https://doi.org/10.3390/agronomy15102252 | Strawberry pests (aphids, thrips, whiteflies, armyworms, spider mites). The abstract (Crossref) says "field photography, open-source sharing, and web scraping". The figure of 600 images (350 field) comes from a search snippet; the MDPI page returned 403. Data availability **not verified** |
| Hugging Face Hub | `huggingface.co/api/datasets?search=spider mite` (also "strawberry pest", "Tetranychus", "thrips", "lygus", "aphid") | Only 1 hit, a ControlNet-derived tomato spider-mite set; nothing relevant |
| Kaggle search | `www.kaggle.com/api/v1/datasets/list?search=…` | "Tetranychus": 0 hits; "lygus": 0; "strawberry insect": 0; "two spotted spider mite": tomato-leaf disease sets only |
| Roboflow Universe | `universe.roboflow.com/gent-lab/tssm-detection-v2`, `universe.roboflow.com/search?q=…` | HTTP 403 to the reader and to plain HTTP; the headless browser was unavailable. **Not verified** |

## Recommendation

1. **Ask JH and growers for field photos. This is the only real fix.** Public strawberry-field spider-mite photos total fewer than 10 usable images: 7 on Bugwood (3 CC BY), 1 iNat needs-ID host-field observation, and a handful of extension photos that cannot be used for training. Lygus damage on strawberry has 0 openly licensed field photos. Ask for photos grouped by farm, plot and date: leaf underside with mites, whole-leaf stippling or bronzing, and webbing for spider mite; catfaced fruit plus nymphs on flowers for lygus. Record the group so splits stay group-aware.
2. **Bugwood strawberry-host and field subset, after owner approval.** The 7 Tetranychidae images on strawberry, plus about 84 CC BY field photos of *Tetranychus* on other crops (stippling and webbing look). This is the most field-like openly licensed source after iNat. Use the strawberry 7 for `test_context`, not training. Bugwood requires an account, a request form and attribution, and it routes commercial use to the photographer even for CC BY images, so record it as research-only until each photographer agrees.
3. **Observation.org via GBIF as a second citizen-science pool.** 22 *T. urticae* images and 6,126 *Lygus* images. Different photographers from iNat means fewer near-duplicates. Caveats: CC BY-NC at dataset level (per-image licence varies), so not for commercial training; no host filter; probably mostly European *Lygus* species [INFERENCE].
4. **Do not expect more from iNat strawberry filters.** Host-plant fields give 1 spider-mite and 0 lygus observations on *Fragaria*. The description search is mostly already in the manifest (spider mite 10 of 12, lygus 17 of 24, aphids 58 of 80, thrips 7 of 7). Most of the remainder is all-rights-reserved. The two CC0 needs-ID Kaohsiung observations (341802248 spider mite, 341802268 *A. gossypii*) are the only new strawberry-host candidates: train-only, or `test_context` after visual review.
5. **Lab and microscope datasets do not fix field recall.** These are the OSU TSSM set (CC BY 4.0 on Zenodo), the Monash thrips set and PlantVillage tomato spider mite. The KAIST strawberry-bed set (12,081 spider-mite boxes) and the UF smartphone set are the closest in-domain public work, but both are available only on request, which means contacting authors (outward-facing; owner decides).

**Caveats**
- **Near-duplicates.** Bugwood, UC IPM, EPPO and extension sites reuse the same photographers. The Afzaal set (D3) was itself collected from Bugwood and extension sites. Run dHash and sha256 against `data/manifest.csv` before using anything new.
- **Licences.** CC BY-NC, all-rights-reserved, "educational only" (EPPO) and UC IPM © are not for commercial training. Bugwood CC BY still needs the photographer's agreement for commercial use.
- **Splits.** Keep them group-aware: by photographer or observer and date for public photos, by farm, plot and date for JH photos. Never put needs-ID observations in val or test (D6 rule).
- **Approval.** Every download in recommendations 1–5 needs explicit owner approval and a D-number in `DEPENDENCIES.md`.

## Verification

**Opened OK (2026-11-10)**
- api.inaturalist.org: `/v1/taxa`, `/v1/observations` (counts, host fields, text search, licences), `/v1/observation_fields/autocomplete`, `/v1/projects`.
- api.gbif.org: `/v1/species/match`, `/v1/occurrence/search`, `/v1/dataset/<key>`.
- api.bugwoodcloud.org: `/v2/image`, `/v2/image/<num>`, `/v2/image/filter`, `/v2/subject/2519`.
- insectimages.org: `/about/image-usage` (raw HTML), `/browse/image/5361242`, `/browse/subject/2519` (page shell only; data via API).
- ipm.ucanr.edu: strawberry pages `spider-mites`, `lygus-bug`, `aphids`, `western-flower-thrips`, `cyclamen-mite`; `PMG/C734/m734lpinvert.html`; `GENERAL/copyright.html`.
- gd.eppo.int: `TETRUR`, `FRANOC`, `CHTSFR` photo pages.
- content.ces.ncsu.edu: `twospotted-spider-mite-3`, `tarnished-plant-bug-in-strawberries`.
- extension.umd.edu: TSSM and cyclamen strawberry page.
- cals.cornell.edu: TPB factsheet.
- agsci.colostate.edu: TSSM page (opened, no images found).
- Papers: PMC12747362, PMC9597313, PMC13469153; Crossref records for 10.1016/j.atech.2023.100229 and 10.3390/agronomy15102252; IP102 CVPR paper PDF.
- GitHub: xpwu95/IP102 (README, classes.txt), spMohanty/PlantVillage-Dataset (API listing, README, CITATION.cff), dataset-review-2026/strawberry-dataset.
- Zenodo API: 16945379, 22056372, 20138625, 12747496, 13919602, 6477062.
- DataCite: 10.26180/21547650.v3.
- Kaggle API: dataset list and view (pestaidatasetv2, tomato-spider-mites-dataset, aphid-dataset).
- Hugging Face API: `mohanty/PlantVillage` and dataset search.

**Not verified (could not open)**
- universe.roboflow.com: all pages (HTTP 403).
- ScienceDirect S277237552300059X and SSRN 4374374 (HTTP 403). Only Crossref metadata was read; the 3,013-image figure comes from search snippets.
- mdpi.com Agronomy 15/10/2252 full text (403). The 600 / 350 figures come from search snippets.
- extension.umn.edu spider mites (403).
- umass.edu strawberry TPB (403).
- extension.oregonstate.edu search (403).
- UF IFAS EDIS IN1445 (redirect loop and timeout).
- insectimages.org `/about/contribute` and invasive.org `/about/image-usage` (opened, but the body was not rendered; the licence was read from the insectimages raw page instead).
- EPPO Lygus photo pages (`LYGUHE`, `LYGUEL`: 404).
- Kaggle web pages (client-rendered; metadata was read via the Kaggle API instead).
