# End-to-end photo evaluation

Run 2026-11-09T20:01:44+00:00 against `http://127.0.0.1:8015` (tag `overnight_2026-11-10`): photo → vision service → /analyze → what the grower gets.

| Set | Photos | Correct | Referred (no advice) | Missed (said healthy) | Wrong advice |
|---|---|---|---|---|---|
| test_context | 206 | 175 (85%) | 20 (10%) | 7 (3%) | 4 (2%) |
| test_sample | 193 | 182 (94%) | 9 (5%) | 0 (0%) | 2 (1%) |
| unsupported | 250 | 10 (4%) | 197 (79%) | 1 (0%) | 42 (17%) |

## test_context

| True label | correct | referred | missed | wrong_advice |
|---|---|---|---|---|
| strawberry_aphids | 63 | 7 | 4 | 0 |
| strawberry_corn_earworm | 11 | 0 | 0 | 1 |
| strawberry_cutworms | 7 | 0 | 0 | 1 |
| strawberry_earwig_damage | 1 | 0 | 0 | 0 |
| strawberry_leafrollers | 2 | 1 | 0 | 1 |
| strawberry_loopers | 8 | 0 | 0 | 0 |
| strawberry_lygus_damage | 13 | 1 | 0 | 1 |
| strawberry_pillbugs_sowbugs | 2 | 1 | 1 | 0 |
| strawberry_root_weevils | 21 | 3 | 1 | 0 |
| strawberry_slug_snail_damage | 4 | 0 | 0 | 0 |
| strawberry_spider_mite | 11 | 4 | 0 | 0 |
| strawberry_spittlebugs | 10 | 3 | 0 | 0 |
| strawberry_spotted_wing_drosophila | 3 | 0 | 0 | 0 |
| strawberry_thrips | 3 | 0 | 0 | 0 |
| strawberry_whiteflies | 16 | 0 | 1 | 0 |

## test_sample

| True label | correct | referred | missed | wrong_advice |
|---|---|---|---|---|
| strawberry_aphids | 9 | 1 | 0 | 0 |
| strawberry_armyworms | 10 | 0 | 0 | 0 |
| strawberry_corn_earworm | 10 | 0 | 0 | 0 |
| strawberry_cutworms | 10 | 0 | 0 | 0 |
| strawberry_cyclamen_mite | 0 | 2 | 0 | 1 |
| strawberry_earwig_damage | 10 | 0 | 0 | 0 |
| strawberry_healthy | 10 | 0 | 0 | 0 |
| strawberry_leafrollers | 9 | 1 | 0 | 0 |
| strawberry_loopers | 10 | 0 | 0 | 0 |
| strawberry_lygus_damage | 10 | 0 | 0 | 0 |
| strawberry_not_invertebrate | 10 | 0 | 0 | 0 |
| strawberry_other_invertebrate | 8 | 2 | 0 | 0 |
| strawberry_pillbugs_sowbugs | 9 | 0 | 0 | 1 |
| strawberry_root_weevils | 10 | 0 | 0 | 0 |
| strawberry_slug_snail_damage | 10 | 0 | 0 | 0 |
| strawberry_spider_mite | 10 | 0 | 0 | 0 |
| strawberry_spittlebugs | 10 | 0 | 0 | 0 |
| strawberry_spotted_wing_drosophila | 9 | 1 | 0 | 0 |
| strawberry_thrips | 9 | 1 | 0 | 0 |
| strawberry_whiteflies | 9 | 1 | 0 | 0 |

## unsupported

| True label | correct | referred | missed | wrong_advice |
|---|---|---|---|---|
| unsupported:A | 10 | 14 | 1 | 15 |
| unsupported:B | 0 | 170 | 0 | 9 |
| unsupported:C | 0 | 13 | 0 | 18 |
