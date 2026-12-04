# Evaluation — `20261025-104644_convnext_small_288_e1a_pad` (convnext_small)

Evaluated 2026-10-25T11:04:50.969190. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.9037 (val ECE 0.0623 → 0.0516)
- Abstention threshold τ = 0.8321: validation coverage 0.9019, accepted accuracy 0.9503 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.8998 | 0.9036 | 0.9544 | 0.9467 | 0.0516 | 0.8945 | 0.9531 |
| test | 3226 | 0.9194 | 0.9232 | 0.9749 | 0.9458 | 0.0492 | 0.9051 | 0.9637 |
| test_context | 206 | 0.7864 | 0.8001 | 0.8932 | 0.8835 | 0.1059 | 0.7864 | 0.8704 |
| test_context_visible | 167 | 0.8683 | 0.8835 | 0.9641 | 0.9581 | 0.0716 | 0.8623 | 0.9167 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9324 | 0.8679 | 0.899 |
| strawberry_lygus_damage | 157 | 0.9172 | 0.9412 | 0.929 |
| strawberry_aphids | 201 | 0.801 | 0.8519 | 0.8256 |
| strawberry_thrips | 205 | 0.9317 | 0.9272 | 0.9294 |
| strawberry_whiteflies | 285 | 0.9263 | 0.8949 | 0.9103 |
| strawberry_spotted_wing_drosophila | 141 | 0.9645 | 0.9784 | 0.9714 |
| strawberry_slug_snail_damage | 120 | 0.9667 | 0.928 | 0.9469 |
| strawberry_earwig_damage | 107 | 0.9813 | 0.9633 | 0.9722 |
| strawberry_leafrollers | 172 | 0.8488 | 0.8902 | 0.869 |
| strawberry_armyworms | 91 | 0.9231 | 0.9333 | 0.9282 |
| strawberry_cutworms | 105 | 0.8857 | 0.8774 | 0.8815 |
| strawberry_corn_earworm | 108 | 0.9444 | 0.9027 | 0.9231 |
| strawberry_loopers | 130 | 0.9231 | 0.9302 | 0.9266 |
| strawberry_root_weevils | 259 | 0.9228 | 0.956 | 0.9391 |
| strawberry_spittlebugs | 156 | 0.9359 | 0.9542 | 0.945 |
| strawberry_pillbugs_sowbugs | 190 | 0.9579 | 0.9529 | 0.9554 |
| strawberry_other_invertebrate | 198 | 0.8636 | 0.8636 | 0.8636 |
| strawberry_healthy | 104 | 0.9808 | 0.7846 | 0.8718 |
| strawberry_not_invertebrate | 349 | 0.9341 | 0.9969 | 0.9645 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_lygus_damage | 15 | 0.8 | 0.9231 | 0.8571 |
| strawberry_aphids | 74 | 0.7703 | 0.9661 | 0.8571 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.5 | 0.6222 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.8 | 0.8889 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.25 | 1.0 | 0.4 |
| strawberry_cutworms | 8 | 0.625 | 1.0 | 0.7692 |
| strawberry_corn_earworm | 12 | 0.75 | 0.8182 | 0.7826 |
| strawberry_loopers | 8 | 1.0 | 0.8889 | 0.9412 |
| strawberry_root_weevils | 25 | 0.76 | 1.0 | 0.8636 |
| strawberry_spittlebugs | 13 | 0.9231 | 0.8571 | 0.8889 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 0.6667 | 0.5714 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0006, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8391, 'core': 0.9322, 'extended': 0.9201, 'dataset': 0.9341}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9294}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.8993}, 'nymph': {'images': 117, 'accuracy': 0.8547}, 'unknown': {'images': 2062, 'accuracy': 0.9268}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9176}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9341}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
