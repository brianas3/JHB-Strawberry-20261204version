# Evaluation — `20261024-234512_convnext_small_384_e2_large384` (convnext_small)

Evaluated 2026-10-25T10:56:36.650670. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.854 (val ECE 0.0671 → 0.0376)
- Abstention threshold τ = 0.7175: validation coverage 0.9479, accepted accuracy 0.9502 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.923 | 0.9256 | 0.9638 | 0.9666 | 0.0376 | 0.9287 | 0.9575 |
| test | 3226 | 0.9454 | 0.9468 | 0.9826 | 0.9625 | 0.0308 | 0.9299 | 0.977 |
| test_context | 206 | 0.8301 | 0.7815 | 0.9223 | 0.9175 | 0.0913 | 0.8883 | 0.8798 |
| test_context_visible | 167 | 0.9042 | 0.8309 | 0.988 | 0.976 | 0.0389 | 0.9521 | 0.9308 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9595 | 0.9281 | 0.9435 |
| strawberry_lygus_damage | 157 | 0.949 | 0.9803 | 0.9644 |
| strawberry_aphids | 201 | 0.8557 | 0.8958 | 0.8753 |
| strawberry_thrips | 205 | 0.9366 | 0.9552 | 0.9458 |
| strawberry_whiteflies | 285 | 0.9263 | 0.9706 | 0.9479 |
| strawberry_spotted_wing_drosophila | 141 | 0.9645 | 0.9927 | 0.9784 |
| strawberry_slug_snail_damage | 120 | 0.9583 | 0.9274 | 0.9426 |
| strawberry_earwig_damage | 107 | 0.9626 | 0.9904 | 0.9763 |
| strawberry_leafrollers | 172 | 0.907 | 0.8764 | 0.8914 |
| strawberry_armyworms | 91 | 0.9451 | 0.9247 | 0.9348 |
| strawberry_cutworms | 105 | 0.9429 | 0.9429 | 0.9429 |
| strawberry_corn_earworm | 108 | 0.963 | 0.9369 | 0.9498 |
| strawberry_loopers | 130 | 0.9385 | 0.9242 | 0.9313 |
| strawberry_root_weevils | 259 | 0.9459 | 0.98 | 0.9627 |
| strawberry_spittlebugs | 156 | 0.9551 | 0.9739 | 0.9644 |
| strawberry_pillbugs_sowbugs | 190 | 0.9632 | 0.9839 | 0.9734 |
| strawberry_other_invertebrate | 198 | 0.9394 | 0.8455 | 0.89 |
| strawberry_healthy | 104 | 0.9904 | 0.8803 | 0.9321 |
| strawberry_not_invertebrate | 349 | 0.9857 | 0.9942 | 0.9899 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8667 | 0.9286 | 0.8966 |
| strawberry_lygus_damage | 15 | 0.8 | 0.9231 | 0.8571 |
| strawberry_aphids | 74 | 0.8378 | 0.9688 | 0.8986 |
| strawberry_thrips | 3 | 1.0 | 0.75 | 0.8571 |
| strawberry_whiteflies | 17 | 0.8235 | 0.6364 | 0.7179 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 1.0 | 1.0 |
| strawberry_earwig_damage | 1 | 0.0 | None | 0.0 |
| strawberry_leafrollers | 4 | 0.5 | 1.0 | 0.6667 |
| strawberry_cutworms | 8 | 0.625 | 0.8333 | 0.7143 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.9091 | 0.8696 |
| strawberry_loopers | 8 | 1.0 | 0.8 | 0.8889 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.8462 | 1.0 | 0.9167 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 1.0 | 0.8571 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0009, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8833, 'core': 0.9537, 'extended': 0.9386, 'dataset': 0.9857}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9544}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9356}, 'nymph': {'images': 117, 'accuracy': 0.8974}, 'unknown': {'images': 2062, 'accuracy': 0.9491}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9406}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9857}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
