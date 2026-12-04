# Evaluation — `20261024-135520_convnext` (convnext)

Evaluated 2026-10-24T16:33:11.112661. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.8186 (val ECE 0.0763 → 0.0463)
- Abstention threshold τ = 0.7226: validation coverage 0.9151, accepted accuracy 0.9504 (target 0.95)
- Blur threshold (Laplacian variance): 41.99

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2179 | 0.9055 | 0.909 | 0.9536 | 0.9578 | 0.0463 | 0.9151 | 0.9504 |
| test | 2873 | 0.9241 | 0.9233 | 0.9763 | 0.9527 | 0.0345 | 0.9286 | 0.9633 |
| test_context | 198 | 0.7576 | 0.762 | 0.8939 | 0.8636 | 0.1026 | 0.803 | 0.8302 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9257 | 0.8616 | 0.8925 |
| strawberry_lygus_damage | 141 | 0.9007 | 0.927 | 0.9137 |
| strawberry_aphids | 197 | 0.8426 | 0.8426 | 0.8426 |
| strawberry_thrips | 205 | 0.9366 | 0.9552 | 0.9458 |
| strawberry_whiteflies | 194 | 0.8402 | 0.976 | 0.903 |
| strawberry_spotted_wing_drosophila | 141 | 0.9362 | 0.9706 | 0.9531 |
| strawberry_slug_snail_damage | 120 | 0.95 | 0.9048 | 0.9268 |
| strawberry_earwig_damage | 107 | 0.9907 | 0.9298 | 0.9593 |
| strawberry_leafrollers | 172 | 0.8547 | 0.8802 | 0.8673 |
| strawberry_armyworms | 90 | 0.9111 | 0.8913 | 0.9011 |
| strawberry_cutworms | 105 | 0.9048 | 0.8796 | 0.892 |
| strawberry_corn_earworm | 108 | 0.9444 | 0.887 | 0.9148 |
| strawberry_loopers | 130 | 0.9077 | 0.8551 | 0.8806 |
| strawberry_root_weevils | 259 | 0.9305 | 0.9797 | 0.9545 |
| strawberry_spittlebugs | 113 | 0.9381 | 0.8908 | 0.9138 |
| strawberry_pillbugs_sowbugs | 190 | 0.9526 | 0.9577 | 0.9551 |
| strawberry_healthy | 104 | 0.9615 | 0.885 | 0.9217 |
| strawberry_not_invertebrate | 349 | 0.9914 | 0.9914 | 0.9914 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 0.9231 | 0.8571 |
| strawberry_lygus_damage | 15 | 0.7333 | 1.0 | 0.8462 |
| strawberry_aphids | 68 | 0.7353 | 0.9091 | 0.813 |
| strawberry_thrips | 3 | 1.0 | 0.6 | 0.75 |
| strawberry_whiteflies | 17 | 0.8235 | 0.5185 | 0.6364 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.6667 | 0.8 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 2 | 0.0 | None | 0.0 |
| strawberry_cutworms | 8 | 0.75 | 0.75 | 0.75 |
| strawberry_corn_earworm | 12 | 0.75 | 0.8182 | 0.7826 |
| strawberry_loopers | 8 | 1.0 | 0.6667 | 0.8 |
| strawberry_root_weevils | 25 | 0.8 | 1.0 | 0.8889 |
| strawberry_spittlebugs | 13 | 0.5385 | 0.7778 | 0.6364 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 0.6667 | 0.5714 |

Photo gate (too small / too blurry) would reject these shares of valid held-out photos: {'test': 0.0003, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.8408, 'core': 0.9373, 'extended': 0.9091, 'dataset': 0.9914}

Test accuracy by source: {'inaturalist': {'images': 2524, 'accuracy': 0.9148}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9914}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3, 'strawberry_other_invertebrate': 198}
