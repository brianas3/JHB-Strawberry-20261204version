# Evaluation — `20261024-232944_convnext_small_288_e1a_pad06` (convnext_small)

Evaluated 2026-10-25T10:50:39.081973. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.9296 (val ECE 0.0513 → 0.068)
- Abstention threshold τ = 0.889: validation coverage 0.8143, accepted accuracy 0.95 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.8693 | 0.8971 | 0.9572 | 0.9121 | 0.068 | 0.8115 | 0.9503 |
| test | 3226 | 0.8968 | 0.9136 | 0.9743 | 0.9194 | 0.0583 | 0.8413 | 0.9654 |
| test_context | 206 | 0.7864 | 0.7844 | 0.9078 | 0.8641 | 0.0941 | 0.7136 | 0.9116 |
| test_context_visible | 167 | 0.8623 | 0.8663 | 0.9701 | 0.9281 | 0.0785 | 0.7725 | 0.9767 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9257 | 0.8839 | 0.9043 |
| strawberry_lygus_damage | 157 | 0.9172 | 0.9351 | 0.926 |
| strawberry_aphids | 201 | 0.7761 | 0.8571 | 0.8146 |
| strawberry_thrips | 205 | 0.9415 | 0.9279 | 0.9346 |
| strawberry_whiteflies | 285 | 0.9158 | 0.8969 | 0.9062 |
| strawberry_spotted_wing_drosophila | 141 | 0.9504 | 0.964 | 0.9571 |
| strawberry_slug_snail_damage | 120 | 0.9667 | 0.9134 | 0.9393 |
| strawberry_earwig_damage | 107 | 0.972 | 0.9286 | 0.9498 |
| strawberry_leafrollers | 172 | 0.843 | 0.8529 | 0.848 |
| strawberry_armyworms | 91 | 0.9341 | 0.9341 | 0.9341 |
| strawberry_cutworms | 105 | 0.9238 | 0.9065 | 0.9151 |
| strawberry_corn_earworm | 108 | 0.9537 | 0.8879 | 0.9196 |
| strawberry_loopers | 130 | 0.9462 | 0.9179 | 0.9318 |
| strawberry_root_weevils | 259 | 0.9189 | 0.9675 | 0.9426 |
| strawberry_spittlebugs | 156 | 0.9423 | 0.8855 | 0.913 |
| strawberry_pillbugs_sowbugs | 190 | 0.9474 | 0.973 | 0.96 |
| strawberry_other_invertebrate | 198 | 0.8687 | 0.8269 | 0.8473 |
| strawberry_healthy | 104 | 0.9808 | 0.573 | 0.7234 |
| strawberry_not_invertebrate | 349 | 0.7335 | 0.9961 | 0.8449 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 0.9231 | 0.8571 |
| strawberry_lygus_damage | 15 | 0.7333 | 0.8462 | 0.7857 |
| strawberry_aphids | 74 | 0.7838 | 0.9508 | 0.8593 |
| strawberry_thrips | 3 | 0.6667 | 1.0 | 0.8 |
| strawberry_whiteflies | 17 | 0.8824 | 0.5556 | 0.6818 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 0.75 | 1.0 | 0.8571 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.5 | 1.0 | 0.6667 |
| strawberry_cutworms | 8 | 0.75 | 0.75 | 0.75 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.8333 | 0.8333 |
| strawberry_loopers | 8 | 1.0 | 1.0 | 1.0 |
| strawberry_root_weevils | 25 | 0.72 | 1.0 | 0.8372 |
| strawberry_spittlebugs | 13 | 0.8462 | 0.7857 | 0.8148 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 1.0 | 0.6667 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0006, 'test_context': 0.0049}

Test accuracy by taxon tier: {'context': 0.8328, 'core': 0.9289, 'extended': 0.924, 'dataset': 0.7335}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9317}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9125}, 'nymph': {'images': 117, 'accuracy': 0.8718}, 'unknown': {'images': 2062, 'accuracy': 0.886}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9166}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.7335}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
