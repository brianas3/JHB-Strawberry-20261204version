# Evaluation — `20261024-142625_baseline` (baseline)

Evaluated 2026-10-24T14:34:09.869477. Calibration and thresholds were chosen on **validation** only.

- Temperature: 0.8186 (val ECE 0.083 → 0.0302)
- Abstention threshold τ = 0.7726: validation coverage 0.1531, accepted accuracy 0.9511 (target 0.95)
- Blur threshold (Laplacian variance): 19.19

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2136 | 0.4466 | 0.385 | 0.6615 | 0.5684 | 0.0302 | 0.1531 | 0.9511 |
| test | 2884 | 0.4109 | 0.3818 | 0.6789 | 0.5482 | 0.0323 | 0.1051 | 0.901 |
| test_context | 223 | 0.1659 | 0.1721 | 0.4574 | 0.4529 | 0.1689 | 0.0448 | 0.1 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.5811 | 0.3981 | 0.4725 |
| strawberry_lygus_damage | 141 | 0.2837 | 0.354 | 0.315 |
| strawberry_aphids | 183 | 0.2186 | 0.3279 | 0.2623 |
| strawberry_thrips | 205 | 0.2488 | 0.3248 | 0.2818 |
| strawberry_whiteflies | 191 | 0.5393 | 0.4725 | 0.5037 |
| strawberry_spotted_wing_drosophila | 141 | 0.383 | 0.3 | 0.3364 |
| strawberry_slug_snail_damage | 124 | 0.121 | 0.2055 | 0.1523 |
| strawberry_earwig_damage | 107 | 0.2056 | 0.188 | 0.1964 |
| strawberry_leafrollers | 172 | 0.0291 | 0.2273 | 0.0515 |
| strawberry_armyworms | 90 | 0.2 | 0.1915 | 0.1957 |
| strawberry_cutworms | 143 | 0.3566 | 0.3517 | 0.3542 |
| strawberry_corn_earworm | 108 | 0.5 | 0.3017 | 0.3763 |
| strawberry_loopers | 131 | 0.2672 | 0.25 | 0.2583 |
| strawberry_root_weevils | 261 | 0.387 | 0.505 | 0.4382 |
| strawberry_spittlebugs | 113 | 0.3363 | 0.3304 | 0.3333 |
| strawberry_pillbugs_sowbugs | 190 | 0.5684 | 0.4355 | 0.4932 |
| strawberry_healthy | 87 | 0.8046 | 0.4667 | 0.5907 |
| strawberry_not_invertebrate | 349 | 0.8424 | 0.7443 | 0.7903 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.4 | 0.2609 | 0.3158 |
| strawberry_lygus_damage | 15 | 0.0 | 0.0 | 0.0 |
| strawberry_aphids | 68 | 0.1176 | 0.3333 | 0.1739 |
| strawberry_thrips | 3 | 0.0 | 0.0 | 0.0 |
| strawberry_whiteflies | 17 | 0.4706 | 0.2051 | 0.2857 |
| strawberry_spotted_wing_drosophila | 3 | 0.3333 | 0.0667 | 0.1111 |
| strawberry_slug_snail_damage | 4 | 0.0 | 0.0 | 0.0 |
| strawberry_earwig_damage | 2 | 0.0 | 0.0 | 0.0 |
| strawberry_leafrollers | 2 | 0.5 | 0.25 | 0.3333 |
| strawberry_cutworms | 32 | 0.2188 | 1.0 | 0.359 |
| strawberry_corn_earworm | 12 | 0.4167 | 0.3125 | 0.3571 |
| strawberry_loopers | 8 | 0.125 | 0.037 | 0.0571 |
| strawberry_root_weevils | 25 | 0.0 | 0.0 | 0.0 |
| strawberry_spittlebugs | 13 | 0.0 | 0.0 | 0.0 |
| strawberry_pillbugs_sowbugs | 4 | 0.0 | None | 0.0 |

Test accuracy by taxon tier: {'context': 0.3177, 'core': 0.3989, 'extended': 0.2977, 'dataset': 0.8424}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
