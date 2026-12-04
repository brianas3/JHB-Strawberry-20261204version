# Evaluation — `20261024-144254_convnext_288` (convnext)

Evaluated 2026-10-24T15:25:45.150580. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.842 (val ECE 0.0877 → 0.0509)
- Abstention threshold τ = 0.693: validation coverage 0.9417, accepted accuracy 0.9503 (target 0.95)
- Blur threshold (Laplacian variance): 20.05

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2179 | 0.9151 | 0.917 | 0.9569 | 0.9647 | 0.0509 | 0.9417 | 0.9503 |
| test | 2902 | 0.9383 | 0.9367 | 0.9817 | 0.9621 | 0.0427 | 0.9531 | 0.9653 |
| test_context | 198 | 0.7525 | 0.7533 | 0.8788 | 0.8687 | 0.1115 | 0.8333 | 0.8364 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9054 | 0.9054 | 0.9054 |
| strawberry_lygus_damage | 141 | 0.9362 | 0.9565 | 0.9462 |
| strawberry_aphids | 201 | 0.8557 | 0.8643 | 0.86 |
| strawberry_thrips | 205 | 0.9268 | 0.9694 | 0.9476 |
| strawberry_whiteflies | 194 | 0.9021 | 0.9259 | 0.9138 |
| strawberry_spotted_wing_drosophila | 141 | 0.9504 | 0.9781 | 0.964 |
| strawberry_slug_snail_damage | 120 | 0.9667 | 0.8855 | 0.9243 |
| strawberry_earwig_damage | 107 | 0.972 | 0.9455 | 0.9585 |
| strawberry_leafrollers | 172 | 0.8837 | 0.8636 | 0.8736 |
| strawberry_armyworms | 113 | 0.9292 | 0.9211 | 0.9251 |
| strawberry_cutworms | 105 | 0.9143 | 0.9143 | 0.9143 |
| strawberry_corn_earworm | 108 | 0.9537 | 0.945 | 0.9493 |
| strawberry_loopers | 131 | 0.9542 | 0.8929 | 0.9225 |
| strawberry_root_weevils | 260 | 0.95 | 0.9841 | 0.9667 |
| strawberry_spittlebugs | 113 | 0.9115 | 0.945 | 0.9279 |
| strawberry_pillbugs_sowbugs | 190 | 0.9684 | 0.9634 | 0.9659 |
| strawberry_healthy | 104 | 0.9808 | 0.9623 | 0.9714 |
| strawberry_not_invertebrate | 349 | 1.0 | 0.9887 | 0.9943 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.6667 | 0.9091 | 0.7692 |
| strawberry_lygus_damage | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_aphids | 68 | 0.7206 | 0.8909 | 0.7967 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.4828 | 0.6087 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.8 | 0.8889 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 2 | 0.0 | 0.0 | 0.0 |
| strawberry_cutworms | 8 | 0.5 | 0.8 | 0.6154 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.9091 | 0.8696 |
| strawberry_loopers | 8 | 1.0 | 0.5333 | 0.6957 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.6154 | 1.0 | 0.7619 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 1.0 | 0.6667 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0086, 'test_context': 0.0051}

Test accuracy by taxon tier: {'context': 0.8856, 'core': 0.9475, 'extended': 0.922, 'dataset': 1.0}

Test accuracy by source: {'inaturalist': {'images': 2553, 'accuracy': 0.9299}, 'kaggle_afzaal': {'images': 349, 'accuracy': 1.0}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
