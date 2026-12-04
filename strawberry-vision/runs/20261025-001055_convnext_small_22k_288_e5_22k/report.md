# Evaluation — `20261025-001055_convnext_small_22k_288_e5_22k` (convnext_small_22k)

Evaluated 2026-10-25T11:01:50.289244. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.9037 (val ECE 0.0456 → 0.0298)
- Abstention threshold τ = 0.5799: validation coverage 0.9735, accepted accuracy 0.9502 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.934 | 0.9365 | 0.9678 | 0.978 | 0.0298 | 0.9422 | 0.9611 |
| test | 3226 | 0.9492 | 0.9503 | 0.9879 | 0.9675 | 0.0327 | 0.9352 | 0.9761 |
| test_context | 206 | 0.8398 | 0.8359 | 0.9126 | 0.9078 | 0.0801 | 0.8786 | 0.8895 |
| test_context_visible | 167 | 0.9461 | 0.9302 | 0.994 | 0.982 | 0.0576 | 0.9162 | 0.9739 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9459 | 0.9272 | 0.9365 |
| strawberry_lygus_damage | 157 | 0.9682 | 0.9441 | 0.956 |
| strawberry_aphids | 201 | 0.8856 | 0.9036 | 0.8945 |
| strawberry_thrips | 205 | 0.961 | 0.9336 | 0.9471 |
| strawberry_whiteflies | 285 | 0.9368 | 0.9639 | 0.9502 |
| strawberry_spotted_wing_drosophila | 141 | 0.9716 | 0.9786 | 0.9751 |
| strawberry_slug_snail_damage | 120 | 0.975 | 0.9213 | 0.9474 |
| strawberry_earwig_damage | 107 | 0.9907 | 0.955 | 0.9725 |
| strawberry_leafrollers | 172 | 0.8895 | 0.9162 | 0.9027 |
| strawberry_armyworms | 91 | 0.9231 | 0.9333 | 0.9282 |
| strawberry_cutworms | 105 | 0.9238 | 0.9065 | 0.9151 |
| strawberry_corn_earworm | 108 | 0.9815 | 0.955 | 0.968 |
| strawberry_loopers | 130 | 0.9692 | 0.9403 | 0.9545 |
| strawberry_root_weevils | 259 | 0.9382 | 0.9878 | 0.9624 |
| strawberry_spittlebugs | 156 | 0.9423 | 0.9735 | 0.9577 |
| strawberry_pillbugs_sowbugs | 190 | 0.9632 | 0.9946 | 0.9786 |
| strawberry_other_invertebrate | 198 | 0.9091 | 0.8911 | 0.9 |
| strawberry_healthy | 104 | 0.9904 | 0.9279 | 0.9581 |
| strawberry_not_invertebrate | 349 | 0.9914 | 0.9943 | 0.9928 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.6667 | 0.9091 | 0.7692 |
| strawberry_lygus_damage | 15 | 0.9333 | 1.0 | 0.9655 |
| strawberry_aphids | 74 | 0.8514 | 0.9545 | 0.9 |
| strawberry_thrips | 3 | 1.0 | 0.75 | 0.8571 |
| strawberry_whiteflies | 17 | 0.8235 | 0.7368 | 0.7778 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 1.0 | 1.0 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.25 | 1.0 | 0.4 |
| strawberry_cutworms | 8 | 1.0 | 0.8889 | 0.9412 |
| strawberry_corn_earworm | 12 | 0.75 | 0.8182 | 0.7826 |
| strawberry_loopers | 8 | 1.0 | 0.7273 | 0.8421 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.9231 | 1.0 | 0.96 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 0.6667 | 0.5714 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0009, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8864, 'core': 0.9524, 'extended': 0.9493, 'dataset': 0.9914}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9544}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.934}, 'nymph': {'images': 117, 'accuracy': 0.8974}, 'unknown': {'images': 2062, 'accuracy': 0.9554}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.944}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9914}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
