# Unsupported photos — `20261025-010852_bioclip2_k3_bioclip_ft_large_aux` (τ = 0.2461)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 30% | 28 | whiteflies 15, spider_mite 10, not_invertebrate 2, aphids 1 |
| B_off_topic_reed_gall_mite | 179 | 94% | 11 | corn_earworm 4, leafrollers 2, spittlebugs 1, slug_snail_damage 1 |
| C_lookalike_non_target_caterpillars | 31 | 23% | 24 | loopers 11, armyworms 8, cutworms 3, leafrollers 2 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.989 | 0.959 | 90% | 51% | 87% |
| 0.6 | 0.981 | 0.963 | 78% | 37% | 84% |
| 0.7 | 0.974 | 0.966 | 70% | 26% | 77% |
| 0.74 | 0.962 | 0.97 | 62% | 21% | 77% |
| 0.8 | 0.952 | 0.973 | 57% | 16% | 71% |
| 0.85 | 0.941 | 0.977 | 55% | 13% | 61% |
| 0.9 | 0.93 | 0.979 | 48% | 10% | 48% |
| 0.95 | 0.875 | 0.987 | 32% | 4% | 29% |

τ = 0.2461 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
