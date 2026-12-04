# Retrieval evaluation

Model `BAAI/bge-base-en-v1.5`, mode `hybrid` + reranker `BAAI/bge-reranker-base`, queries `eval/queries_heldout2.yaml` (24), evaluated 2026-10-24T12:43:33+00:00.

| metric | value |
|---|---|
| pest_hit@1 | 0.792 |
| pest_hit@5 | 0.958 |
| pest_mrr | 0.875 |
| category_hit@5 | None |

21-pest scope view (24 queries with an in-scope pest; off-list groups don't count): hit@1 0.792, hit@5 0.958, MRR 0.875. Off-list queries: 0.

## Per query

### ✅ what do I do about aphids on my strawberry leaves
expected pest: ['aphids'] (rank 1), category: None (rank None)

1. `0.8296` **aphids** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/aphids/
2. `0.7798` **aphids** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/aphids/
3. `None` **aphids** / overview — Pest Notes: Introduction — https://ipm.ucanr.edu/home-and-landscape/aphids/

### ✅ armyworms are chewing holes in my strawberry leaves, how do I stop them
expected pest: ['armyworms'] (rank 2), category: None (rank None)

1. `0.674` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
2. `0.7142` **armyworms** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/
3. `0.6746` **cutworms** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/

### ✅ how do cyclamen mites damage strawberry plants
expected pest: ['cyclamen_and_broad_mites'] (rank 1), category: None (rank None)

1. `0.8782` **cyclamen_and_broad_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/
2. `0.809` **cyclamen_and_broad_mites** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/
3. `0.7962` **cyclamen_and_broad_mites** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/

### ✅ is there a way to keep corn earworm out of strawberry fruit
expected pest: ['corn_earworm'] (rank 1), category: None (rank None)

1. `0.7761` **corn_earworm** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
2. `0.7987` **corn_earworm** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
3. `0.7957` **corn_earworm** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/

### ✅ cutworms are cutting off my young strawberry plants at night
expected pest: ['cutworms'] (rank 1), category: None (rank None)

1. `0.7508` **cutworms** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/
2. `0.715` **cutworms** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/
3. `0.6319` **cutworms** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/cutworms/

### ✅ how can I trap earwigs in a strawberry bed
expected pest: ['earwigs'] (rank 1), category: None (rank None)

1. `0.7848` **earwigs** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/
2. `0.7549` **earwigs** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/earwigs/
3. `0.7093` **earwigs** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/earwigs/

### ✅ what are garden symphylans and how do I get rid of them
expected pest: ['garden_symphylans'] (rank 1), category: None (rank None)

1. `0.6954` **garden_symphylans** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/garden-symphylans/
2. `0.6978` **garden_symphylans** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/garden-symphylans/
3. `0.6919` **garden_symphylans** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/garden-symphylans/

### ✅ hoplia beetles feeding on strawberry flowers
expected pest: ['root_weevils_and_beetles'] (rank 1), category: None (rank None)

1. `0.7823` **root_weevils_and_beetles** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.8215` **root_weevils_and_beetles** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/hoplia-beetle/
3. `0.7769` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ when should I worry about loopers in strawberries
expected pest: ['loopers'] (rank 1), category: None (rank None)

1. `0.7665` **loopers** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/
2. `0.7694` **loopers** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/
3. `0.6924` **loopers** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/

### ✅ which insecticides work against lygus bugs
expected pest: ['lygus_bugs'] (rank 1), category: None (rank None)

1. `0.7743` **lygus_bugs** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.7458` **lygus_bugs** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.7396` **lygus_bugs** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ can nematodes be controlled without fumigation
expected pest: ['nematodes'] (rank 1), category: None (rank None)

1. `0.7355` **nematodes** / management — Management Techniques — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/
2. `0.7011` **nematodes** / chemical_control — Management Techniques > Fumigation — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/
3. `0.6848` **nematodes** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/

### ✅ sowbugs are eating ripe strawberries touching the soil
expected pest: ['pillbugs_and_sowbugs'] (rank 2), category: None (rank None)

1. `0.6503` **snails_and_slugs** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/slugs/
2. `0.6646` **pillbugs_and_sowbugs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/
3. `0.648` **pillbugs_and_sowbugs** / overview —  — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/

### ✅ copper barriers against snails around strawberry planters
expected pest: ['snails_and_slugs'] (rank 2), category: None (rank None)

1. `0.6318` **general** / overview — Bed Preparation — https://ipm.ucanr.edu/home-and-landscape/cultural-tips-for-growing-strawberry/
2. `0.7547` **snails_and_slugs** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/
3. `0.7253` **snails_and_slugs** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/

### ✅ how many spider mites per leaflet before I release predators
expected pest: ['spider_mites'] (rank 1), category: None (rank None)

1. `0.6471` **spider_mites** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/
2. `0.6404` **spider_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/
3. `0.743` **spider_mites** / biological_control — Management > Biological Control > Predatory Mite Releases — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/

### ❌ should I spray spittlebugs on my strawberries
expected pest: ['spittlebugs'] (rank None), category: None (rank None)

1. `0.6876` **lygus_bugs** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.6619` **lygus_bugs** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.6528` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ how do I trap spotted-wing drosophila flies
expected pest: ['spotted_wing_drosophila'] (rank 1), category: None (rank None)

1. `0.8259` **spotted_wing_drosophila** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/
2. `0.79` **spotted_wing_drosophila** / monitoring — Management > Monitoring for SWD — https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/
3. `0.7385` **spotted_wing_drosophila** / management — Management — https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/

### ✅ strawberry crown moth larvae inside the crown, what can I do
expected pest: ['strawberry_crown_moth'] (rank 1), category: None (rank None)

1. `0.757` **strawberry_crown_moth** / life_cycle — Life Cycle — https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/
2. `0.7558` **strawberry_crown_moth** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/
3. `0.678` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ✅ how do I control leafrollers webbing leaves together
expected pest: ['leafrollers'] (rank 1), category: None (rank None)

1. `0.6723` **leafrollers** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
2. `0.6091` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.6618` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/

### ✅ thrips damage on strawberry flowers and fruit
expected pest: ['thrips'] (rank 1), category: None (rank None)

1. `0.7785` **thrips** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
2. `0.7786` **thrips** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
3. `0.7592` **thrips** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/thrips/

### ✅ root weevil larvae in the roots of strawberry plants
expected pest: ['root_weevils_and_beetles'] (rank 1), category: None (rank None)

1. `0.8148` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.7869` **root_weevils_and_beetles** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.7896` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ wireworms in the soil before planting strawberries
expected pest: ['wireworms'] (rank 2), category: None (rank None)

1. `0.6522` **armyworms** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/
2. `0.7096` **wireworms** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/wireworms/
3. `0.6329` **general** / overview — Bed Preparation — https://ipm.ucanr.edu/home-and-landscape/cultural-tips-for-growing-strawberry/

### ✅ leaves curled and covered in a clear sticky substance
expected pest: ['aphids'] (rank 1), category: None (rank None)

1. `0.576` **aphids** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/aphids/
2. `None` **earwigs** / cultural_control — Management > Sanitation and Other Controls — https://ipm.ucanr.edu/home-and-landscape/earwigs/
3. `0.5244` **nematodes** / damage — Symptoms and Signs > Foliar Nematode — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/

### ✅ frothy white foam on strawberry stems
expected pest: ['spittlebugs'] (rank 1), category: None (rank None)

1. `None` **spittlebugs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/spittlebugs/
2. `None` **nematodes** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/
3. `None` **spittlebugs** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/spittlebugs/

### ✅ silvery slime trails on the fruit in the morning
expected pest: ['snails_and_slugs'] (rank 1), category: None (rank None)

1. `0.5437` **snails_and_slugs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/slugs/
2. `None` **snails_and_slugs** / identification — Identification and Biology — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/
3. `None` **snails_and_slugs** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/
