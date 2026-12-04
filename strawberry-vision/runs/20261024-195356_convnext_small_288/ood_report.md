# Unsupported photos — `20261024-195356_convnext_small_288` (τ = 0.6964)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 15% | 34 | whiteflies 23, spider_mite 6, loopers 2, aphids 1 |
| B_off_topic_reed_gall_mite | 179 | 55% | 81 | leafrollers 44, corn_earworm 11, loopers 11, slug_snail_damage 4 |
| C_lookalike_non_target_caterpillars | 31 | 19% | 25 | loopers 12, armyworms 8, leafrollers 4, other_invertebrate 1 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.973 | 0.935 | 92% | 68% | 94% |
| 0.6 | 0.962 | 0.94 | 85% | 58% | 87% |
| 0.7 | 0.942 | 0.951 | 85% | 45% | 81% |
| 0.74 | 0.937 | 0.952 | 80% | 40% | 81% |
| 0.8 | 0.928 | 0.954 | 72% | 31% | 77% |
| 0.85 | 0.915 | 0.961 | 62% | 24% | 71% |
| 0.9 | 0.885 | 0.971 | 42% | 17% | 61% |
| 0.95 | 0.779 | 0.981 | 28% | 8% | 48% |

τ = 0.6964 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
