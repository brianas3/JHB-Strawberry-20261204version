# Evaluation — `20261024-135522_baseline` (baseline)

Evaluated 2026-10-24T16:32:34.234960. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.7846 (val ECE 0.1007 → 0.0394)
- Abstention threshold τ = 0.6812: validation coverage 0.196, accepted accuracy 0.9508 (target 0.95)
- Blur threshold (Laplacian variance): 41.99

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2179 | 0.4589 | 0.3992 | 0.6824 | 0.5787 | 0.0394 | 0.196 | 0.9508 |
| test | 2873 | 0.4299 | 0.4019 | 0.6885 | 0.5635 | 0.0408 | 0.1472 | 0.87 |
| test_context | 198 | 0.1667 | 0.1406 | 0.4899 | 0.4495 | 0.2198 | 0.0606 | 0.0833 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.6554 | 0.411 | 0.5052 |
| strawberry_lygus_damage | 141 | 0.3475 | 0.4083 | 0.3755 |
| strawberry_aphids | 197 | 0.1726 | 0.3434 | 0.2297 |
| strawberry_thrips | 205 | 0.2829 | 0.3841 | 0.3258 |
| strawberry_whiteflies | 194 | 0.5155 | 0.4762 | 0.495 |
| strawberry_spotted_wing_drosophila | 141 | 0.4184 | 0.3242 | 0.3653 |
| strawberry_slug_snail_damage | 120 | 0.15 | 0.2169 | 0.1773 |
| strawberry_earwig_damage | 107 | 0.2617 | 0.2258 | 0.2424 |
| strawberry_leafrollers | 172 | 0.0465 | 0.32 | 0.0812 |
| strawberry_armyworms | 90 | 0.2333 | 0.2079 | 0.2199 |
| strawberry_cutworms | 105 | 0.4095 | 0.2638 | 0.3209 |
| strawberry_corn_earworm | 108 | 0.5093 | 0.3198 | 0.3929 |
| strawberry_loopers | 130 | 0.2846 | 0.2937 | 0.2891 |
| strawberry_root_weevils | 259 | 0.3861 | 0.5291 | 0.4464 |
| strawberry_spittlebugs | 113 | 0.3894 | 0.2651 | 0.3154 |
| strawberry_pillbugs_sowbugs | 190 | 0.5368 | 0.488 | 0.5113 |
| strawberry_healthy | 104 | 0.7692 | 0.5882 | 0.6667 |
| strawberry_not_invertebrate | 349 | 0.8653 | 0.7927 | 0.8274 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.5333 | 0.2581 | 0.3478 |
| strawberry_lygus_damage | 15 | 0.1333 | 0.1818 | 0.1538 |
| strawberry_aphids | 68 | 0.1471 | 0.5263 | 0.2299 |
| strawberry_thrips | 3 | 0.0 | 0.0 | 0.0 |
| strawberry_whiteflies | 17 | 0.4706 | 0.2051 | 0.2857 |
| strawberry_spotted_wing_drosophila | 3 | 0.0 | 0.0 | 0.0 |
| strawberry_slug_snail_damage | 4 | 0.0 | None | 0.0 |
| strawberry_earwig_damage | 1 | 0.0 | 0.0 | 0.0 |
| strawberry_leafrollers | 2 | 0.5 | 1.0 | 0.6667 |
| strawberry_cutworms | 8 | 0.0 | 0.0 | 0.0 |
| strawberry_corn_earworm | 12 | 0.0833 | 0.1429 | 0.1053 |
| strawberry_loopers | 8 | 0.125 | 0.0625 | 0.0833 |
| strawberry_root_weevils | 25 | 0.04 | 1.0 | 0.0769 |
| strawberry_spittlebugs | 13 | 0.0769 | 0.0769 | 0.0769 |
| strawberry_pillbugs_sowbugs | 4 | 0.0 | None | 0.0 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0056, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.3153, 'core': 0.4149, 'extended': 0.3262, 'dataset': 0.8653}

Test accuracy by source: {'inaturalist': {'images': 2524, 'accuracy': 0.3697}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.8653}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3, 'strawberry_other_invertebrate': 198}
