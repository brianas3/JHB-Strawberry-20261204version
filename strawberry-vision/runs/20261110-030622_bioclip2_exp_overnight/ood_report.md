# Unsupported photos — `20261110-030622_bioclip2_exp_overnight` (τ = 0.2982)

Abstained = confidence below τ or rejected by the photo gate. Confidently assigned = the model named a supported class with confidence ≥ τ, i.e. the case a threshold cannot catch.

| set | photos | abstained | confidently assigned | most common confident labels |
|---|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 32% | 27 | spider_mite 14, whiteflies 12, not_invertebrate 1 |
| B_off_topic_reed_gall_mite | 179 | 92% | 14 | loopers 6, corn_earworm 3, slug_snail_damage 3, thrips 1 |
| C_lookalike_non_target_caterpillars | 31 | 29% | 22 | loopers 11, armyworms 11 |

## Threshold trade-off (validation coverage vs unsupported photos still labelled confidently)

| τ | val coverage | val accepted accuracy | A confident | B confident | C confident |
|---|---|---|---|---|---|
| 0.2982 | 1.0 | 0.951 | 100% | 84% | 100% |
| 0.5 | 0.993 | 0.955 | 85% | 59% | 90% |
| 0.6 | 0.985 | 0.96 | 75% | 46% | 87% |
| 0.7 | 0.975 | 0.963 | 70% | 36% | 84% |
| 0.74 | 0.973 | 0.965 | 65% | 34% | 84% |
| 0.8 | 0.967 | 0.968 | 65% | 27% | 81% |
| 0.85 | 0.961 | 0.972 | 65% | 24% | 74% |
| 0.9 | 0.95 | 0.979 | 55% | 18% | 68% |
| 0.95 | 0.919 | 0.988 | 35% | 6% | 42% |

The trade-off columns count softmax confidence ≥ τ only, before the familiarity gate; the table above is what the service answers (gate included). The card's τ is always one of the rows.

τ = 0.2982 is the validation choice (≥ 95% of accepted predictions correct). Raising τ trades coverage of supported pests for fewer confident labels on unsupported photos; the right point depends on JH's cost of a wrong spray recommendation versus an expert referral.
