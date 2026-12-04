# End-to-end photo evaluation

Run 2026-10-25T02:41:32+00:00 against `http://127.0.0.1:8015` (tag `new_bioclip2`): photo → vision service → /analyze → what the grower gets.

| Set | Photos | Correct | Referred (no advice) | Missed (said healthy) | Wrong advice |
|---|---|---|---|---|---|
| test_context | 206 | 173 (84%) | 20 (10%) | 7 (3%) | 6 (3%) |
| test_sample | 193 | 183 (95%) | 9 (5%) | 0 (0%) | 1 (1%) |
| unsupported | 250 | 17 (7%) | 187 (75%) | 0 (0%) | 46 (18%) |

## test_context

| True label | correct | referred | missed | wrong_advice |
|---|---|---|---|---|
| strawberry_aphids | 61 | 9 | 4 | 0 |
| strawberry_corn_earworm | 9 | 0 | 0 | 3 |
| strawberry_cutworms | 7 | 0 | 0 | 1 |
| strawberry_earwig_damage | 1 | 0 | 0 | 0 |
| strawberry_leafrollers | 2 | 1 | 0 | 1 |
| strawberry_loopers | 8 | 0 | 0 | 0 |
| strawberry_lygus_damage | 13 | 1 | 0 | 1 |
| strawberry_pillbugs_sowbugs | 3 | 0 | 1 | 0 |
| strawberry_root_weevils | 21 | 3 | 1 | 0 |
| strawberry_slug_snail_damage | 3 | 1 | 0 | 0 |
| strawberry_spider_mite | 11 | 4 | 0 | 0 |
| strawberry_spittlebugs | 12 | 1 | 0 | 0 |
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
| strawberry_pillbugs_sowbugs | 10 | 0 | 0 | 0 |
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
| unsupported:A | 17 | 12 | 0 | 11 |
| unsupported:B | 0 | 168 | 0 | 11 |
| unsupported:C | 0 | 7 | 0 | 24 |
