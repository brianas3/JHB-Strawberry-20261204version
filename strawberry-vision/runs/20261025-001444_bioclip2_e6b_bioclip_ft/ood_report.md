# Unsupported photos — `20261025-001444_bioclip2_e6b_bioclip_ft` (τ = 0.3656)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 38% | 25 | spider_mite 12, whiteflies 11, aphids 1, healthy 1 |
| B_off_topic_reed_gall_mite | 179 | 88% | 22 | loopers 9, slug_snail_damage 4, corn_earworm 3, armyworms 2 |
| C_lookalike_non_target_caterpillars | 31 | 36% | 20 | loopers 10, armyworms 9, cutworms 1 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.989 | 0.955 | 80% | 57% | 84% |
| 0.6 | 0.983 | 0.957 | 72% | 48% | 77% |
| 0.7 | 0.974 | 0.963 | 57% | 40% | 77% |
| 0.74 | 0.971 | 0.965 | 57% | 38% | 68% |
| 0.8 | 0.965 | 0.967 | 57% | 28% | 64% |
| 0.85 | 0.954 | 0.971 | 52% | 20% | 64% |
| 0.9 | 0.943 | 0.975 | 42% | 15% | 64% |
| 0.95 | 0.906 | 0.982 | 30% | 6% | 58% |

τ = 0.3656 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
