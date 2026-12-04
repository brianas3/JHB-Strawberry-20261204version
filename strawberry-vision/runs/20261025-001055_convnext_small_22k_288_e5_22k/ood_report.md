# Unsupported photos — `20261025-001055_convnext_small_22k_288_e5_22k` (τ = 0.5799)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 30% | 28 | whiteflies 14, spider_mite 12, not_invertebrate 1, healthy 1 |
| B_off_topic_reed_gall_mite | 179 | 86% | 26 | corn_earworm 12, loopers 6, slug_snail_damage 2, healthy 2 |
| C_lookalike_non_target_caterpillars | 31 | 26% | 23 | loopers 11, armyworms 5, leafrollers 5, cutworms 2 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.981 | 0.945 | 98% | 56% | 97% |
| 0.6 | 0.972 | 0.951 | 92% | 47% | 90% |
| 0.7 | 0.958 | 0.957 | 85% | 40% | 81% |
| 0.74 | 0.953 | 0.959 | 75% | 34% | 81% |
| 0.8 | 0.938 | 0.966 | 72% | 28% | 77% |
| 0.85 | 0.923 | 0.971 | 65% | 24% | 71% |
| 0.9 | 0.902 | 0.978 | 42% | 14% | 61% |
| 0.95 | 0.838 | 0.986 | 30% | 7% | 42% |

τ = 0.5799 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
