# Unsupported photos — `20261024-234512_convnext_small_384_e2_large384` (τ = 0.7175)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 48% | 21 | whiteflies 14, spider_mite 7 |
| B_off_topic_reed_gall_mite | 179 | 79% | 38 | corn_earworm 15, loopers 6, other_invertebrate 5, healthy 3 |
| C_lookalike_non_target_caterpillars | 31 | 29% | 22 | loopers 11, armyworms 6, leafrollers 5 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.985 | 0.934 | 82% | 63% | 90% |
| 0.6 | 0.967 | 0.944 | 72% | 54% | 87% |
| 0.7 | 0.952 | 0.948 | 65% | 45% | 77% |
| 0.74 | 0.944 | 0.952 | 52% | 42% | 74% |
| 0.8 | 0.928 | 0.961 | 50% | 40% | 71% |
| 0.85 | 0.915 | 0.965 | 48% | 36% | 64% |
| 0.9 | 0.894 | 0.972 | 40% | 25% | 55% |
| 0.95 | 0.81 | 0.986 | 32% | 9% | 45% |

τ = 0.7175 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
