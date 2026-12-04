# Unsupported photos — `20261024-140202_convnext_288` (τ = 0.7251)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 35% | 26 | spider_mite 11, aphids 7, whiteflies 4, loopers 1 |
| B_off_topic_reed_gall_mite | 179 | 57% | 77 | leafrollers 26, loopers 18, corn_earworm 9, root_weevils 7 |
| C_lookalike_non_target_caterpillars | 31 | 13% | 27 | loopers 14, armyworms 7, leafrollers 4, cutworms 2 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.974 | 0.932 | 85% | 71% | 94% |
| 0.6 | 0.963 | 0.939 | 78% | 59% | 90% |
| 0.7 | 0.944 | 0.948 | 65% | 44% | 87% |
| 0.74 | 0.934 | 0.952 | 62% | 40% | 87% |
| 0.8 | 0.922 | 0.958 | 60% | 34% | 81% |
| 0.85 | 0.908 | 0.964 | 50% | 30% | 77% |
| 0.9 | 0.877 | 0.973 | 40% | 17% | 74% |
| 0.95 | 0.76 | 0.985 | 12% | 6% | 36% |

τ = 0.7251 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
