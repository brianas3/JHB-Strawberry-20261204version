# Evaluation — `20261024-231534_convnext_small_288_c0` (convnext_small)

Evaluated 2026-10-25T10:48:25.107809. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.891 (val ECE 0.0703 → 0.0522)
- Abstention threshold τ = 0.8034: validation coverage 0.9332, accepted accuracy 0.9503 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9173 | 0.9172 | 0.9577 | 0.9601 | 0.0522 | 0.9214 | 0.9558 |
| test | 3226 | 0.9386 | 0.9394 | 0.9811 | 0.9594 | 0.0422 | 0.9151 | 0.9787 |
| test_context | 206 | 0.7961 | 0.7991 | 0.9126 | 0.9175 | 0.0893 | 0.835 | 0.9012 |
| test_context_visible | 167 | 0.8862 | 0.8861 | 0.9701 | 0.982 | 0.0896 | 0.8922 | 0.9396 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9122 | 0.9247 | 0.9184 |
| strawberry_lygus_damage | 157 | 0.9299 | 0.9799 | 0.9542 |
| strawberry_aphids | 201 | 0.8657 | 0.8657 | 0.8657 |
| strawberry_thrips | 205 | 0.9171 | 0.9447 | 0.9307 |
| strawberry_whiteflies | 285 | 0.9439 | 0.9181 | 0.9308 |
| strawberry_spotted_wing_drosophila | 141 | 0.9645 | 1.0 | 0.9819 |
| strawberry_slug_snail_damage | 120 | 0.9583 | 0.9426 | 0.9504 |
| strawberry_earwig_damage | 107 | 0.9907 | 0.955 | 0.9725 |
| strawberry_leafrollers | 172 | 0.8372 | 0.8889 | 0.8623 |
| strawberry_armyworms | 91 | 0.9231 | 0.9032 | 0.913 |
| strawberry_cutworms | 105 | 0.9524 | 0.9174 | 0.9346 |
| strawberry_corn_earworm | 108 | 0.963 | 0.9043 | 0.9327 |
| strawberry_loopers | 130 | 0.9462 | 0.9248 | 0.9354 |
| strawberry_root_weevils | 259 | 0.9382 | 0.972 | 0.9548 |
| strawberry_spittlebugs | 156 | 0.9295 | 0.9667 | 0.9477 |
| strawberry_pillbugs_sowbugs | 190 | 0.9737 | 0.9635 | 0.9686 |
| strawberry_other_invertebrate | 198 | 0.9394 | 0.8732 | 0.9051 |
| strawberry_healthy | 104 | 0.9808 | 0.9444 | 0.9623 |
| strawberry_not_invertebrate | 349 | 0.9828 | 0.9971 | 0.9899 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.7333 | 0.7857 | 0.7586 |
| strawberry_lygus_damage | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_aphids | 74 | 0.7838 | 0.9508 | 0.8593 |
| strawberry_thrips | 3 | 1.0 | 0.6 | 0.75 |
| strawberry_whiteflies | 17 | 0.8235 | 0.5385 | 0.6512 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.8 | 0.8889 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.25 | 0.5 | 0.3333 |
| strawberry_cutworms | 8 | 0.5 | 1.0 | 0.6667 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.7692 | 0.8 |
| strawberry_loopers | 8 | 1.0 | 0.8889 | 0.9412 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.9231 | 0.9231 | 0.9231 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 1.0 | 0.6667 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0009, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8675, 'core': 0.9524, 'extended': 0.925, 'dataset': 0.9828}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9499}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9158}, 'nymph': {'images': 117, 'accuracy': 0.8547}, 'unknown': {'images': 2062, 'accuracy': 0.9476}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9333}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9828}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
