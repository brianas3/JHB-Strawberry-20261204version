# Evaluation — `20261024-140208_convnext_small` (convnext_small)

Evaluated 2026-10-24T16:33:55.569164. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.891 (val ECE 0.0646 → 0.047)
- Abstention threshold τ = 0.7584: validation coverage 0.9279, accepted accuracy 0.95 (target 0.95)
- Blur threshold (Laplacian variance): 41.99

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2179 | 0.9133 | 0.9152 | 0.9518 | 0.9633 | 0.047 | 0.9275 | 0.9505 |
| test | 2873 | 0.9339 | 0.9329 | 0.9805 | 0.9621 | 0.0465 | 0.9325 | 0.9701 |
| test_context | 198 | 0.7525 | 0.8274 | 0.8939 | 0.8788 | 0.1288 | 0.8283 | 0.8415 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9595 | 0.882 | 0.9191 |
| strawberry_lygus_damage | 141 | 0.9291 | 0.9562 | 0.9424 |
| strawberry_aphids | 197 | 0.8477 | 0.8653 | 0.8564 |
| strawberry_thrips | 205 | 0.9268 | 0.9268 | 0.9268 |
| strawberry_whiteflies | 194 | 0.866 | 0.9492 | 0.9057 |
| strawberry_spotted_wing_drosophila | 141 | 0.9574 | 0.9926 | 0.9747 |
| strawberry_slug_snail_damage | 120 | 0.9583 | 0.9274 | 0.9426 |
| strawberry_earwig_damage | 107 | 0.9813 | 0.9633 | 0.9722 |
| strawberry_leafrollers | 172 | 0.8663 | 0.8976 | 0.8817 |
| strawberry_armyworms | 90 | 0.9111 | 0.8817 | 0.8962 |
| strawberry_cutworms | 105 | 0.9143 | 0.9057 | 0.91 |
| strawberry_corn_earworm | 108 | 0.9537 | 0.8729 | 0.9115 |
| strawberry_loopers | 130 | 0.9308 | 0.8897 | 0.9098 |
| strawberry_root_weevils | 259 | 0.9498 | 0.9685 | 0.9591 |
| strawberry_spittlebugs | 113 | 0.9115 | 0.9279 | 0.9196 |
| strawberry_pillbugs_sowbugs | 190 | 0.9684 | 0.9684 | 0.9684 |
| strawberry_healthy | 104 | 0.9712 | 0.9266 | 0.9484 |
| strawberry_not_invertebrate | 349 | 0.9885 | 0.9914 | 0.99 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8667 | 0.9286 | 0.8966 |
| strawberry_lygus_damage | 15 | 0.7333 | 0.9167 | 0.8148 |
| strawberry_aphids | 68 | 0.6912 | 0.9038 | 0.7833 |
| strawberry_thrips | 3 | 1.0 | 0.75 | 0.8571 |
| strawberry_whiteflies | 17 | 0.8235 | 0.4242 | 0.56 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 1.0 | 1.0 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 2 | 1.0 | 0.5 | 0.6667 |
| strawberry_cutworms | 8 | 0.5 | 1.0 | 0.6667 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.9091 | 0.8696 |
| strawberry_loopers | 8 | 0.875 | 0.875 | 0.875 |
| strawberry_root_weevils | 25 | 0.8 | 1.0 | 0.8889 |
| strawberry_spittlebugs | 13 | 0.5385 | 0.875 | 0.6667 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 1.0 | 0.8571 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0003, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8567, 'core': 0.9475, 'extended': 0.9209, 'dataset': 0.9885}

Test accuracy by source: {'inaturalist': {'images': 2524, 'accuracy': 0.9263}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9885}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3, 'strawberry_other_invertebrate': 198}
