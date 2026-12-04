# Retrieval evaluation

Model `BAAI/bge-base-en-v1.5`, 24 queries, evaluated 2026-10-23T16:07:26+00:00.

| metric | value |
|---|---|
| pest_hit@1 | 0.458 |
| pest_hit@5 | 0.75 |
| pest_mrr | 0.565 |
| category_hit@5 | 1.0 |

## Per query

### ✅ tiny red dots moving on the underside of strawberry leaves with fine silk
expected pest: ['spider_mites'] (rank 5), category: None (rank None)

1. `0.646` **leafrollers** / overview —  — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/
2. `0.6378` **leafrollers** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.6335` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ✅ bugs piercing the seeds and making lumpy misshapen berries
expected pest: ['lygus_bugs'] (rank 1), category: None (rank None)

1. `0.6488` **lygus_bugs** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.6108` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.5994` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ sticky leaves and a black sooty film on strawberry foliage
expected pest: ['aphids', 'whiteflies'] (rank 1), category: None (rank None)

1. `0.6041` **whiteflies** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
2. `0.6027` **leafrollers** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.5954` **leafrollers** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ✅ clouds of tiny white flying insects rise when I shake the plants
expected pest: ['whiteflies'] (rank 1), category: None (rank None)

1. `0.5605` **whiteflies** / identification — Description of the Pest > Greenhouse Whitefly — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
2. `0.5536` **whiteflies** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
3. `0.5415` **whiteflies** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/

### ❌ ripe berries collapse and have small white larvae inside
expected pest: ['spotted_wing_drosophila', 'vinegar_fly'] (rank None), category: None (rank None)

1. `0.6234` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.6192` **whiteflies** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
3. `0.6097` **whiteflies** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/

### ❌ holes eaten in fruit lying on the ground overnight with a shiny residue
expected pest: ['snails_and_slugs'] (rank None), category: None (rank None)

1. `0.6152` **spotted_wing_drosophila** / cultural_control — Management > Cultural Control > Sanitation — https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/
2. `0.5964` **spotted_wing_drosophila** / cultural_control — Management > Sanitation — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/
3. `0.5788` **earwigs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/earwigs/

### ✅ young leaves in the crown are crinkled and dwarfed and the plant is stunted
expected pest: ['cyclamen_and_broad_mites'] (rank 3), category: None (rank None)

1. `0.6041` **nematodes** / damage — Symptoms and Signs > Foliar Nematode — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/
2. `0.5897` **strawberry_crown_moth** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/
3. `0.5709` **cyclamen_and_broad_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/

### ✅ green caterpillars that arch their bodies in a loop when they crawl
expected pest: ['loopers'] (rank 1), category: None (rank None)

1. `0.7028` **loopers** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/loopers/
2. `0.6622` **loopers** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/
3. `0.5778` **loopers** / life_cycle — Life Cycle — https://ipm.ucanr.edu/home-and-landscape/loopers/

### ✅ caterpillars hiding inside rolled leaves tied together with webbing
expected pest: ['leafrollers'] (rank 1), category: None (rank None)

1. `0.5719` **leafrollers** / overview —  — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/
2. `0.5608` **loopers** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/loopers/
3. `0.5533` **loopers** / life_cycle — Life Cycle — https://ipm.ucanr.edu/home-and-landscape/loopers/

### ✅ fat gray caterpillars curled up in the soil that chew through stems at night
expected pest: ['cutworms'] (rank 1), category: None (rank None)

1. `0.6704` **cutworms** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/cutworms/
2. `0.6184` **root_weevils_and_beetles** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/weevils/
3. `0.6155` **saltmarsh_caterpillar** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/

### ✅ brown insects with forceps-like tails found inside the berries
expected pest: ['earwigs'] (rank 2), category: None (rank None)

1. `0.64` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.6184` **earwigs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/
3. `0.6155` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ plants wilting because legless white grubs ate the roots
expected pest: ['root_weevils_and_beetles'] (rank 2), category: None (rank None)

1. `0.6477` **aphids** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/aphids/
2. `0.628` **root_weevils_and_beetles** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.6131` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/

### ✅ slender yellowish insects in the blossoms and bronzed fruit
expected pest: ['thrips'] (rank 2), category: None (rank None)

1. `0.5978` **spotted_wing_drosophila** / overview — Pest Notes: Introduction — https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/
2. `0.5977` **thrips** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
3. `0.5933` **garden_symphylans** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/garden-symphylans/

### ✅ microscopic worms causing knots on the roots and poor growth
expected pest: ['nematodes'] (rank 1), category: None (rank None)

1. `0.68` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/
2. `0.6713` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/
3. `0.6426` **nematodes** / damage — Symptoms and Signs > Root-knot Nematodes — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/

### ✅ small white soil animals with many legs feeding on the roots
expected pest: ['garden_symphylans'] (rank 1), category: None (rank None)

1. `0.6082` **garden_symphylans** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/garden-symphylans/
2. `0.5907` **garden_symphylans** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/garden-symphylans/
3. `0.59` **nematodes** / overview — In Brief — https://ipm.ucanr.edu/home-and-landscape/nematodes/

### ✅ hairy caterpillars marching into the field from a neighbouring crop
expected pest: ['saltmarsh_caterpillar'] (rank 1), category: None (rank None)

1. `0.6647` **saltmarsh_caterpillar** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
2. `0.6053` **saltmarsh_caterpillar** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
3. `0.5929` **saltmarsh_caterpillar** / monitoring — Management > Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/

### ✅ a large caterpillar boring into the strawberry fruit
expected pest: ['corn_earworm', 'armyworms'] (rank 5), category: None (rank None)

1. `0.6476` **cutworms** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/
2. `0.6437` **saltmarsh_caterpillar** / monitoring — Management > Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
3. `0.6425` **saltmarsh_caterpillar** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/

### ❌ leaves skeletonized by groups of small caterpillars
expected pest: ['armyworms', 'loopers'] (rank None), category: None (rank None)

1. `0.6001` **saltmarsh_caterpillar** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
2. `0.597` **leafrollers** / overview —  — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/
3. `0.5906` **saltmarsh_caterpillar** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/

### ✅ using pheromone traps to follow moth flights in strawberries
expected pest: ['corn_earworm', 'leafrollers'] (rank 1), category: None (rank None)

1. `0.757` **corn_earworm** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
2. `0.6979` **leafrollers** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.6851` **spotted_wing_drosophila** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/

### ✅ shaking plants over a tray to count plant bug nymphs and decide when to spray
expected pest: ['lygus_bugs'] (rank 3), category: monitoring (rank 1)

1. `0.6442` **thrips** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
2. `0.6325` **thrips** / monitoring — Management > Monitoring — https://ipm.ucanr.edu/home-and-landscape/thrips/
3. `0.6056` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ is azadirachtin effective against thrips in strawberries
expected pest: ['thrips'] (rank 1), category: None (rank None)

1. `0.7426` **thrips** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
2. `0.7392` **aphids** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/aphids/
3. `0.7361` **whiteflies** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/

### ❌ woodlice eating strawberries that touch the soil
expected pest: ['pillbugs_and_sowbugs'] (rank None), category: None (rank None)

1. `0.6993` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.6902` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.6884` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ❌ foam on the stems with small green insects inside it
expected pest: ['spittlebugs'] (rank None), category: None (rank None)

1. `0.6145` **aphids** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/aphids/
2. `0.6088` **lygus_bugs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.6058` **whiteflies** / identification — Description of the Pest > Greenhouse Whitefly — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/

### ❌ click beetle larvae tunneling in strawberry beds
expected pest: ['wireworms'] (rank None), category: None (rank None)

1. `0.7166` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.7047` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.6885` **corn_earworm** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
