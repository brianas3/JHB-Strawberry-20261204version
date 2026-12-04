# Evaluation — `20261024-232621_convnext_small_288_e1b_scale06` (convnext_small)

Evaluated 2026-10-25T10:52:58.051015. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.9037 (val ECE 0.0534 → 0.0352)
- Abstention threshold τ = 0.8143: validation coverage 0.9328, accepted accuracy 0.9502 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9133 | 0.9165 | 0.9572 | 0.9564 | 0.0352 | 0.921 | 0.954 |
| test | 3226 | 0.9278 | 0.9308 | 0.9833 | 0.9495 | 0.0525 | 0.9154 | 0.9685 |
| test_context | 206 | 0.8252 | 0.8285 | 0.9175 | 0.9272 | 0.0859 | 0.8544 | 0.892 |
| test_context_visible | 167 | 0.9042 | 0.9076 | 0.982 | 0.982 | 0.0651 | 0.8922 | 0.9597 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9189 | 0.9444 | 0.9315 |
| strawberry_lygus_damage | 157 | 0.9299 | 0.9733 | 0.9511 |
| strawberry_aphids | 201 | 0.8209 | 0.8376 | 0.8291 |
| strawberry_thrips | 205 | 0.9366 | 0.9366 | 0.9366 |
| strawberry_whiteflies | 285 | 0.9368 | 0.89 | 0.9128 |
| strawberry_spotted_wing_drosophila | 141 | 0.9645 | 0.9784 | 0.9714 |
| strawberry_slug_snail_damage | 120 | 0.975 | 0.9141 | 0.9435 |
| strawberry_earwig_damage | 107 | 0.9626 | 0.9717 | 0.9671 |
| strawberry_leafrollers | 172 | 0.8488 | 0.8957 | 0.8716 |
| strawberry_armyworms | 91 | 0.9231 | 0.9231 | 0.9231 |
| strawberry_cutworms | 105 | 0.9143 | 0.9231 | 0.9187 |
| strawberry_corn_earworm | 108 | 0.9537 | 0.945 | 0.9493 |
| strawberry_loopers | 130 | 0.9154 | 0.9297 | 0.9225 |
| strawberry_root_weevils | 259 | 0.9459 | 0.9684 | 0.957 |
| strawberry_spittlebugs | 156 | 0.9487 | 0.9487 | 0.9487 |
| strawberry_pillbugs_sowbugs | 190 | 0.9526 | 0.9837 | 0.9679 |
| strawberry_other_invertebrate | 198 | 0.9192 | 0.8465 | 0.8814 |
| strawberry_healthy | 104 | 0.9904 | 0.8047 | 0.8879 |
| strawberry_not_invertebrate | 349 | 0.9284 | 0.9939 | 0.96 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 0.9231 | 0.8571 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8243 | 0.9683 | 0.8905 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8824 | 0.5556 | 0.6818 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.6667 | 0.8 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.5 | 0.6667 | 0.5714 |
| strawberry_cutworms | 8 | 0.625 | 1.0 | 0.7692 |
| strawberry_corn_earworm | 12 | 0.6667 | 0.8 | 0.7273 |
| strawberry_loopers | 8 | 1.0 | 0.7273 | 0.8421 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.9231 | 0.9231 | 0.9231 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 1.0 | 0.6667 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0006, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8738, 'core': 0.9446, 'extended': 0.9191, 'dataset': 0.9284}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9476}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9043}, 'nymph': {'images': 117, 'accuracy': 0.8889}, 'unknown': {'images': 2062, 'accuracy': 0.9326}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9277}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9284}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
