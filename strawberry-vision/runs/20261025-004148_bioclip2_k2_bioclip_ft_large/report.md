# Evaluation — `20261025-004148_bioclip2_k2_bioclip_ft_large` (bioclip2)

Evaluated 2026-10-25T11:39:59.642942. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.7958 (val ECE 0.0789 → 0.0184)
- Abstention threshold τ = 0.1981: validation coverage 1.0, accepted accuracy 0.9503 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9503 | 0.9532 | 0.9735 | 0.9878 | 0.0184 | 0.9499 | 0.9674 |
| test | 3226 | 0.9712 | 0.972 | 0.9932 | 0.9823 | 0.0227 | 0.9547 | 0.989 |
| test_context | 206 | 0.8738 | 0.8949 | 0.9417 | 0.8981 | 0.0536 | 0.932 | 0.901 |
| test_context_visible | 167 | 0.9641 | 0.9618 | 1.0 | 0.982 | 0.0367 | 0.988 | 0.9636 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9797 | 0.9732 | 0.9764 |
| strawberry_lygus_damage | 157 | 0.9618 | 0.9934 | 0.9773 |
| strawberry_aphids | 201 | 0.9104 | 0.9433 | 0.9266 |
| strawberry_thrips | 205 | 0.9463 | 0.9749 | 0.9604 |
| strawberry_whiteflies | 285 | 0.9825 | 0.9622 | 0.9722 |
| strawberry_spotted_wing_drosophila | 141 | 0.9929 | 1.0 | 0.9964 |
| strawberry_slug_snail_damage | 120 | 0.9833 | 0.9516 | 0.9672 |
| strawberry_earwig_damage | 107 | 0.9907 | 1.0 | 0.9953 |
| strawberry_leafrollers | 172 | 0.9302 | 0.9357 | 0.9329 |
| strawberry_armyworms | 91 | 0.989 | 0.9278 | 0.9574 |
| strawberry_cutworms | 105 | 0.9619 | 0.9619 | 0.9619 |
| strawberry_corn_earworm | 108 | 0.963 | 0.9455 | 0.9541 |
| strawberry_loopers | 130 | 0.9846 | 0.9697 | 0.9771 |
| strawberry_root_weevils | 259 | 0.9537 | 0.996 | 0.9744 |
| strawberry_spittlebugs | 156 | 0.9872 | 0.9809 | 0.984 |
| strawberry_pillbugs_sowbugs | 190 | 0.9684 | 0.984 | 0.9761 |
| strawberry_other_invertebrate | 198 | 0.9949 | 0.9381 | 0.9657 |
| strawberry_healthy | 104 | 0.9904 | 0.981 | 0.9856 |
| strawberry_not_invertebrate | 349 | 0.9971 | 0.9971 | 0.9971 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8784 | 0.9701 | 0.922 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.9333 | 0.875 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.8 | 0.8889 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.75 | 0.75 | 0.75 |
| strawberry_cutworms | 8 | 0.875 | 1.0 | 0.9333 |
| strawberry_corn_earworm | 12 | 0.9167 | 0.8462 | 0.88 |
| strawberry_loopers | 8 | 1.0 | 0.8889 | 0.9412 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.9231 | 1.0 | 0.96 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 1.0 | 0.8571 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.9148, 'core': 0.9785, 'extended': 0.9688, 'dataset': 0.9971}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9636}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.962}, 'nymph': {'images': 117, 'accuracy': 0.9573}, 'unknown': {'images': 2062, 'accuracy': 0.9762}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.968}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9971}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
