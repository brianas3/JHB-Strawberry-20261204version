# Evaluation — `20261024-155129_convnext_288` (convnext)

Evaluated 2026-10-24T16:35:37.390389. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.842 (val ECE 0.0759 → 0.0421)
- Abstention threshold τ = 0.7637: validation coverage 0.9281, accepted accuracy 0.9502 (target 0.95)
- Blur threshold (Laplacian variance): 47.81

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2337 | 0.9148 | 0.9163 | 0.9589 | 0.9598 | 0.0421 | 0.9277 | 0.9502 |
| test | 3071 | 0.9313 | 0.9332 | 0.9792 | 0.9538 | 0.0354 | 0.928 | 0.966 |
| test_context | 198 | 0.8081 | 0.8164 | 0.9091 | 0.8939 | 0.0949 | 0.8182 | 0.8642 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9527 | 0.865 | 0.9068 |
| strawberry_lygus_damage | 141 | 0.9078 | 0.9624 | 0.9343 |
| strawberry_aphids | 197 | 0.8528 | 0.875 | 0.8638 |
| strawberry_thrips | 205 | 0.9268 | 0.9645 | 0.9453 |
| strawberry_whiteflies | 194 | 0.8557 | 0.9326 | 0.8925 |
| strawberry_spotted_wing_drosophila | 141 | 0.9433 | 0.9433 | 0.9433 |
| strawberry_slug_snail_damage | 120 | 0.9667 | 0.9206 | 0.9431 |
| strawberry_earwig_damage | 107 | 0.9813 | 0.9633 | 0.9722 |
| strawberry_leafrollers | 172 | 0.8721 | 0.9091 | 0.8902 |
| strawberry_armyworms | 90 | 0.9333 | 0.913 | 0.9231 |
| strawberry_cutworms | 105 | 0.9524 | 0.8929 | 0.9217 |
| strawberry_corn_earworm | 108 | 0.9722 | 0.913 | 0.9417 |
| strawberry_loopers | 130 | 0.9 | 0.9286 | 0.9141 |
| strawberry_root_weevils | 259 | 0.9151 | 0.9834 | 0.948 |
| strawberry_spittlebugs | 113 | 0.9469 | 0.9727 | 0.9596 |
| strawberry_pillbugs_sowbugs | 190 | 0.9737 | 0.9635 | 0.9686 |
| strawberry_other_invertebrate | 198 | 0.9192 | 0.8089 | 0.8605 |
| strawberry_healthy | 104 | 0.9712 | 0.9352 | 0.9528 |
| strawberry_not_invertebrate | 349 | 0.9885 | 0.9971 | 0.9928 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8667 | 0.9286 | 0.8966 |
| strawberry_lygus_damage | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_aphids | 68 | 0.7647 | 0.8525 | 0.8062 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.5 | 0.6222 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 1.0 | 1.0 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 2 | 0.0 | None | 0.0 |
| strawberry_cutworms | 8 | 0.875 | 0.875 | 0.875 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.9091 | 0.8696 |
| strawberry_loopers | 8 | 1.0 | 1.0 | 1.0 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.6923 | 1.0 | 0.8182 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 0.75 | 0.75 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0003, 'test_context': 0.0051}

Test accuracy by taxon tier: {'context': 0.8567, 'core': 0.947, 'extended': 0.9102, 'dataset': 0.9885}

Test accuracy by source: {'inaturalist': {'images': 2722, 'accuracy': 0.924}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9885}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
