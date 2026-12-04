# Retrieval evaluation

Model `BAAI/bge-base-en-v1.5`, mode `hybrid` + reranker `BAAI/bge-reranker-base`, queries `eval/queries_heldout.yaml` (24), evaluated 2026-10-24T11:59:11+00:00.

| metric | value |
|---|---|
| pest_hit@1 | 0.667 |
| pest_hit@5 | 0.958 |
| pest_mrr | 0.769 |
| category_hit@5 | 1.0 |

21-pest scope view (22 queries with an in-scope pest; off-list groups don't count): hit@1 0.636, hit@5 0.955, MRR 0.752. Off-list queries: 2.

## Per query

### ✅ tiny red dots moving on the underside of strawberry leaves with fine silk
expected pest: ['spider_mites'] (rank 1), category: None (rank None)

1. `None` **spider_mites** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/spider-mites/
2. `0.6216` **spider_mites** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
3. `0.6012` **whiteflies** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/

### ✅ bugs piercing the seeds and making lumpy misshapen berries
expected pest: ['lygus_bugs'] (rank 1), category: None (rank None)

1. `0.6488` **lygus_bugs** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.5929` **lygus_bugs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.5949` **lygus_bugs** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ sticky leaves and a black sooty film on strawberry foliage
expected pest: ['aphids', 'whiteflies'] (rank 1), category: None (rank None)

1. `0.6041` **whiteflies** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
2. `0.5565` **whiteflies** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
3. `None` **aphids** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/aphids/

### ✅ clouds of tiny white flying insects rise when I shake the plants
expected pest: ['whiteflies'] (rank 4), category: None (rank None)

1. `0.5139` **thrips** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/thrips/
2. `None` **spider_mites** / monitoring — Management > Monitoring — https://ipm.ucanr.edu/home-and-landscape/spider-mites/
3. `0.515` **thrips** / cultural_control — Management > Cultural Control > Reflective Mulch — https://ipm.ucanr.edu/home-and-landscape/thrips/

### ✅ ripe berries collapse and have small white larvae inside
expected pest: ['spotted_wing_drosophila', 'vinegar_fly'] (rank 1), category: None (rank None)

1. `None` **spotted_wing_drosophila** / monitoring — Management > Monitoring for SWD — https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/
2. `0.6071` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.6234` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ holes eaten in fruit lying on the ground overnight with a shiny residue
expected pest: ['snails_and_slugs'] (rank 1), category: None (rank None)

1. `0.5486` **snails_and_slugs** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/
2. `0.5788` **earwigs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/earwigs/
3. `0.5539` **spotted_wing_drosophila** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/

### ✅ young leaves in the crown are crinkled and dwarfed and the plant is stunted
expected pest: ['cyclamen_and_broad_mites'] (rank 1), category: None (rank None)

1. `0.5184` **cyclamen_and_broad_mites** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/broad-mite-and-cyclamen-mite/
2. `0.5709` **cyclamen_and_broad_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/
3. `0.6041` **nematodes** / damage — Symptoms and Signs > Foliar Nematode — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/

### ✅ green caterpillars that arch their bodies in a loop when they crawl
expected pest: ['loopers'] (rank 1), category: None (rank None)

1. `0.7028` **loopers** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/loopers/
2. `0.6622` **loopers** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/
3. `0.5364` **loopers** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/loopers/

### ✅ caterpillars hiding inside rolled leaves tied together with webbing
expected pest: ['leafrollers'] (rank 1), category: None (rank None)

1. `0.5379` **leafrollers** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
2. `0.5006` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.5367` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/

### ✅ fat gray caterpillars curled up in the soil that chew through stems at night
expected pest: ['cutworms'] (rank 1), category: None (rank None)

1. `0.6704` **cutworms** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/cutworms/
2. `0.6184` **root_weevils_and_beetles** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/weevils/
3. `0.5722` **earwigs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/earwigs/

### ✅ brown insects with forceps-like tails found inside the berries
expected pest: ['earwigs'] (rank 3), category: None (rank None)

1. `0.598` **lygus_bugs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.6121` **cutworms** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/
3. `0.6184` **earwigs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/

### ✅ plants wilting because legless white grubs ate the roots
expected pest: ['root_weevils_and_beetles'] (rank 2), category: None (rank None)

1. `0.6131` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/
2. `0.6035` **root_weevils_and_beetles** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.628` **root_weevils_and_beetles** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ slender yellowish insects in the blossoms and bronzed fruit
expected pest: ['thrips'] (rank 1), category: None (rank None)

1. `0.5977` **thrips** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
2. `None` **wireworms** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/wireworms/
3. `None` **thrips** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/thrips/

### ✅ microscopic worms causing knots on the roots and poor growth
expected pest: ['nematodes'] (rank 1), category: None (rank None)

1. `0.6414` **nematodes** / overview — In Brief — https://ipm.ucanr.edu/home-and-landscape/nematodes/
2. `0.6308` **nematodes** / overview — Pest Notes: Introduction — https://ipm.ucanr.edu/home-and-landscape/nematodes/
3. `0.6` **nematodes** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/

### ✅ small white soil animals with many legs feeding on the roots
expected pest: ['garden_symphylans'] (rank 3), category: None (rank None)

1. `None` **pillbugs_and_sowbugs** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/
2. `0.5641` **nematodes** / overview — Pest Notes: Introduction — https://ipm.ucanr.edu/home-and-landscape/nematodes/
3. `0.6082` **garden_symphylans** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/garden-symphylans/

### ✅ hairy caterpillars marching into the field from a neighbouring crop
expected pest: ['saltmarsh_caterpillar'] (rank 1), category: None (rank None)

1. `0.6053` **saltmarsh_caterpillar** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
2. `0.6647` **saltmarsh_caterpillar** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
3. `None` **lygus_bugs** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ a large caterpillar boring into the strawberry fruit
expected pest: ['corn_earworm', 'armyworms'] (rank 5), category: None (rank None)

1. `0.6425` **saltmarsh_caterpillar** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
2. `0.635` **saltmarsh_caterpillar** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
3. `None` **earwigs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/earwigs/

### ✅ leaves skeletonized by groups of small caterpillars
expected pest: ['armyworms', 'loopers'] (rank 2), category: None (rank None)

1. `0.6001` **saltmarsh_caterpillar** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
2. `0.5514` **armyworms** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/armyworms/
3. `0.567` **saltmarsh_caterpillar** / monitoring — Management > Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/

### ✅ using pheromone traps to follow moth flights in strawberries
expected pest: ['corn_earworm', 'leafrollers'] (rank 1), category: None (rank None)

1. `0.757` **corn_earworm** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
2. `0.6603` **armyworms** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/
3. `0.6979` **leafrollers** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ✅ shaking plants over a tray to count plant bug nymphs and decide when to spray
expected pest: ['lygus_bugs'] (rank 1), category: monitoring (rank 1)

1. `0.6056` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `None` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.6442` **thrips** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/

### ✅ is azadirachtin effective against thrips in strawberries
expected pest: ['thrips'] (rank 1), category: None (rank None)

1. `0.7426` **thrips** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
2. `0.7066` **aphids** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/aphids/
3. `0.6556` **whiteflies** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/

### ✅ woodlice eating strawberries that touch the soil
expected pest: ['pillbugs_and_sowbugs'] (rank 3), category: None (rank None)

1. `0.6993` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.6637` **cutworms** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/
3. `None` **pillbugs_and_sowbugs** / overview —  — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/

### ✅ foam on the stems with small green insects inside it
expected pest: ['spittlebugs'] (rank 1), category: None (rank None)

1. `0.5729` **spittlebugs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/spittlebugs/
2. `None` **aphids** / overview — Pest Notes: Introduction — https://ipm.ucanr.edu/home-and-landscape/aphids/
3. `0.6145` **aphids** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/aphids/

### ❌ click beetle larvae tunneling in strawberry beds
expected pest: ['wireworms'] (rank None), category: None (rank None)

1. `0.6592` **root_weevils_and_beetles** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.7166` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.7047` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
