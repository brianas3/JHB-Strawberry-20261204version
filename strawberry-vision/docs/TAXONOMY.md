# Class taxonomy and labeling rules

**Status: PROPOSED, not approved by JH Biotech.** The classes come from UC IPM's strawberry "Pests and Disorders → Invertebrates" pages, as stored in the RAG block, and from the iNaturalist species those pages name. Nothing here has been confirmed by a JH agronomist. Decisions that need one are listed at the end.

## What a prediction claims

The model was trained on photos in which the **organism itself is visible**. Public sources have almost no expert-annotated damage photos. So a pest label means:

> "This photo most likely shows *this invertebrate* (or a member of its look-alike group)."

It does **not** mean "this damage was caused by this invertebrate". Every prediction carries `target_type` and a plain-language `note`:

| `target_type` | Meaning | Where it comes from now |
|---|---|---|
| `pest_observed` | The organism is visible; any damage in the photo is not attributed (`cause_status: not_assessed`) | All 17 pest classes (iNaturalist community IDs of the organism). The RAG block advises on 16 of them; whiteflies are out of scope |
| `healthy_unverified` | A strawberry plant with no supported pest recognised; tissue health **not** verified | `strawberry_healthy` (iNaturalist plant IDs, mostly wild *Fragaria*) |
| `non_target` | Looks like a problem outside invertebrate pests, e.g. a disease → expert | `strawberry_not_invertebrate` (Afzaal et al. disease photos). A rejection class, not a disease diagnosis: the seven diseases are never named |
| `other_observed` | An invertebrate is visible, but not one of the supported pests (often a beneficial) → don't spray on this basis | `strawberry_other_invertebrate` (D5) |
| `damage_suspected` / `damage_confirmed` | Visible damage attributed to an invertebrate, suspected or expert-confirmed | **None yet.** Reserved for JH-annotated photos |
| `healthy_verified` | Tissue checked healthy by an expert | **None yet** |
| `unknown` | Not determined | Imports without a `target_type` |

`python -m sv validate` enforces the rules:
- the target type must match the label;
- `damage_confirmed` needs `cause_status=confirmed` and `label_status=confirmed`;
- `healthy_verified` needs `label_status=confirmed`;
- crop must be `strawberry`, or `unknown` only for organism photos whose host isn't shown.

## Classes in the production model (19)

Test recall: production model `20261025-004148_bioclip2_k2_bioclip_ft_large` (BioCLIP 2, run K2), on the frozen test split of 2026-10-24 (3,226 images).

The taxonomic level is the UC IPM pest group. The training species are the ones UC IPM names for strawberry. "Extended" taxa only topped up thin classes and are flagged per image.

| Label (key in `labels.yaml`) | UC IPM group | Training taxa | Test recall | Notes |
|---|---|---|---|---|
| `strawberry_spider_mite` | Spider mites | *Tetranychus urticae*, *T. cinnabarinus*, *T. turkestani*, *Eotetranychus lewisi*; ext. *Tetranychus* | 0.98 | **JH priority** |
| `strawberry_lygus_damage` | Lygus bugs | *Lygus hesperus*, *L. elisus*; ext. *Lygus*; + 106 *Lygus* nymph photos (genus level) | 0.96 | **JH priority.** The key says "damage", but the model sees the bug; display name "Lygus bugs" |
| `strawberry_aphids` | Aphids | *Chaetosiphon fragaefolii*, *Aphis gossypii*, *Macrosiphum euphorbiae*, *Myzus persicae*; ext. Aphididae | 0.91 | Confused with whiteflies and spider mites |
| `strawberry_thrips` | Thrips | *Frankliniella occidentalis*; ext. *Frankliniella*, Thripidae | 0.95 | |
| `strawberry_whiteflies` | Whiteflies (PMG only; **not on the 21-pest list**) | *Trialeurodes vaporariorum*, *T. packardi*, *Aleyrodes spiraeoides*; ext. Aleyrodidae (production model); the data now also holds *Trialeurodes*, *Aleyrodes*, *Bemisia* and needs-ID *T. vaporariorum* (train only, D6) | 0.98 | **Out of scope (decision D1):** kept so whitefly photos are recognised and sent to an expert (`labels.yaml → out_of_scope`) instead of being called aphids or thrips. *T. vaporariorum* alone: 0.69 (25/36) with the previous model |
| `strawberry_spotted_wing_drosophila` | Spotted-wing drosophila | *Drosophila suzukii* | 0.99 | |
| `strawberry_slug_snail_damage` | Snails and slugs | *Cornu aspersum*, *Deroceras reticulatum*, *Milax gagates*, *Arion hortensis*, *Limacus flavus*, *Lehmannia*, *Theba pisana* | 0.98 | Predatory decollate snail excluded |
| `strawberry_earwig_damage` | Earwigs | *Forficula auricularia* | 0.99 | Predatory riparian earwig excluded |
| `strawberry_leafrollers` | Strawberry leafrollers | *Argyrotaenia franciscana*, *Epiphyas postvittana*, *Clepsis peritana*, *Pandemis pyrusana*; ext. Tortricidae; **larvae only** | 0.93 | Caterpillar group |
| `strawberry_armyworms` | Armyworms | *Spodoptera exigua*; ext. *Spodoptera*; larvae only | 0.99 | Caterpillar group |
| `strawberry_cutworms` | Cutworms | *Peridroma saucia*, *Agrotis ipsilon*; genera *Agrotis, Peridroma, Feltia, Euxoa, Noctua, Xestia*; larvae only | 0.96 | Caterpillar group; Noctuinae top-up removed (it contained armyworms) |
| `strawberry_corn_earworm` | Corn earworm | *Helicoverpa zea*; ext. *Helicoverpa*; larvae only | 0.96 | Caterpillar group |
| `strawberry_loopers` | Loopers | *Trichoplusia ni*; ext. Plusiinae; larvae only | 0.98 | Caterpillar group |
| `strawberry_root_weevils` | Weevils / Hoplia beetle | *Otiorhynchus sulcatus*, *O. cribricollis*, *Nemocestes incomptus*, *Pantomorus cervinus*, *Hoplia callipyge*; ext. *Otiorhynchus* | 0.95 | Adults |
| `strawberry_spittlebugs` | Spittlebugs | *Philaenus spumarius*, *Aphrophora permutata*, *Clastoptera lineatocollis*; + 200 nymph photos (in spittle) | 0.99 | Strawberry context photos 12/13 (5/13 before the nymph photos) |
| `strawberry_pillbugs_sowbugs` | Pillbugs and sowbugs | *Armadillidium vulgare*, *Porcellio laevis*, *P. scaber* | 0.97 | |
| `strawberry_healthy` | — | *Fragaria × ananassa*; ext. *Fragaria* | 0.99 | `healthy_unverified` |
| `strawberry_not_invertebrate` | — (rejection) | 7 strawberry diseases, Afzaal et al. 2021 | 1.00 | `non_target` → expert |
| `strawberry_other_invertebrate` | — (rejection, D5) | Phytoseiidae, Coccinellidae, *Orius*, *Geocoris*, *Nabis*, Chrysopidae, Syrphidae, *Apis mellifera*, *Bombus*, Formicidae, Araneae, Carabidae (≤ 100 photos each) | 0.99 | `other_observed`: not a supported pest, maybe a beneficial; don't spray on this basis |

Look-alike groups (`config.json → groups`) are reported with every prediction:
- **caterpillars:** leafrollers, armyworms, cutworms, corn earworm, loopers;
- **small sap-feeders:** aphids, whiteflies, spider mites, thrips.

At species level these are the main confusions. At group level, test accuracy is 0.96.

## In scope but not in the model

Scope = the 21 invertebrates on UC IPM's strawberry page ([`docs/GOALS.md`](../../docs/GOALS.md) at the repository root). Vinegar fly and saltmarsh caterpillar (UC IPM agricultural guidelines only) are **out of scope** (decision D2, 2026-10-24) and are not classes.

| UC IPM group | Why not a class |
|---|---|
| Broad and cyclamen mites | Only 40 usable public photos (28 for training, under the 40 minimum). The production model (2026-10-25, K2) labels 65% of them confidently: 10 as whiteflies (→ expert anyway), 10 as spider mite, 5 as aphid (see `runs/production/ood_report.md`). **Needs JH photos** |
| Nematodes, garden symphylans, wireworms, strawberry crown moth | Live in roots, soil or the crown, so a leaf or fruit photo can't show them. The RAG block answers questions about them |


## Labeling rules for JH photos (proposed)

Supply `labels.csv` with one row per photo (`python -m sv import-folder DIR --source jh`):

| Column | Rule |
|---|---|
| `file`, `label` | `label` is a key of `labels.yaml`, or mapped through `label_map.csv`. Unknown labels are skipped and reported, never guessed |
| `target_type` | `pest_observed` if the organism is visible. `damage_suspected` if only damage is visible and its cause is a judgement. `damage_confirmed` only if the cause was confirmed (organism found, lab, or agronomist inspection). `healthy_verified` only if an agronomist checked the tissue |
| `cause_status` | `confirmed` / `suspected` / `unknown` for damage; `not_assessed` for pest photos |
| `plant_part` | `leaf`, `fruit`, `flower`, `shoot`, `crown`, `root` |
| `group_id` (**required**) | Field + date, or plant ID: photos of the same plant or visit stay in one split. Instead of `group_id`, columns `field`, `plot`, `date` may be given (joined into one group); with folders, use `<label>/<group>/photo.jpg`. An import with any ungrouped photo stops before copying anything (2026-11-10, PLAN #13) |
| `verified_by` | Name or role of the person who confirmed the label |
| One photo, one primary label | If two pests are visible, use the one the photo was taken for, and write the other in `notes` (multi-label is not supported) |
| Unclear photos | Leave them out rather than guessing a label |

## Decisions that need a JH agronomist

1. **The official class list.** Keep, merge or drop classes. For example, should the five caterpillar classes become one "caterpillars" class? Add cyclamen mite, vinegar fly or saltmarsh caterpillar?
2. **Whether the product must recognise damage without the organism** (stippling, cat-facing, bronzing, foam). If yes, which damage classes, and which `cause_status` counts as enough.
3. **The cost of errors:** a wrong spray recommendation versus an expert referral. This sets τ; the trade-off table is in `runs/production/ood_report.md`.
4. **Confirmation of the assistant's visual review** of the 198 strawberry-context test photos (`data/review/context_review.csv`).
5. **The beneficial rejection class (`strawberry_other_invertebrate`, added with D5).** Which beneficials JH wants recognised, and whether harmless caterpillars should join it. Look-alike caterpillars are still labelled confidently as pests 58% of the time (2026-10-25, K2) (`ood_report.md`).
