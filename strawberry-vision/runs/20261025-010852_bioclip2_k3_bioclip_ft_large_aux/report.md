# Evaluation — `20261025-010852_bioclip2_k3_bioclip_ft_large_aux` (bioclip2)

Evaluated 2026-10-25T11:45:23.152781. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.752 (val ECE 0.0841 → 0.0127)
- Abstention threshold τ = 0.2461: validation coverage 1.0, accepted accuracy 0.9524 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9524 | 0.9552 | 0.976 | 0.9898 | 0.0127 | 0.9499 | 0.9786 |
| test | 3226 | 0.9737 | 0.9738 | 0.9929 | 0.9842 | 0.0194 | 0.9653 | 0.9881 |
| test_context | 206 | 0.8738 | 0.8787 | 0.9417 | 0.9126 | 0.0558 | 0.932 | 0.8958 |
| test_context_visible | 167 | 0.9401 | 0.933 | 1.0 | 0.976 | 0.0457 | 0.9701 | 0.9444 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9797 | 0.9797 | 0.9797 |
| strawberry_lygus_damage | 157 | 0.9682 | 0.9806 | 0.9744 |
| strawberry_aphids | 201 | 0.8955 | 0.9375 | 0.916 |
| strawberry_thrips | 205 | 0.9756 | 0.9662 | 0.9709 |
| strawberry_whiteflies | 285 | 0.9789 | 0.9789 | 0.9789 |
| strawberry_spotted_wing_drosophila | 141 | 0.9929 | 0.9929 | 0.9929 |
| strawberry_slug_snail_damage | 120 | 0.9917 | 0.9444 | 0.9675 |
| strawberry_earwig_damage | 107 | 0.9907 | 1.0 | 0.9953 |
| strawberry_leafrollers | 172 | 0.9593 | 0.9483 | 0.9538 |
| strawberry_armyworms | 91 | 0.978 | 0.9674 | 0.9727 |
| strawberry_cutworms | 105 | 0.9619 | 0.9439 | 0.9528 |
| strawberry_corn_earworm | 108 | 0.9444 | 0.9444 | 0.9444 |
| strawberry_loopers | 130 | 0.9846 | 0.9624 | 0.9734 |
| strawberry_root_weevils | 259 | 0.9575 | 1.0 | 0.9783 |
| strawberry_spittlebugs | 156 | 0.9808 | 0.9871 | 0.9839 |
| strawberry_pillbugs_sowbugs | 190 | 0.9947 | 0.9793 | 0.9869 |
| strawberry_other_invertebrate | 198 | 0.9798 | 0.9604 | 0.97 |
| strawberry_healthy | 104 | 0.9904 | 0.981 | 0.9856 |
| strawberry_not_invertebrate | 349 | 0.9971 | 0.9971 | 0.9971 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.9333 | 1.0 | 0.9655 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8784 | 0.9848 | 0.9286 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.8235 | 0.8235 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 0.75 | 1.0 | 0.8571 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.75 | 0.75 | 0.75 |
| strawberry_cutworms | 8 | 0.875 | 1.0 | 0.9333 |
| strawberry_corn_earworm | 12 | 0.75 | 0.9 | 0.8182 |
| strawberry_loopers | 8 | 1.0 | 0.7273 | 0.8421 |
| strawberry_root_weevils | 25 | 0.88 | 1.0 | 0.9362 |
| strawberry_spittlebugs | 13 | 0.9231 | 1.0 | 0.96 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 0.75 | 0.75 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.9148, 'core': 0.9785, 'extended': 0.9766, 'dataset': 0.9971}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9749}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9653}, 'nymph': {'images': 117, 'accuracy': 0.9231}, 'unknown': {'images': 2062, 'accuracy': 0.9787}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9708}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9971}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
