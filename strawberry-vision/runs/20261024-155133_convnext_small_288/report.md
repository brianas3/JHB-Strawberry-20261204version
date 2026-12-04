# Evaluation — `20261024-155133_convnext_small_288` (convnext_small)

Evaluated 2026-10-25T01:43:05.533747. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.891 (val ECE 0.0634 → 0.0474)
- Abstention threshold τ = 0.822: validation coverage 0.9108, accepted accuracy 0.9504 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9076 | 0.9099 | 0.9572 | 0.9556 | 0.0474 | 0.9055 | 0.9519 |
| test | 3226 | 0.9256 | 0.9275 | 0.9792 | 0.9516 | 0.0476 | 0.9024 | 0.9698 |
| test_context | 206 | 0.7913 | 0.7872 | 0.9126 | 0.8883 | 0.0847 | 0.7767 | 0.8938 |
| test_context_visible | 167 | 0.8982 | 0.8837 | 0.976 | 0.9701 | 0.0369 | 0.8503 | 0.9507 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9392 | 0.9145 | 0.9267 |
| strawberry_lygus_damage | 157 | 0.8726 | 0.9716 | 0.9195 |
| strawberry_aphids | 201 | 0.8458 | 0.7391 | 0.7889 |
| strawberry_thrips | 205 | 0.9268 | 0.9314 | 0.9291 |
| strawberry_whiteflies | 285 | 0.8807 | 0.9436 | 0.9111 |
| strawberry_spotted_wing_drosophila | 141 | 0.9716 | 0.9716 | 0.9716 |
| strawberry_slug_snail_damage | 120 | 0.9583 | 0.9504 | 0.9544 |
| strawberry_earwig_damage | 107 | 0.9813 | 0.9722 | 0.9767 |
| strawberry_leafrollers | 172 | 0.907 | 0.9017 | 0.9043 |
| strawberry_armyworms | 91 | 0.9231 | 0.9333 | 0.9282 |
| strawberry_cutworms | 105 | 0.9619 | 0.8938 | 0.9266 |
| strawberry_corn_earworm | 108 | 0.9537 | 0.8957 | 0.9238 |
| strawberry_loopers | 130 | 0.9231 | 0.8633 | 0.8922 |
| strawberry_root_weevils | 259 | 0.9382 | 0.9798 | 0.9586 |
| strawberry_spittlebugs | 156 | 0.7821 | 0.9683 | 0.8652 |
| strawberry_pillbugs_sowbugs | 190 | 0.9737 | 0.9635 | 0.9686 |
| strawberry_other_invertebrate | 198 | 0.9141 | 0.8538 | 0.8829 |
| strawberry_healthy | 104 | 0.9808 | 0.9444 | 0.9623 |
| strawberry_not_invertebrate | 349 | 0.9885 | 0.9942 | 0.9914 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.7333 | 0.9167 | 0.8148 |
| strawberry_lygus_damage | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_aphids | 74 | 0.8514 | 0.9 | 0.875 |
| strawberry_thrips | 3 | 1.0 | 0.6 | 0.75 |
| strawberry_whiteflies | 17 | 0.8235 | 0.5385 | 0.6512 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.8 | 0.8889 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.5 | 0.6667 | 0.5714 |
| strawberry_cutworms | 8 | 0.625 | 1.0 | 0.7692 |
| strawberry_corn_earworm | 12 | 0.75 | 0.9 | 0.8182 |
| strawberry_loopers | 8 | 1.0 | 0.8889 | 0.9412 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.3846 | 1.0 | 0.5556 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 1.0 | 0.6667 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0012, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8549, 'core': 0.927, 'extended': 0.924, 'dataset': 0.9885}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9317}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9307}, 'nymph': {'images': 117, 'accuracy': 0.5641}, 'unknown': {'images': 2062, 'accuracy': 0.9433}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.918}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9885}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
