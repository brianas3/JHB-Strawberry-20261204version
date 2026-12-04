# Unsupported photos — `20261025-004145_convnext_small_22k_384_k1_22k_large384` (τ = 0.5945)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 45% | 22 | whiteflies 15, spider_mite 4, not_invertebrate 2, aphids 1 |
| B_off_topic_reed_gall_mite | 179 | 89% | 20 | loopers 12, corn_earworm 5, healthy 1, thrips 1 |
| C_lookalike_non_target_caterpillars | 31 | 23% | 24 | loopers 13, armyworms 6, leafrollers 3, slug_snail_damage 1 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.984 | 0.946 | 85% | 48% | 97% |
| 0.6 | 0.971 | 0.951 | 70% | 37% | 87% |
| 0.7 | 0.954 | 0.958 | 55% | 28% | 77% |
| 0.74 | 0.944 | 0.962 | 52% | 24% | 74% |
| 0.8 | 0.932 | 0.968 | 45% | 18% | 71% |
| 0.85 | 0.919 | 0.973 | 45% | 14% | 64% |
| 0.9 | 0.895 | 0.982 | 45% | 10% | 61% |
| 0.95 | 0.819 | 0.99 | 25% | 4% | 45% |

τ = 0.5945 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
