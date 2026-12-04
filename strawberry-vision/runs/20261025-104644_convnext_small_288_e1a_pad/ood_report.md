# Unsupported photos — `20261025-104644_convnext_small_288_e1a_pad` (τ = 0.8321)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 32% | 27 | whiteflies 14, spider_mite 11, not_invertebrate 1, healthy 1 |
| B_off_topic_reed_gall_mite | 179 | 79% | 37 | leafrollers 8, slug_snail_damage 6, loopers 6, root_weevils 6 |
| C_lookalike_non_target_caterpillars | 31 | 23% | 24 | loopers 12, armyworms 8, leafrollers 4 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.974 | 0.917 | 92% | 62% | 90% |
| 0.6 | 0.956 | 0.927 | 85% | 52% | 87% |
| 0.7 | 0.94 | 0.935 | 80% | 41% | 84% |
| 0.74 | 0.932 | 0.937 | 78% | 38% | 84% |
| 0.8 | 0.916 | 0.944 | 70% | 28% | 77% |
| 0.85 | 0.892 | 0.953 | 57% | 25% | 77% |
| 0.9 | 0.863 | 0.964 | 50% | 16% | 68% |
| 0.95 | 0.614 | 0.983 | 15% | 6% | 39% |

τ = 0.8321 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
