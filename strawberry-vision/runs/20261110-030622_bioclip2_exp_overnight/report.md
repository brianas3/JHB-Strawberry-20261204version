# Evaluation — `20261110-030622_bioclip2_exp_overnight` (bioclip2)

Evaluated 2026-11-10T03:34:00.668842. Calibration and thresholds were chosen on **validation** only. Live-equivalent: photos decoded and gated as the /vision service does, fp16 familiarity bank, the card's rounded values.

- Temperature: 0.7736 (val ECE 0.0893 → 0.0227)
- Abstention threshold τ = 0.2982: validation coverage 1.0, accepted accuracy 0.9512 (target 0.95)
- Blur thresholds (Laplacian variance): soft below 32.29, rejected below 9.25
- Familiarity gate: {'k': 10, 'keep': 0.95, 'threshold': 0.7166}

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2707 | 0.9512 | 0.9514 | 0.9741 | 0.9849 | 0.0227 | 0.949 | 0.9708 |
| test | 3533 | 0.9745 | 0.9758 | 0.9926 | 0.9836 | 0.0204 | 0.953 | 0.9905 |
| test_context | 206 | 0.8592 | 0.8571 | 0.9369 | 0.8981 | 0.0879 | 0.9126 | 0.8936 |
| test_context_visible | 167 | 0.9581 | 0.9451 | 1.0 | 0.988 | 0.0285 | 0.9581 | 0.9688 |

Coverage at τ = the share the live service answers with a label (photo gate passed, confidence ≥ τ, familiar).

## What the live service answers

| split | accepted | abstained (→ expert) | rejected (retake) | accuracy of accepted | accepted-and-correct macro recall |
|---|---|---|---|---|---|
| val | 0.949 | 0.0495 | 0.0015 | 0.9708 | 0.9196 |
| test | 0.953 | 0.0464 | 0.0006 | 0.9905 | 0.9482 |
| test_context | 0.9126 | 0.0874 | 0.0 | 0.8936 | 0.7962 |

## test by label certainty and photographer overlap

| subset | images | accuracy | macro recall | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|
| label_status = dataset | 349 | 1.0 | 1.0 | 1.0 | 1.0 |
| label_status = needs_id | 162 | 0.8827 | 0.957 | 0.9136 | 0.9257 |
| label_status = research | 3022 | 0.9765 | 0.9774 | 0.9497 | 0.9927 |

## test_context by label certainty and photographer overlap

| subset | images | accuracy | macro recall | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|
| label_status = needs_id | 161 | 0.8447 | 0.8387 | 0.8944 | 0.8889 |
| label_status = research | 45 | 0.9111 | 0.8693 | 0.9778 | 0.9091 |
| without the 4 photos whose photographer has training photos | 202 | 0.8614 | 0.8735 | 0.9158 | 0.8973 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.973 | 0.973 | 0.973 |
| strawberry_lygus_damage | 161 | 0.9689 | 0.9873 | 0.9781 |
| strawberry_aphids | 253 | 0.917 | 0.9748 | 0.945 |
| strawberry_thrips | 205 | 0.9561 | 0.9703 | 0.9631 |
| strawberry_whiteflies | 285 | 0.9754 | 0.9653 | 0.9703 |
| strawberry_spotted_wing_drosophila | 142 | 0.993 | 1.0 | 0.9965 |
| strawberry_slug_snail_damage | 154 | 0.9935 | 0.9684 | 0.9808 |
| strawberry_earwig_damage | 126 | 0.9921 | 1.0 | 0.996 |
| strawberry_leafrollers | 172 | 0.9477 | 0.9314 | 0.9395 |
| strawberry_armyworms | 92 | 0.9783 | 0.9574 | 0.9677 |
| strawberry_cutworms | 105 | 0.9714 | 0.9533 | 0.9623 |
| strawberry_corn_earworm | 111 | 0.964 | 0.964 | 0.964 |
| strawberry_loopers | 130 | 0.9923 | 0.9699 | 0.981 |
| strawberry_root_weevils | 274 | 0.9599 | 0.985 | 0.9723 |
| strawberry_spittlebugs | 160 | 0.9875 | 0.9875 | 0.9875 |
| strawberry_pillbugs_sowbugs | 225 | 0.9911 | 0.9867 | 0.9889 |
| strawberry_other_invertebrate | 323 | 0.9783 | 0.9461 | 0.9619 |
| strawberry_healthy | 118 | 1.0 | 1.0 | 1.0 |
| strawberry_not_invertebrate | 349 | 1.0 | 0.9971 | 0.9986 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_lygus_damage | 15 | 0.9333 | 1.0 | 0.9655 |
| strawberry_aphids | 74 | 0.8649 | 0.9846 | 0.9209 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.8235 | 0.8235 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 0.75 | 1.0 | 0.8571 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.75 | 0.6 | 0.6667 |
| strawberry_cutworms | 8 | 0.875 | 1.0 | 0.9333 |
| strawberry_corn_earworm | 12 | 0.8333 | 0.9091 | 0.8696 |
| strawberry_loopers | 8 | 1.0 | 0.8 | 0.8889 |
| strawberry_root_weevils | 25 | 0.88 | 1.0 | 0.9362 |
| strawberry_spittlebugs | 13 | 0.8462 | 1.0 | 0.9167 |
| strawberry_pillbugs_sowbugs | 4 | 0.5 | 1.0 | 0.6667 |

Photo gate (too small / too blurry / soft and not confident or not familiar) rejects these shares of valid held-out photos: {'test': 0.0006, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.9243, 'core': 0.9818, 'extended': 0.9693, 'dataset': 1.0}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 478, 'accuracy': 0.9728}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 611, 'accuracy': 0.9689}, 'nymph': {'images': 117, 'accuracy': 0.9573}, 'unknown': {'images': 2325, 'accuracy': 0.9772}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 3184, 'accuracy': 0.9717}, 'kaggle_afzaal': {'images': 349, 'accuracy': 1.0}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
