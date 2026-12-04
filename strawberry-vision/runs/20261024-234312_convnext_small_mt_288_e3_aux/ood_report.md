# Unsupported photos — `20261024-234312_convnext_small_mt_288_e3_aux` (τ = 0.5902)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 35% | 26 | whiteflies 17, spider_mite 8, healthy 1 |
| B_off_topic_reed_gall_mite | 179 | 84% | 29 | corn_earworm 12, leafrollers 3, cutworms 3, loopers 3 |
| C_lookalike_non_target_caterpillars | 31 | 29% | 22 | loopers 12, armyworms 8, leafrollers 2 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.5 | 0.97 | 0.941 | 80% | 44% | 81% |
| 0.6 | 0.95 | 0.951 | 72% | 32% | 81% |
| 0.7 | 0.932 | 0.959 | 70% | 25% | 71% |
| 0.74 | 0.923 | 0.963 | 70% | 21% | 71% |
| 0.8 | 0.91 | 0.968 | 65% | 16% | 68% |
| 0.85 | 0.892 | 0.973 | 52% | 12% | 61% |
| 0.9 | 0.864 | 0.981 | 40% | 7% | 55% |
| 0.95 | 0.793 | 0.99 | 22% | 2% | 19% |

τ = 0.5902 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
