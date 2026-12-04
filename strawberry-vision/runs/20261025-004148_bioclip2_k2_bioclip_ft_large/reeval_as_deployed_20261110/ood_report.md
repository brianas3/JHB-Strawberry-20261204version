# Unsupported photos — `20261025-004148_bioclip2_k2_bioclip_ft_large` (τ = 0.1981)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 35% | 26 | spider_mite 10, whiteflies 10, aphids 5, healthy 1 |
| B_off_topic_reed_gall_mite | 179 | 95% | 9 | slug_snail_damage 4, loopers 4, cutworms 1 |
| C_lookalike_non_target_caterpillars | 31 | 42% | 18 | loopers 10, armyworms 8 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.1981 | 1.0 | 0.95 | 100% | 92% | 100% |
| 0.5 | 0.991 | 0.955 | 90% | 42% | 94% |
| 0.6 | 0.982 | 0.959 | 80% | 36% | 87% |
| 0.7 | 0.974 | 0.964 | 80% | 26% | 77% |
| 0.74 | 0.971 | 0.965 | 75% | 24% | 74% |
| 0.8 | 0.964 | 0.968 | 62% | 20% | 68% |
| 0.85 | 0.956 | 0.97 | 55% | 16% | 64% |
| 0.9 | 0.946 | 0.974 | 50% | 11% | 58% |
| 0.95 | 0.908 | 0.983 | 48% | 7% | 36% |

τ = 0.1981 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
