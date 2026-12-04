# Unsupported photos — `20261024-231534_convnext_small_288_c0` (τ = 0.8034)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 48% | 21 | whiteflies 12, spider_mite 6, aphids 1, not_invertebrate 1 |
| B_off_topic_reed_gall_mite | 179 | 83% | 31 | corn_earworm 15, loopers 8, leafrollers 3, cutworms 2 |
| C_lookalike_non_target_caterpillars | 31 | 32% | 21 | loopers 13, armyworms 6, leafrollers 2 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.98 | 0.928 | 85% | 56% | 87% |
| 0.6 | 0.968 | 0.934 | 80% | 46% | 84% |
| 0.7 | 0.952 | 0.944 | 75% | 35% | 77% |
| 0.74 | 0.946 | 0.948 | 70% | 33% | 77% |
| 0.8 | 0.934 | 0.95 | 62% | 26% | 71% |
| 0.85 | 0.912 | 0.962 | 60% | 21% | 68% |
| 0.9 | 0.887 | 0.971 | 48% | 11% | 61% |
| 0.95 | 0.711 | 0.987 | 18% | 3% | 26% |

τ = 0.8034 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
