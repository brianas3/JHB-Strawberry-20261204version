# Unsupported photos — `20261024-232944_convnext_small_288_e1a_pad06` (τ = 0.889)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 45% | 22 | spider_mite 11, whiteflies 9, not_invertebrate 1, healthy 1 |
| B_off_topic_reed_gall_mite | 179 | 85% | 27 | leafrollers 13, loopers 5, slug_snail_damage 3, earwig_damage 1 |
| C_lookalike_non_target_caterpillars | 31 | 39% | 19 | loopers 9, armyworms 8, leafrollers 2 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.965 | 0.889 | 95% | 68% | 90% |
| 0.6 | 0.939 | 0.904 | 85% | 56% | 87% |
| 0.7 | 0.914 | 0.915 | 72% | 45% | 81% |
| 0.74 | 0.905 | 0.919 | 70% | 42% | 81% |
| 0.8 | 0.881 | 0.927 | 68% | 34% | 71% |
| 0.85 | 0.848 | 0.938 | 60% | 22% | 64% |
| 0.9 | 0.799 | 0.952 | 52% | 14% | 55% |
| 0.95 | 0.187 | 0.978 | 8% | 2% | 3% |

τ = 0.889 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
