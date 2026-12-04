# Retrieval evaluation

Model `BAAI/bge-base-en-v1.5`, mode `hybrid` + reranker `BAAI/bge-reranker-base`, queries `eval/queries.yaml` (30), evaluated 2026-10-24T12:41:28+00:00.

| metric | value |
|---|---|
| pest_hit@1 | 0.862 |
| pest_hit@5 | 0.931 |
| pest_mrr | 0.886 |
| category_hit@5 | 1.0 |

21-pest scope view (27 queries with an in-scope pest; off-list groups don't count): hit@1 0.926, hit@5 1.0, MRR 0.952. Off-list queries: 2.

## Per query

### ✅ small soft-bodied insects sucking sap on strawberry leaves and leaving sticky honeydew
expected pest: ['aphids'] (rank 1), category: None (rank None)

1. `None` **aphids** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/aphids/
2. `None` **aphids** / overview — Pest Notes: Introduction — https://ipm.ucanr.edu/home-and-landscape/aphids/
3. `None` **aphids** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/aphids/

### ✅ cat-faced deformed strawberry fruit with hollow straw-colored seeds
expected pest: ['lygus_bugs'] (rank 1), category: damage (rank 1)

1. `0.6697` **lygus_bugs** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.6257` **thrips** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
3. `0.6273` **earwigs** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/

### ✅ how to sample lygus bug nymphs with a beat sheet and what is the treatment threshold
expected pest: ['lygus_bugs'] (rank 1), category: monitoring (rank 1)

1. `0.7192` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.6257` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.6007` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ fine webbing and yellow stippling on strawberry leaves
expected pest: ['spider_mites'] (rank 1), category: None (rank None)

1. `0.6562` **spider_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
2. `0.5693` **spider_mites** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
3. `0.6043` **spider_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/

### ✅ releasing predatory mites Phytoseiulus persimilis against twospotted spider mite
expected pest: ['spider_mites'] (rank 1), category: biological_control (rank 1)

1. `0.6886` **spider_mites** / biological_control — Management > Biological Control > Predatory Mite Releases — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/
2. `0.6567` **spider_mites** / biological_control — Management > Biological Control — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
3. `0.7566` **spider_mites** / biological_control — Management > Biological Control — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/

### ✅ small fruit fly laying eggs in ripening strawberries, larvae inside the fruit
expected pest: ['spotted_wing_drosophila', 'vinegar_fly'] (rank 1), category: None (rank None)

1. `0.7252` **spotted_wing_drosophila** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/
2. `0.6801` **spotted_wing_drosophila** / overview — In Brief — https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/
3. `0.6531` **spotted_wing_drosophila** / monitoring — Management > Monitoring for SWD — https://ipm.ucanr.edu/home-and-landscape/spotted-wing-drosophila/

### ✅ new leaves in the crown are crinkled and stunted from tiny mites
expected pest: ['cyclamen_and_broad_mites'] (rank 1), category: None (rank None)

1. `0.6503` **cyclamen_and_broad_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/
2. `0.5959` **nematodes** / damage — Symptoms and Signs > Foliar Nematode — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/
3. `0.6036` **cyclamen_and_broad_mites** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/broad-mite-and-cyclamen-mite/

### ✅ slimy trails and holes chewed in ripe berries at night
expected pest: ['snails_and_slugs'] (rank 1), category: None (rank None)

1. `0.5737` **snails_and_slugs** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/
2. `0.5808` **earwigs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/earwigs/
3. `0.5479` **snails_and_slugs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/slugs/

### ✅ iron phosphate bait for slugs in organic strawberries
expected pest: ['snails_and_slugs'] (rank 1), category: None (rank None)

1. `0.7932` **snails_and_slugs** / chemical_control — Management > Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/slugs/
2. `0.7126` **snails_and_slugs** / chemical_control — Management > Chemical Control — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/
3. `0.733` **snails_and_slugs** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/slugs/

### ✅ caterpillars rolling and tying strawberry leaves together with silk
expected pest: ['leafrollers'] (rank 1), category: None (rank None)

1. `0.71` **leafrollers** / overview —  — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/
2. `0.642` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.5598` **leafrollers** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ✅ larvae tunneling in strawberry crowns, plants wilt and come off at the crown when pulled
expected pest: ['strawberry_crown_moth', 'root_weevils_and_beetles'] (rank 1), category: None (rank None)

1. `0.7355` **strawberry_crown_moth** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/
2. `0.6533` **strawberry_crown_moth** / life_cycle — Life Cycle — https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/
3. `0.6492` **root_weevils_and_beetles** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ root galls caused by root-knot nematodes and preplant soil fumigation
expected pest: ['nematodes'] (rank 1), category: None (rank None)

1. `0.7781` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/
2. `0.7089` **nematodes** / overview — In Brief — https://ipm.ucanr.edu/home-and-landscape/nematodes/
3. `0.7374` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/

### ✅ tiny white centipede-like soil arthropods feeding on strawberry roots
expected pest: ['garden_symphylans'] (rank 5), category: None (rank None)

1. `0.6928` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.6765` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.6541` **nematodes** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/

### ✅ insects with pincers on the abdomen hiding in strawberry fruit
expected pest: ['earwigs'] (rank 1), category: None (rank None)

1. `0.6786` **earwigs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/
2. `0.669` **spotted_wing_drosophila** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/
3. `None` **earwigs** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/earwigs/

### ✅ caterpillars cutting off young plants at the soil line at night
expected pest: ['cutworms'] (rank 1), category: None (rank None)

1. `0.6411` **cutworms** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/cutworms/
2. `0.5805` **root_weevils_and_beetles** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/weevils/
3. `0.5519` **cutworms** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/

### ✅ Bacillus thuringiensis sprays for armyworm caterpillars feeding on strawberry foliage
expected pest: ['armyworms', 'loopers', 'corn_earworm', 'leafrollers', 'saltmarsh_caterpillar'] (rank 1), category: chemical_control (rank 2)

1. `0.7222` **armyworms** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/
2. `0.7466` **armyworms** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/
3. `0.7541` **armyworms** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/

### ✅ which insecticides are least harmful to honey bees and natural enemies in strawberries
expected pest: ['general'] (rank 2), category: None (rank None)

1. `0.7288` **multiple** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/aphids/
2. `0.8076` **general** / chemical_control —  — https://ipm.ucanr.edu/agriculture/strawberry/relative-toxicities-of-insecticides-and-miticides-used-in-strawberry-to-natural-enemies-and-honey-bees/
3. `0.8115` **general** / chemical_control —  — https://ipm.ucanr.edu/agriculture/strawberry/relative-toxicities-of-insecticides-and-miticides-used-in-strawberry-to-natural-enemies-and-honey-bees/

### ✅ what do restricted entry interval and preharvest interval mean
expected pest: None (rank None), category: chemical_control (rank 1)

1. `0.7726` **snails_and_slugs** / chemical_control — Management > Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/slugs/
2. `0.7561` **thrips** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
3. `0.7542` **aphids** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/aphids/

### ✅ western flower thrips bronzing on strawberry fruit
expected pest: ['thrips'] (rank 1), category: None (rank None)

1. `0.7795` **thrips** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
2. `0.7825` **thrips** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
3. `0.7748` **thrips** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/

### ❌ whitefly nymphs on the underside of strawberry leaves
expected pest: ['whiteflies'] (rank None), category: None (rank None)

1. `None` **spider_mites** / identification — Description of the Pest > Twospotted spider mite — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/
2. `0.6171` **spider_mites** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
3. `0.6802` **lygus_bugs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ legless white grubs of root weevils feeding on strawberry roots and crowns
expected pest: ['root_weevils_and_beetles'] (rank 1), category: None (rank None)

1. `0.7717` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.728` **root_weevils_and_beetles** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.7157` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ pillbugs and sowbugs eating ripe fruit touching the soil
expected pest: ['pillbugs_and_sowbugs'] (rank 1), category: None (rank None)

1. `0.7382` **pillbugs_and_sowbugs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/
2. `0.7339` **pillbugs_and_sowbugs** / overview —  — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/
3. `0.702` **pillbugs_and_sowbugs** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/

### ✅ frothy foam masses on strawberry stems
expected pest: ['spittlebugs'] (rank 1), category: None (rank None)

1. `None` **spittlebugs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/spittlebugs/
2. `0.5634` **nematodes** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/nematodes/
3. `0.5397` **cutworms** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/

### ✅ wireworm larvae damaging roots
expected pest: ['wireworms'] (rank 1), category: None (rank None)

1. `0.7748` **wireworms** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/wireworms/
2. `0.648` **wireworms** / life_cycle — Life Cycle — https://ipm.ucanr.edu/home-and-landscape/wireworms/
3. `0.6666` **wireworms** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/wireworms/

### ❌ hairy caterpillars migrating into strawberry fields from nearby crops
expected pest: ['saltmarsh_caterpillar'] (rank None), category: None (rank None)

1. `0.647` **cutworms** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cutworms/
2. `None` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.6273` **lygus_bugs** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ how to identify cabbage looper caterpillars
expected pest: ['loopers'] (rank 1), category: identification (rank 1)

1. `0.7756` **loopers** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/loopers/
2. `0.6993` **loopers** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/
3. `0.7858` **loopers** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/

### ✅ corn earworm larvae feeding on strawberry fruit
expected pest: ['corn_earworm'] (rank 1), category: None (rank None)

1. `0.833` **corn_earworm** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
2. `0.7808` **corn_earworm** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
3. `0.7711` **corn_earworm** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/

### ✅ degree-day model to time insecticide sprays for lygus
expected pest: ['lygus_bugs'] (rank 1), category: None (rank None)

1. `0.7226` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.7357` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.6729` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ Lewis spider mite on strawberries in Ventura County
expected pest: ['spider_mites'] (rank 1), category: None (rank None)

1. `0.7585` **spider_mites** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
2. `0.73` **spider_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
3. `0.7053` **spider_mites** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/

### ✅ knocking aphids off plants with a strong spray of water and conserving lady beetles
expected pest: ['aphids'] (rank 1), category: None (rank None)

1. `0.646` **aphids** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/aphids/
2. `0.7046` **aphids** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/home-and-landscape/aphids/
3. `0.6679` **aphids** / monitoring — Management > Monitoring — https://ipm.ucanr.edu/home-and-landscape/aphids/
