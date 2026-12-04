# Unsupported photos — `20261024-155133_convnext_small_288` (τ = 0.822)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 55% | 18 | spider_mite 11, whiteflies 4, loopers 1, aphids 1 |
| B_off_topic_reed_gall_mite | 179 | 82% | 33 | corn_earworm 9, loopers 8, leafrollers 7, root_weevils 3 |
| C_lookalike_non_target_caterpillars | 31 | 36% | 20 | loopers 12, armyworms 4, leafrollers 3, corn_earworm 1 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.975 | 0.924 | 88% | 62% | 94% |
| 0.6 | 0.96 | 0.928 | 70% | 48% | 84% |
| 0.7 | 0.941 | 0.936 | 57% | 38% | 77% |
| 0.74 | 0.93 | 0.941 | 57% | 36% | 77% |
| 0.8 | 0.917 | 0.947 | 50% | 29% | 74% |
| 0.85 | 0.904 | 0.954 | 48% | 25% | 68% |
| 0.9 | 0.879 | 0.963 | 40% | 17% | 58% |
| 0.95 | 0.711 | 0.984 | 15% | 4% | 36% |

τ = 0.822 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
