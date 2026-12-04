# Unsupported photos — `20261025-110525_convnext_small_22k_384_k4_22k_large384_aux` (τ = 0.4698)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 25% | 30 | whiteflies 16, spider_mite 11, aphids 1, not_invertebrate 1 |
| B_off_topic_reed_gall_mite | 179 | 90% | 18 | corn_earworm 11, root_weevils 2, cutworms 2, healthy 1 |
| C_lookalike_non_target_caterpillars | 31 | 29% | 22 | loopers 12, armyworms 6, leafrollers 3, cutworms 1 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.981 | 0.951 | 100% | 48% | 81% |
| 0.6 | 0.97 | 0.959 | 90% | 36% | 74% |
| 0.7 | 0.956 | 0.963 | 75% | 28% | 68% |
| 0.74 | 0.947 | 0.966 | 70% | 22% | 68% |
| 0.8 | 0.935 | 0.97 | 65% | 18% | 58% |
| 0.85 | 0.921 | 0.975 | 62% | 11% | 55% |
| 0.9 | 0.898 | 0.982 | 55% | 6% | 52% |
| 0.95 | 0.841 | 0.988 | 32% | 2% | 36% |

τ = 0.4698 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
