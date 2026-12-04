# Evaluation — `20261024-195356_convnext_small_288` (convnext_small)

Evaluated 2026-10-24T20:14:09.390980. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.8785 (val ECE 0.0664 → 0.0393)
- Abstention threshold τ = 0.6964: validation coverage 0.9436, accepted accuracy 0.9503 (target 0.95)
- Blur threshold (Laplacian variance): 38.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2410 | 0.9162 | 0.9178 | 0.961 | 0.9631 | 0.0393 | 0.9432 | 0.9503 |
| test | 3162 | 0.9371 | 0.9371 | 0.981 | 0.9583 | 0.0385 | 0.9519 | 0.9645 |
| test_context | 198 | 0.7727 | 0.8127 | 0.8939 | 0.8939 | 0.1155 | 0.8485 | 0.8393 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9189 | 0.9252 | 0.922 |
| strawberry_lygus_damage | 141 | 0.922 | 0.9774 | 0.9489 |
| strawberry_aphids | 197 | 0.8426 | 0.8925 | 0.8668 |
| strawberry_thrips | 205 | 0.9366 | 0.9505 | 0.9435 |
| strawberry_whiteflies | 285 | 0.9474 | 0.9 | 0.9231 |
| strawberry_spotted_wing_drosophila | 141 | 0.9574 | 0.9854 | 0.9712 |
| strawberry_slug_snail_damage | 120 | 0.9667 | 0.8992 | 0.9317 |
| strawberry_earwig_damage | 107 | 0.9907 | 0.9725 | 0.9815 |
| strawberry_leafrollers | 172 | 0.907 | 0.8764 | 0.8914 |
| strawberry_armyworms | 90 | 0.9111 | 0.9111 | 0.9111 |
| strawberry_cutworms | 105 | 0.9333 | 0.8991 | 0.9159 |
| strawberry_corn_earworm | 108 | 0.9352 | 0.9266 | 0.9309 |
| strawberry_loopers | 130 | 0.9385 | 0.9313 | 0.9349 |
| strawberry_root_weevils | 259 | 0.9537 | 0.9686 | 0.9611 |
| strawberry_spittlebugs | 113 | 0.9381 | 0.955 | 0.9464 |
| strawberry_pillbugs_sowbugs | 190 | 0.9684 | 0.984 | 0.9761 |
| strawberry_other_invertebrate | 198 | 0.904 | 0.8905 | 0.8972 |
| strawberry_healthy | 104 | 0.9712 | 0.9182 | 0.9439 |
| strawberry_not_invertebrate | 349 | 0.9628 | 0.9941 | 0.9782 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.7333 | 0.9167 | 0.8148 |
| strawberry_lygus_damage | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_aphids | 68 | 0.7353 | 0.9091 | 0.813 |
| strawberry_thrips | 3 | 1.0 | 0.5 | 0.6667 |
| strawberry_whiteflies | 17 | 0.8235 | 0.4242 | 0.56 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.6667 | 0.8 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 2 | 0.5 | 0.5 | 0.5 |
| strawberry_cutworms | 8 | 0.75 | 1.0 | 0.8571 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.9091 | 0.8696 |
| strawberry_loopers | 8 | 1.0 | 0.6667 | 0.8 |
| strawberry_root_weevils | 25 | 0.88 | 1.0 | 0.9362 |
| strawberry_spittlebugs | 13 | 0.3846 | 1.0 | 0.5556 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 1.0 | 0.8571 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0003, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8694, 'core': 0.9457, 'extended': 0.9366, 'dataset': 0.9628}

Test accuracy by source: {'inaturalist': {'images': 2813, 'accuracy': 0.9339}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9628}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
