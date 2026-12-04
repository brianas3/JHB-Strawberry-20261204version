# Unsupported photos — `20261024-232621_convnext_small_288_e1b_scale06` (τ = 0.8143)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 35% | 26 | whiteflies 18, spider_mite 5, aphids 1, not_invertebrate 1 |
| B_off_topic_reed_gall_mite | 179 | 85% | 27 | corn_earworm 11, loopers 7, leafrollers 2, healthy 2 |
| C_lookalike_non_target_caterpillars | 31 | 42% | 18 | loopers 11, leafrollers 4, armyworms 3 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.981 | 0.926 | 98% | 63% | 100% |
| 0.6 | 0.969 | 0.93 | 85% | 50% | 90% |
| 0.7 | 0.957 | 0.937 | 78% | 36% | 77% |
| 0.74 | 0.949 | 0.942 | 75% | 34% | 77% |
| 0.8 | 0.936 | 0.949 | 72% | 26% | 68% |
| 0.85 | 0.923 | 0.952 | 70% | 22% | 58% |
| 0.9 | 0.896 | 0.959 | 57% | 11% | 52% |
| 0.95 | 0.625 | 0.979 | 25% | 0% | 45% |

τ = 0.8143 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
