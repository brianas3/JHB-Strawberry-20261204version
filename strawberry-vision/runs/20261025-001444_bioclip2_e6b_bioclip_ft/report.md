# Evaluation — `20261025-001444_bioclip2_e6b_bioclip_ft` (bioclip2)

Evaluated 2026-10-25T11:13:14.430090. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.7958 (val ECE 0.0756 → 0.0201)
- Abstention threshold τ = 0.3656: validation coverage 0.998, accepted accuracy 0.9502 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9491 | 0.9509 | 0.9727 | 0.989 | 0.0201 | 0.9495 | 0.9683 |
| test | 3226 | 0.9706 | 0.9715 | 0.9926 | 0.9823 | 0.0262 | 0.9551 | 0.9903 |
| test_context | 206 | 0.8398 | 0.8504 | 0.932 | 0.8738 | 0.0827 | 0.9078 | 0.8877 |
| test_context_visible | 167 | 0.9401 | 0.942 | 1.0 | 0.9701 | 0.0411 | 0.9641 | 0.9503 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9797 | 0.9667 | 0.9732 |
| strawberry_lygus_damage | 157 | 0.9618 | 0.9934 | 0.9773 |
| strawberry_aphids | 201 | 0.9005 | 0.9526 | 0.9258 |
| strawberry_thrips | 205 | 0.961 | 0.9657 | 0.9633 |
| strawberry_whiteflies | 285 | 0.9649 | 0.9615 | 0.9632 |
| strawberry_spotted_wing_drosophila | 141 | 0.9929 | 0.9929 | 0.9929 |
| strawberry_slug_snail_damage | 120 | 0.9917 | 0.9675 | 0.9794 |
| strawberry_earwig_damage | 107 | 0.9907 | 1.0 | 0.9953 |
| strawberry_leafrollers | 172 | 0.9186 | 0.9349 | 0.9267 |
| strawberry_armyworms | 91 | 0.978 | 0.9368 | 0.957 |
| strawberry_cutworms | 105 | 0.9524 | 0.9709 | 0.9615 |
| strawberry_corn_earworm | 108 | 0.9722 | 0.9375 | 0.9545 |
| strawberry_loopers | 130 | 0.9846 | 0.9624 | 0.9734 |
| strawberry_root_weevils | 259 | 0.9653 | 0.996 | 0.9804 |
| strawberry_spittlebugs | 156 | 0.9808 | 0.9745 | 0.9776 |
| strawberry_pillbugs_sowbugs | 190 | 0.9789 | 0.9841 | 0.9815 |
| strawberry_other_invertebrate | 198 | 0.9848 | 0.9242 | 0.9535 |
| strawberry_healthy | 104 | 1.0 | 0.9905 | 0.9952 |
| strawberry_not_invertebrate | 349 | 1.0 | 1.0 | 1.0 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8243 | 0.9683 | 0.8905 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.8235 | 0.8235 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 0.75 | 1.0 | 0.8571 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.75 | 1.0 | 0.8571 |
| strawberry_cutworms | 8 | 0.875 | 1.0 | 0.9333 |
| strawberry_corn_earworm | 12 | 0.9167 | 0.9167 | 0.9167 |
| strawberry_loopers | 8 | 1.0 | 0.8889 | 0.9412 |
| strawberry_root_weevils | 25 | 0.88 | 1.0 | 0.9362 |
| strawberry_spittlebugs | 13 | 0.7692 | 1.0 | 0.8696 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 1.0 | 0.6667 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.9243, 'core': 0.9778, 'extended': 0.9639, 'dataset': 1.0}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9727}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9571}, 'nymph': {'images': 117, 'accuracy': 0.9402}, 'unknown': {'images': 2062, 'accuracy': 0.9758}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.967}, 'kaggle_afzaal': {'images': 349, 'accuracy': 1.0}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
