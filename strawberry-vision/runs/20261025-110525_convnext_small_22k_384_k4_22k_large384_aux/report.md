# Evaluation — `20261025-110525_convnext_small_22k_384_k4_22k_large384_aux` (convnext_small_22k)

Evaluated 2026-10-25T11:31:13.996939. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.8662 (val ECE 0.0492 → 0.0268)
- Abstention threshold τ = 0.4698: validation coverage 0.9841, accepted accuracy 0.9504 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.9397 | 0.9442 | 0.9678 | 0.9813 | 0.0268 | 0.9479 | 0.9652 |
| test | 3226 | 0.9569 | 0.9581 | 0.9895 | 0.9733 | 0.0195 | 0.9513 | 0.9759 |
| test_context | 206 | 0.835 | 0.8322 | 0.9417 | 0.8981 | 0.0735 | 0.9175 | 0.8889 |
| test_context_visible | 167 | 0.9281 | 0.9042 | 1.0 | 0.9701 | 0.066 | 0.9521 | 0.956 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9662 | 0.947 | 0.9565 |
| strawberry_lygus_damage | 157 | 0.9682 | 0.962 | 0.9651 |
| strawberry_aphids | 201 | 0.8806 | 0.9465 | 0.9124 |
| strawberry_thrips | 205 | 0.961 | 0.9206 | 0.9403 |
| strawberry_whiteflies | 285 | 0.9509 | 0.9542 | 0.9525 |
| strawberry_spotted_wing_drosophila | 141 | 0.9716 | 0.9856 | 0.9786 |
| strawberry_slug_snail_damage | 120 | 0.9833 | 0.944 | 0.9633 |
| strawberry_earwig_damage | 107 | 0.9813 | 0.9813 | 0.9813 |
| strawberry_leafrollers | 172 | 0.8895 | 0.9162 | 0.9027 |
| strawberry_armyworms | 91 | 0.9341 | 0.9659 | 0.9497 |
| strawberry_cutworms | 105 | 0.9333 | 0.8991 | 0.9159 |
| strawberry_corn_earworm | 108 | 0.9815 | 0.9636 | 0.9725 |
| strawberry_loopers | 130 | 0.9769 | 0.927 | 0.9513 |
| strawberry_root_weevils | 259 | 0.9537 | 0.992 | 0.9724 |
| strawberry_spittlebugs | 156 | 0.9872 | 0.9686 | 0.9778 |
| strawberry_pillbugs_sowbugs | 190 | 0.9737 | 0.9893 | 0.9814 |
| strawberry_other_invertebrate | 198 | 0.9343 | 0.925 | 0.9296 |
| strawberry_healthy | 104 | 0.9904 | 0.9364 | 0.9626 |
| strawberry_not_invertebrate | 349 | 0.9857 | 0.9971 | 0.9914 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.7333 | 0.9167 | 0.8148 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8378 | 0.9538 | 0.8921 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.7368 | 0.7778 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 0.75 | 0.75 | 0.75 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.25 | 1.0 | 0.4 |
| strawberry_cutworms | 8 | 0.875 | 1.0 | 0.9333 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.7692 | 0.8 |
| strawberry_loopers | 8 | 1.0 | 0.8 | 0.8889 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.9231 | 1.0 | 0.96 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 1.0 | 0.8571 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8991, 'core': 0.9654, 'extended': 0.9522, 'dataset': 0.9857}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9704}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9389}, 'nymph': {'images': 117, 'accuracy': 0.9316}, 'unknown': {'images': 2062, 'accuracy': 0.9607}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9534}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9857}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
