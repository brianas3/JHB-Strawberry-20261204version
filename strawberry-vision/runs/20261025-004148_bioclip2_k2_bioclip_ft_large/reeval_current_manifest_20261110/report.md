# Evaluation — `20261025-004148_bioclip2_k2_bioclip_ft_large` (bioclip2)

Evaluated 2026-11-10T01:40:37.793516. Calibration and thresholds were chosen on **validation** only. Live-equivalent: photos decoded and gated as the /vision service does, fp16 familiarity bank, the card's rounded values.

- Temperature: 0.7846 (val ECE 0.0781 → 0.0164)
- Abstention threshold τ = 0.2004: validation coverage 1.0, accepted accuracy 0.9516 (target 0.95)
- Blur thresholds (Laplacian variance): soft below 32.29, rejected below 9.25
- Familiarity gate: {'k': 10, 'keep': 0.95, 'threshold': 0.6992}

| split | images | accuracy | macro recall | top-3 | look-alike group accuracy | ECE | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|---|---|---|
| val | 2707 | 0.9516 | 0.9522 | 0.9752 | 0.9863 | 0.0164 | 0.949 | 0.9685 |
| test | 3533 | 0.9677 | 0.9698 | 0.9932 | 0.9799 | 0.0222 | 0.9502 | 0.9869 |
| test_context | 206 | 0.8738 | 0.8949 | 0.9417 | 0.8981 | 0.0568 | 0.932 | 0.901 |
| test_context_visible | 167 | 0.9641 | 0.9618 | 1.0 | 0.982 | 0.0329 | 0.988 | 0.9636 |

Coverage at τ = the share the live service answers with a label (photo gate passed, confidence ≥ τ, familiar).

## What the live service answers

| split | accepted | abstained (→ expert) | rejected (retake) | accuracy of accepted | accepted-and-correct macro recall |
|---|---|---|---|---|---|
| val | 0.949 | 0.0499 | 0.0011 | 0.9685 | 0.9183 |
| test | 0.9502 | 0.0495 | 0.0003 | 0.9869 | 0.9434 |
| test_context | 0.932 | 0.068 | 0.0 | 0.901 | 0.8451 |

## test by label certainty and photographer overlap

| subset | images | accuracy | macro recall | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|
| label_status = dataset | 349 | 0.9971 | 0.9971 | 1.0 | 0.9971 |
| label_status = needs_id | 162 | 0.8765 | 0.9515 | 0.9074 | 0.9252 |
| label_status = research | 3022 | 0.9692 | 0.9706 | 0.9467 | 0.9888 |

## test_context by label certainty and photographer overlap

| subset | images | accuracy | macro recall | coverage at τ | accuracy of accepted |
|---|---|---|---|---|---|
| label_status = needs_id | 161 | 0.8571 | 0.8521 | 0.9255 | 0.8859 |
| label_status = research | 45 | 0.9333 | 0.9574 | 0.9556 | 0.9535 |
| without the 4 photos whose photographer has training photos | 202 | 0.8762 | 0.9113 | 0.9307 | 0.9043 |

## Per class — test

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 148 | 0.9797 | 0.9732 | 0.9764 |
| strawberry_lygus_damage | 161 | 0.9627 | 0.9936 | 0.9779 |
| strawberry_aphids | 253 | 0.8656 | 0.9522 | 0.9068 |
| strawberry_thrips | 205 | 0.9463 | 0.9749 | 0.9604 |
| strawberry_whiteflies | 285 | 0.9825 | 0.9396 | 0.9605 |
| strawberry_spotted_wing_drosophila | 142 | 0.993 | 1.0 | 0.9965 |
| strawberry_slug_snail_damage | 154 | 0.987 | 0.956 | 0.9712 |
| strawberry_earwig_damage | 126 | 0.9921 | 1.0 | 0.996 |
| strawberry_leafrollers | 172 | 0.9302 | 0.9143 | 0.9222 |
| strawberry_armyworms | 92 | 0.9891 | 0.9286 | 0.9579 |
| strawberry_cutworms | 105 | 0.9619 | 0.9619 | 0.9619 |
| strawberry_corn_earworm | 111 | 0.964 | 0.9469 | 0.9554 |
| strawberry_loopers | 130 | 0.9846 | 0.9697 | 0.9771 |
| strawberry_root_weevils | 274 | 0.9562 | 0.985 | 0.9704 |
| strawberry_spittlebugs | 160 | 0.9875 | 0.9814 | 0.9844 |
| strawberry_pillbugs_sowbugs | 225 | 0.9733 | 0.9777 | 0.9755 |
| strawberry_other_invertebrate | 323 | 0.9814 | 0.9491 | 0.965 |
| strawberry_healthy | 118 | 0.9915 | 0.9832 | 0.9873 |
| strawberry_not_invertebrate | 349 | 0.9971 | 0.9971 | 0.9971 |

## Per class — test_context

| class | support | recall | precision | F1 |
|---|---|---|---|---|
| strawberry_spider_mite | 15 | 0.8 | 1.0 | 0.8889 |
| strawberry_lygus_damage | 15 | 0.8667 | 1.0 | 0.9286 |
| strawberry_aphids | 74 | 0.8784 | 0.9701 | 0.922 |
| strawberry_thrips | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_whiteflies | 17 | 0.8235 | 0.9333 | 0.875 |
| strawberry_spotted_wing_drosophila | 3 | 1.0 | 1.0 | 1.0 |
| strawberry_slug_snail_damage | 4 | 1.0 | 0.8 | 0.8889 |
| strawberry_earwig_damage | 1 | 1.0 | 1.0 | 1.0 |
| strawberry_leafrollers | 4 | 0.75 | 0.75 | 0.75 |
| strawberry_cutworms | 8 | 0.875 | 1.0 | 0.9333 |
| strawberry_corn_earworm | 12 | 0.9167 | 0.8462 | 0.88 |
| strawberry_loopers | 8 | 1.0 | 0.8889 | 0.9412 |
| strawberry_root_weevils | 25 | 0.84 | 1.0 | 0.913 |
| strawberry_spittlebugs | 13 | 0.9231 | 1.0 | 0.96 |
| strawberry_pillbugs_sowbugs | 4 | 0.75 | 1.0 | 0.8571 |

Photo gate (too small / too blurry / soft and not confident or not familiar) rejects these shares of valid held-out photos: {'test': 0.0003, 'test_context': 0.0}

Test accuracy by taxon tier: {'context': 0.9148, 'core': 0.9784, 'extended': 0.9566, 'dataset': 0.9971}

Test accuracy by life stage (iNaturalist annotation): {'adult': {'images': 478, 'accuracy': 0.9644}, 'egg': {'images': 2, 'accuracy': 1.0}, 'larva': {'images': 611, 'accuracy': 0.9624}, 'nymph': {'images': 117, 'accuracy': 0.9573}, 'unknown': {'images': 2325, 'accuracy': 0.9703}}

`test_context_visible` = test_context photos where the reviewer could see the pest itself (data/review/context_visibility.csv).

Test accuracy by source: {'inaturalist': {'images': 3184, 'accuracy': 0.9645}, 'kaggle_afzaal': {'images': 349, 'accuracy': 0.9971}}

Test images whose label the model does not have (too few training images): {'strawberry_cyclamen_mite': 3}
