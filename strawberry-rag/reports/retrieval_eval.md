# Retrieval evaluation

Model `BAAI/bge-base-en-v1.5`, 30 queries, evaluated 2026-10-23T15:01:09+00:00.

| metric | value |
|---|---|
| pest_hit@1 | 0.828 |
| pest_hit@5 | 0.897 |
| pest_mrr | 0.862 |
| category_hit@5 | 1.0 |

## Per query

### ❌ small soft-bodied insects sucking sap on strawberry leaves and leaving sticky honeydew
expected pest: ['aphids'] (rank None), category: None (rank None)

1. `0.6781` **whiteflies** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
2. `0.6611` **spider_mites** / biological_control — Management > Biological Control > Predatory Mite Releases — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/
3. `0.6563` **strawberry_crown_moth** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/

### ✅ cat-faced deformed strawberry fruit with hollow straw-colored seeds
expected pest: ['lygus_bugs'] (rank 1), category: damage (rank 1)

1. `0.6697` **lygus_bugs** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.6273` **earwigs** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/
3. `0.6257` **thrips** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/

### ✅ how to sample lygus bug nymphs with a beat sheet and what is the treatment threshold
expected pest: ['lygus_bugs'] (rank 1), category: monitoring (rank 1)

1. `0.7192` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.6616` **lygus_bugs** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.6545` **lygus_bugs** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ fine webbing and yellow stippling on strawberry leaves
expected pest: ['spider_mites'] (rank 1), category: None (rank None)

1. `0.6562` **spider_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
2. `0.6221` **leafrollers** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.6158` **spider_mites** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/

### ✅ releasing predatory mites Phytoseiulus persimilis against twospotted spider mite
expected pest: ['spider_mites'] (rank 1), category: biological_control (rank 1)

1. `0.7566` **spider_mites** / biological_control — Management > Biological Control — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/
2. `0.6942` **spider_mites** / biological_control — Management > Biological Control — https://ipm.ucanr.edu/home-and-landscape/spider-mites/
3. `0.6886` **spider_mites** / biological_control — Management > Biological Control > Predatory Mite Releases — https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/

### ✅ small fruit fly laying eggs in ripening strawberries, larvae inside the fruit
expected pest: ['spotted_wing_drosophila', 'vinegar_fly'] (rank 1), category: None (rank None)

1. `0.7387` **vinegar_fly** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/vinegar-fly/
2. `0.7252` **spotted_wing_drosophila** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/
3. `0.7211` **spotted_wing_drosophila** / cultural_control — Management > Sanitation — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/

### ✅ new leaves in the crown are crinkled and stunted from tiny mites
expected pest: ['cyclamen_and_broad_mites'] (rank 1), category: None (rank None)

1. `0.6503` **cyclamen_and_broad_mites** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/
2. `0.6437` **spider_mites** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/spider-mites/
3. `0.6177` **spider_mites** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/spider-mites/

### ✅ slimy trails and holes chewed in ripe berries at night
expected pest: ['snails_and_slugs'] (rank 2), category: None (rank None)

1. `0.5808` **earwigs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/earwigs/
2. `0.5737` **snails_and_slugs** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/
3. `0.5591` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ✅ iron phosphate bait for slugs in organic strawberries
expected pest: ['snails_and_slugs'] (rank 1), category: None (rank None)

1. `0.7932` **snails_and_slugs** / chemical_control — Management > Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/slugs/
2. `0.7378` **snails_and_slugs** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/
3. `0.733` **snails_and_slugs** / organic_control — Management > Organically Acceptable Methods — https://ipm.ucanr.edu/agriculture/strawberry/slugs/

### ✅ caterpillars rolling and tying strawberry leaves together with silk
expected pest: ['leafrollers'] (rank 1), category: None (rank None)

1. `0.71` **leafrollers** / overview —  — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/
2. `0.6454` **leafrollers** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/
3. `0.642` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ✅ larvae tunneling in strawberry crowns, plants wilt and come off at the crown when pulled
expected pest: ['strawberry_crown_moth', 'root_weevils_and_beetles'] (rank 1), category: None (rank None)

1. `0.7355` **strawberry_crown_moth** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/
2. `0.6891` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.6761` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/

### ✅ root galls caused by root-knot nematodes and preplant soil fumigation
expected pest: ['nematodes'] (rank 1), category: None (rank None)

1. `0.7781` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/
2. `0.7374` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/
3. `0.725` **nematodes** / monitoring — Damage > Detecting Nematodes in Soil Samples — https://ipm.ucanr.edu/home-and-landscape/nematodes/

### ❌ tiny white centipede-like soil arthropods feeding on strawberry roots
expected pest: ['garden_symphylans'] (rank None), category: None (rank None)

1. `0.6928` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.6868` **root_weevils_and_beetles** / biological_control — Management > Biological Control — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.6765` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ insects with pincers on the abdomen hiding in strawberry fruit
expected pest: ['earwigs'] (rank 2), category: None (rank None)

1. `0.6807` **aphids** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/aphids/
2. `0.6786` **earwigs** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/european-earwig/
3. `0.669` **spotted_wing_drosophila** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/spotted-wing-drosophila/

### ✅ caterpillars cutting off young plants at the soil line at night
expected pest: ['cutworms'] (rank 1), category: None (rank None)

1. `0.6411` **cutworms** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/cutworms/
2. `0.6224` **saltmarsh_caterpillar** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
3. `0.6088` **cutworms** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/cutworms/

### ✅ Bacillus thuringiensis sprays for armyworm caterpillars feeding on strawberry foliage
expected pest: ['armyworms', 'loopers', 'corn_earworm', 'leafrollers', 'saltmarsh_caterpillar'] (rank 1), category: chemical_control (rank 1)

1. `0.7541` **armyworms** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/
2. `0.7528` **leafrollers** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.7466` **armyworms** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/beet-armyworm/

### ✅ which insecticides are least harmful to honey bees and natural enemies in strawberries
expected pest: ['general'] (rank 1), category: None (rank None)

1. `0.8145` **general** / chemical_control —  — https://ipm.ucanr.edu/agriculture/strawberry/relative-toxicities-of-insecticides-and-miticides-used-in-strawberry-to-natural-enemies-and-honey-bees/
2. `0.8115` **general** / chemical_control —  — https://ipm.ucanr.edu/agriculture/strawberry/relative-toxicities-of-insecticides-and-miticides-used-in-strawberry-to-natural-enemies-and-honey-bees/
3. `0.8109` **general** / chemical_control —  — https://ipm.ucanr.edu/agriculture/strawberry/relative-toxicities-of-insecticides-and-miticides-used-in-strawberry-to-natural-enemies-and-honey-bees/

### ✅ what do restricted entry interval and preharvest interval mean
expected pest: None (rank None), category: chemical_control (rank 1)

1. `0.7726` **snails_and_slugs** / chemical_control — Management > Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/slugs/
2. `0.7561` **thrips** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
3. `0.7554` **multiple** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/cyclamen-mite/

### ✅ western flower thrips bronzing on strawberry fruit
expected pest: ['thrips'] (rank 1), category: None (rank None)

1. `0.7825` **thrips** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
2. `0.7795` **thrips** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/
3. `0.7748` **thrips** / management — Management — https://ipm.ucanr.edu/agriculture/strawberry/western-flower-thrips/

### ✅ whitefly nymphs on the underside of strawberry leaves
expected pest: ['whiteflies'] (rank 1), category: None (rank None)

1. `0.7586` **whiteflies** / identification — Description of the Pest > Strawberry Whitefly — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
2. `0.7392` **whiteflies** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/
3. `0.7335` **whiteflies** / identification — Description of the Pest > Greenhouse Whitefly — https://ipm.ucanr.edu/agriculture/strawberry/whiteflies/

### ✅ legless white grubs of root weevils feeding on strawberry roots and crowns
expected pest: ['root_weevils_and_beetles'] (rank 1), category: None (rank None)

1. `0.7717` **root_weevils_and_beetles** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
2. `0.7308` **root_weevils_and_beetles** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/
3. `0.728` **root_weevils_and_beetles** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/root-beetles/

### ✅ pillbugs and sowbugs eating ripe fruit touching the soil
expected pest: ['pillbugs_and_sowbugs'] (rank 1), category: None (rank None)

1. `0.7382` **pillbugs_and_sowbugs** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/
2. `0.7339` **pillbugs_and_sowbugs** / overview —  — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/
3. `0.702` **pillbugs_and_sowbugs** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/pillbugs-and-sowbugs/

### ❌ frothy foam masses on strawberry stems
expected pest: ['spittlebugs'] (rank None), category: None (rank None)

1. `0.5854` **leafrollers** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
2. `0.5824` **leafrollers** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/leafrollers/
3. `0.5793` **leafrollers** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/

### ✅ wireworm larvae damaging roots
expected pest: ['wireworms'] (rank 1), category: None (rank None)

1. `0.7748` **wireworms** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/wireworms/
2. `0.6857` **nematodes** / damage — Damage — https://ipm.ucanr.edu/home-and-landscape/nematodes/
3. `0.6711` **wireworms** / management — Solutions — https://ipm.ucanr.edu/home-and-landscape/wireworms/

### ✅ hairy caterpillars migrating into strawberry fields from nearby crops
expected pest: ['saltmarsh_caterpillar'] (rank 1), category: None (rank None)

1. `0.7272` **saltmarsh_caterpillar** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/saltmarsh-caterpillar/
2. `0.6873` **leafrollers** / overview —  — https://ipm.ucanr.edu/home-and-landscape/strawberry-leafrollers/
3. `0.6757` **corn_earworm** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/

### ✅ how to identify cabbage looper caterpillars
expected pest: ['loopers'] (rank 1), category: identification (rank 1)

1. `0.7858` **loopers** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/
2. `0.7756` **loopers** / identification — Identification — https://ipm.ucanr.edu/home-and-landscape/loopers/
3. `0.703` **loopers** / biological_control — Management > Biological Control — https://ipm.ucanr.edu/agriculture/strawberry/cabbage-looper/

### ✅ corn earworm larvae feeding on strawberry fruit
expected pest: ['corn_earworm'] (rank 1), category: None (rank None)

1. `0.833` **corn_earworm** / damage — Damage — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
2. `0.8042` **corn_earworm** / biological_control — Management > Biological Control — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/
3. `0.7915` **corn_earworm** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/corn-earworm/

### ✅ degree-day model to time insecticide sprays for lygus
expected pest: ['lygus_bugs'] (rank 1), category: None (rank None)

1. `0.7357` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
2. `0.7226` **lygus_bugs** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/
3. `0.7098` **lygus_bugs** / chemical_control — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/

### ✅ Lewis spider mite on strawberries in Ventura County
expected pest: ['spider_mites'] (rank 1), category: None (rank None)

1. `0.7633` **spider_mites** / biological_control — Management > Biological Control — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
2. `0.7585` **spider_mites** / identification — Description of the Pest — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/
3. `0.7343` **spider_mites** / monitoring — Management > Monitoring and Treatment Decisions — https://ipm.ucanr.edu/agriculture/strawberry/lewis-spider-mite/

### ✅ knocking aphids off plants with a strong spray of water and conserving lady beetles
expected pest: ['aphids'] (rank 1), category: None (rank None)

1. `0.7046` **aphids** / cultural_control — Management > Cultural Control — https://ipm.ucanr.edu/home-and-landscape/aphids/
2. `0.7035` **aphids** / biological_control — Management > Biological Control > Lady Beetle Releases — https://ipm.ucanr.edu/home-and-landscape/aphids/
3. `0.6798` **aphids** / overview — Quick Tips — https://ipm.ucanr.edu/home-and-landscape/aphids/
