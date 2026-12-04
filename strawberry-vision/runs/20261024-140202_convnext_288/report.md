# Evaluation — `20261024-140202_convnext_288` (convnext)

Evaluated 2026-10-24T16:34:45.502020. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.842 (val ECE 0.0795 → 0.0462)
- Abstention threshold τ = 0.7251: validation coverage 0.9394, accepted accuracy 0.9502 (target 0.95)
- Blur threshold (Laplacian variance): 41.99

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2179 | 0.9174 | 0.9205 | 0.9596 | 0.9642 | 0.0462 | 0.9394 | 0.9502 |
| test | 2873 | 0.938 | 0.9361 | 0.9809 | 0.9621 | 0.0348 | 0.944 | 0.9642 |
| test_context | 198 | 0.798 | 0.7979 | 0.9091 | 0.904 | 0.146 | 0.8889 | 0.8239 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9257 | 0.9073 | 0.9164 |
| strawberry_lygus_damage | 141 | 0.9291 | 0.9776 | 0.9527 |
| strawberry_aphids | 197 | 0.8579 | 0.845 | 0.8514 |
| strawberry_thrips | 205 | 0.9171 | 0.9641 | 0.94 |
| strawberry_whiteflies | 194 | 0.9124 | 0.9316 | 0.9219 |
| strawberry_spotted_wing_drosophila | 141 | 0.9645 | 0.9645 | 0.9645 |
| strawberry_slug_snail_damage | 120 | 0.9667 | 0.8788 | 0.9206 |
| strawberry_earwig_damage | 107 | 0.9533 | 0.9027 | 0.9273 |
| strawberry_leafrollers | 172 | 0.8779 | 0.9096 | 0.8935 |
| strawberry_armyworms | 90 | 0.9222 | 0.9432 | 0.9326 |
| strawberry_cutworms | 105 | 0.9048 | 0.8962 | 0.9005 |
| strawberry_corn_earworm | 108 | 0.963 | 0.9369 | 0.9498 |
| strawberry_loopers | 130 | 0.9462 | 0.9179 | 0.9318 |
| strawberry_root_weevils | 259 | 0.9498 | 0.9685 | 0.9591 |
| strawberry_spittlebugs | 113 | 0.9381 | 0.955 | 0.9464 |
| strawberry_pillbugs_sowbugs | 190 | 0.9632 | 0.9581 | 0.9606 |
| strawberry_healthy | 104 | 0.9615 | 0.9615 | 0.9615 |
| strawberry_not_invertebrate | 349 | 0.9971 | 0.9886 | 0.9929 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.7333 | 0.9167 | 0.8148 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 68 | 0.7647 | 0.8814 | 0.8189 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.4828 | 0.6087 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 0.75 | 0.8571 |
| strawberry_slug_snail_damage | 4 | 1.0 | 1.0 | 1.0 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 2 | 0.0 | 0.0 | 0.0 |
| strawberry_cutworms | 8 | 0.625 | 0.8333 | 0.7143 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.9091 | 0.8696 |
| strawberry_loopers | 8 | 1.0 | 0.8 | 0.8889 |
| strawberry_root_weevils | 25 | 0.88 | 1.0 | 0.9362 |
| strawberry_spittlebugs | 13 | 0.6923 | 1.0 | 0.8182 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 1.0 | 0.8571 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8822, 'core': 0.9498, 'extended': 0.9187, 'dataset': 0.9971}

Test accuracy by source: {'inaturalist': {'images': 2524, 'accuracy': 0.9299}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9971}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3, 'strawberry_other_invertebrate': 198}
