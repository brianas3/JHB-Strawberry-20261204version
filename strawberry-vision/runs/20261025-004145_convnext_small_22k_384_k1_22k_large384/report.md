# Evaluation — `20261025-004145_convnext_small_22k_384_k1_22k_large384` (convnext_small_22k)

Evaluated 2026-10-25T01:07:54.449664. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.9037 (val ECE 0.045 → 0.0314)
- Abstention threshold τ = 0.5945: validation coverage 0.9723, accepted accuracy 0.9502 (target 0.95)
- Blur threshold (Laplacian variance): 35.29

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9361 | 0.9393 | 0.9654 | 0.9772 | 0.0314 | 0.9385 | 0.961 |
| test | 3226 | 0.9501 | 0.9507 | 0.9876 | 0.969 | 0.0298 | 0.9414 | 0.9756 |
| test_context | 206 | 0.8398 | 0.8857 | 0.932 | 0.9078 | 0.0818 | 0.9272 | 0.8691 |
| test_context_visible | 167 | 0.9281 | 0.9531 | 0.988 | 0.982 | 0.0352 | 0.976 | 0.9325 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9459 | 0.9396 | 0.9428 |
| strawberry_lygus_damage | 157 | 0.9682 | 0.9383 | 0.953 |
| strawberry_aphids | 201 | 0.8905 | 0.9086 | 0.8995 |
| strawberry_thrips | 205 | 0.9561 | 0.9378 | 0.9469 |
| strawberry_whiteflies | 285 | 0.9404 | 0.9504 | 0.9453 |
| strawberry_spotted_wing_drosophila | 141 | 0.9858 | 0.9789 | 0.9823 |
| strawberry_slug_snail_damage | 120 | 0.9833 | 0.944 | 0.9633 |
| strawberry_earwig_damage | 107 | 0.9813 | 0.9633 | 0.9722 |
| strawberry_leafrollers | 172 | 0.8721 | 0.9146 | 0.8929 |
| strawberry_armyworms | 91 | 0.9341 | 0.9239 | 0.929 |
| strawberry_cutworms | 105 | 0.9143 | 0.932 | 0.9231 |
| strawberry_corn_earworm | 108 | 0.963 | 0.9455 | 0.9541 |
| strawberry_loopers | 130 | 0.9692 | 0.8873 | 0.9265 |
| strawberry_root_weevils | 259 | 0.9614 | 0.992 | 0.9765 |
| strawberry_spittlebugs | 156 | 0.9615 | 0.9554 | 0.9585 |
| strawberry_pillbugs_sowbugs | 190 | 0.9632 | 0.9892 | 0.976 |
| strawberry_other_invertebrate | 198 | 0.8939 | 0.9365 | 0.9147 |
| strawberry_healthy | 104 | 0.9904 | 0.9196 | 0.9537 |
| strawberry_not_invertebrate | 349 | 0.9885 | 0.9971 | 0.9928 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 0.9231 | 0.8571 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8243 | 0.9839 | 0.8971 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.6667 | 0.7368 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 1.0 | 1.0 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 1.0 | 1.0 | 1.0 |
| strawberry_cutworms | 8 | 0.875 | 1.0 | 0.9333 |
| strawberry_corn_earworm | 12 | 0.5833 | 1.0 | 0.7368 |
| strawberry_loopers | 8 | 1.0 | 0.5714 | 0.7273 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.9231 | 1.0 | 0.96 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 0.75 | 0.75 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0133, 'test_context': 0.0243}

Test accuracy by taxon tier: {'context': 0.8991, 'core': 0.9544, 'extended': 0.9464, 'dataset': 0.9885}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9681}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9257}, 'nymph': {'images': 117, 'accuracy': 0.8974}, 'unknown': {'images': 2062, 'accuracy': 0.9564}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9454}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9885}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
