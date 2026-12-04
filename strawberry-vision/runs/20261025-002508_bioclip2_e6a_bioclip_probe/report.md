# Evaluation — `20261025-002508_bioclip2_e6a_bioclip_probe` (bioclip2)

Evaluated 2026-10-25T11:07:54.541984. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.6622 (val ECE 0.1059 → 0.0134)
- Abstention threshold τ = 0.3699: validation coverage 0.989, accepted accuracy 0.9502 (target 0.95)
- Blur threshold (Laplacian variance): 54.61

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2456 | 0.945 | 0.9504 | 0.9695 | 0.987 | 0.0134 | 0.9418 | 0.9572 |
| test | 3226 | 0.9647 | 0.9661 | 0.9929 | 0.9792 | 0.0209 | 0.9436 | 0.9793 |
| test_context | 206 | 0.8447 | 0.8411 | 0.932 | 0.8835 | 0.064 | 0.932 | 0.849 |
| test_context_visible | 167 | 0.9341 | 0.9097 | 0.994 | 0.9641 | 0.0323 | 0.9581 | 0.9313 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9797 | 0.9236 | 0.9508 |
| strawberry_lygus_damage | 157 | 0.9809 | 0.9935 | 0.9872 |
| strawberry_aphids | 201 | 0.9254 | 0.9588 | 0.9418 |
| strawberry_thrips | 205 | 0.9463 | 0.951 | 0.9487 |
| strawberry_whiteflies | 285 | 0.9509 | 0.9783 | 0.9644 |
| strawberry_spotted_wing_drosophila | 141 | 0.9929 | 0.9722 | 0.9825 |
| strawberry_slug_snail_damage | 120 | 1.0 | 0.9756 | 0.9877 |
| strawberry_earwig_damage | 107 | 0.9907 | 1.0 | 0.9953 |
| strawberry_leafrollers | 172 | 0.9186 | 0.924 | 0.9213 |
| strawberry_armyworms | 91 | 0.956 | 0.8969 | 0.9255 |
| strawberry_cutworms | 105 | 0.9429 | 0.9519 | 0.9474 |
| strawberry_corn_earworm | 108 | 0.9444 | 0.9107 | 0.9273 |
| strawberry_loopers | 130 | 0.9846 | 0.9624 | 0.9734 |
| strawberry_root_weevils | 259 | 0.9614 | 1.0 | 0.9803 |
| strawberry_spittlebugs | 156 | 0.9744 | 0.9744 | 0.9744 |
| strawberry_pillbugs_sowbugs | 190 | 0.9737 | 0.9893 | 0.9814 |
| strawberry_other_invertebrate | 198 | 0.9747 | 0.9461 | 0.9602 |
| strawberry_healthy | 104 | 0.9808 | 0.9273 | 0.9533 |
| strawberry_not_invertebrate | 349 | 0.9771 | 0.9942 | 0.9855 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.6667 | 1.0 | 0.8 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8378 | 0.9841 | 0.9051 |
| strawberry_thrips | 3 | 0.3333 | 1.0 | 0.5 |
| strawberry_whiteflies | 17 | 0.8235 | 0.7368 | 0.7778 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 0.75 | 1.0 | 0.8571 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 1.0 | 0.6667 | 0.8 |
| strawberry_cutworms | 8 | 0.875 | 1.0 | 0.9333 |
| strawberry_corn_earworm | 12 | 0.8333 | 1.0 | 0.9091 |
| strawberry_loopers | 8 | 1.0 | 0.8 | 0.8889 |
| strawberry_root_weevils | 25 | 0.88 | 1.0 | 0.9362 |
| strawberry_spittlebugs | 13 | 1.0 | 0.9286 | 0.963 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 1.0 | 0.8571 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.9211, 'core': 0.9746, 'extended': 0.9591, 'dataset': 0.9771}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 439, 'accuracy': 0.9727}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 606, 'accuracy': 0.9472}, 'nymph': {'images': 117, 'accuracy': 0.9316}, 'unknown': {'images': 2062, 'accuracy': 0.9699}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 2877, 'accuracy': 0.9632}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9771}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
