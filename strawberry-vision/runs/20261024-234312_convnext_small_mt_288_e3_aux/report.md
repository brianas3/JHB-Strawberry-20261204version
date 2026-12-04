# Evaluation — `20261024-234312_convnext_small_mt_288_e3_aux` (convnext_small_mt)

Evaluated 2026-10-25T10:59:23.392001. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.8186 (val ECE 0.0684 → 0.0322)
- Abstention threshold τ = 0.5902: validation coverage 0.9511, accepted accuracy 0.9503 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9206 | 0.9206 | 0.9613 | 0.9621 | 0.0322 | 0.9328 | 0.9564 |
| test | 3226 | 0.938 | 0.9392 | 0.9811 | 0.9585 | 0.0256 | 0.9399 | 0.967 |
| test_context | 206 | 0.8398 | 0.8385 | 0.9272 | 0.9175 | 0.0676 | 0.8883 | 0.9071 |
| test_context_visible | 167 | 0.9281 | 0.9236 | 0.982 | 0.982 | 0.0529 | 0.9401 | 0.9618 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9392 | 0.9267 | 0.9329 |
| strawberry_lygus_damage | 157 | 0.9236 | 0.9416 | 0.9325 |
| strawberry_aphids | 201 | 0.8308 | 0.8653 | 0.8477 |
| strawberry_thrips | 205 | 0.922 | 0.9594 | 0.9403 |
| strawberry_whiteflies | 285 | 0.9404 | 0.9241 | 0.9322 |
| strawberry_spotted_wing_drosophila | 141 | 0.9504 | 0.9853 | 0.9675 |
| strawberry_slug_snail_damage | 120 | 0.9833 | 0.9147 | 0.9478 |
| strawberry_earwig_damage | 107 | 0.9813 | 0.9375 | 0.9589 |
| strawberry_leafrollers | 172 | 0.8721 | 0.9259 | 0.8982 |
| strawberry_armyworms | 91 | 0.9451 | 0.9247 | 0.9348 |
| strawberry_cutworms | 105 | 0.9238 | 0.9065 | 0.9151 |
| strawberry_corn_earworm | 108 | 0.963 | 0.9369 | 0.9498 |
| strawberry_loopers | 130 | 0.9462 | 0.9318 | 0.9389 |
| strawberry_root_weevils | 259 | 0.9305 | 0.9918 | 0.9602 |
| strawberry_spittlebugs | 156 | 0.9359 | 0.9419 | 0.9389 |
| strawberry_pillbugs_sowbugs | 190 | 0.9579 | 0.9785 | 0.9681 |
| strawberry_other_invertebrate | 198 | 0.9394 | 0.8611 | 0.8986 |
| strawberry_healthy | 104 | 0.9712 | 0.886 | 0.9266 |
| strawberry_not_invertebrate | 349 | 0.9885 | 0.9971 | 0.9928 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.7333 | 0.9167 | 0.8148 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8514 | 0.9545 | 0.9 |
| strawberry_thrips | 3 | 1.0 | 0.75 | 0.8571 |
| strawberry_whiteflies | 17 | 0.8235 | 0.6667 | 0.7368 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.8 | 0.8889 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.5 | 0.6667 | 0.5714 |
| strawberry_cutworms | 8 | 0.75 | 1.0 | 0.8571 |
| strawberry_corn_earworm | 12 | 0.75 | 0.8182 | 0.7826 |
| strawberry_loopers | 8 | 1.0 | 0.6667 | 0.8 |
| strawberry_root_weevils | 25 | 0.88 | 1.0 | 0.9362 |
| strawberry_spittlebugs | 13 | 0.9231 | 1.0 | 0.96 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 1.0 | 0.6667 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0003, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8612, 'core': 0.9485, 'extended': 0.9288, 'dataset': 0.9885}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9408}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9241}, 'nymph': {'images': 117, 'accuracy': 0.8718}, 'unknown': {'images': 2062, 'accuracy': 0.9452}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9319}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9885}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
