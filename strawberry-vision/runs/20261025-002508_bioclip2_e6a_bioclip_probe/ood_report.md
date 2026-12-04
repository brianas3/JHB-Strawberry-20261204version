# Unsupported photos — `20261025-002508_bioclip2_e6a_bioclip_probe` (τ = 0.3699)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 15% | 34 | spider_mite 20, whiteflies 9, aphids 3, not_invertebrate 2 |
| B_off_topic_reed_gall_mite | 179 | 97% | 6 | leafrollers 3, corn_earworm 2, aphids 1 |
| C_lookalike_non_target_caterpillars | 31 | 26% | 23 | loopers 11, armyworms 6, leafrollers 4, cutworms 2 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.969 | 0.96 | 85% | 54% | 77% |
| 0.6 | 0.95 | 0.968 | 60% | 38% | 61% |
| 0.7 | 0.922 | 0.978 | 48% | 24% | 48% |
| 0.74 | 0.91 | 0.98 | 40% | 20% | 45% |
| 0.8 | 0.89 | 0.987 | 38% | 16% | 36% |
| 0.85 | 0.869 | 0.99 | 38% | 10% | 36% |
| 0.9 | 0.838 | 0.994 | 30% | 6% | 29% |
| 0.95 | 0.778 | 0.998 | 15% | 1% | 19% |

τ = 0.3699 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
