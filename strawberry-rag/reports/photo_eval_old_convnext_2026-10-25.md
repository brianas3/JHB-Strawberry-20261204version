# End-to-end photo evaluation

Run 2026-10-25T02:37:56+00:00 against `http://127.0.0.1:8016` (tag `old_convnext`): photo → vision service → /analyze → what the grower gets.

| Set | Photos | Correct | Referred (no advice) | Missed (said healthy) | Wrong advice |
|---|---|---|---|---|---|
| test_context | 206 | 143 (69%) | 53 (26%) | 6 (3%) | 4 (2%) |
| test_sample | 193 | 175 (91%) | 15 (8%) | 0 (0%) | 3 (2%) |
| unsupported | 250 | 8 (3%) | 175 (70%) | 2 (1%) | 65 (26%) |

## test_context

| True label | correct | referred | missed | wrong_advice |
|---|---|---|---|---|
| strawberry_aphids | 53 | 18 | 3 | 0 |
| strawberry_corn_earworm | 7 | 5 | 0 | 0 |
| strawberry_cutworms | 4 | 3 | 0 | 1 |
| strawberry_earwig_damage | 1 | 0 | 0 | 0 |
| strawberry_leafrollers | 1 | 2 | 0 | 1 |
| strawberry_loopers | 7 | 1 | 0 | 0 |
| strawberry_lygus_damage | 12 | 1 | 0 | 2 |
| strawberry_pillbugs_sowbugs | 2 | 1 | 1 | 0 |
| strawberry_root_weevils | 20 | 4 | 1 | 0 |
| strawberry_slug_snail_damage | 3 | 1 | 0 | 0 |
| strawberry_spider_mite | 9 | 6 | 0 | 0 |
| strawberry_spittlebugs | 4 | 8 | 1 | 0 |
| strawberry_spotted_wing_drosophila | 3 | 0 | 0 | 0 |
| strawberry_thrips | 3 | 0 | 0 | 0 |
| strawberry_whiteflies | 14 | 3 | 0 | 0 |

## test_sample

| True label | correct | referred | missed | wrong_advice |
|---|---|---|---|---|
| strawberry_aphids | 9 | 1 | 0 | 0 |
| strawberry_armyworms | 9 | 1 | 0 | 0 |
| strawberry_corn_earworm | 10 | 0 | 0 | 0 |
| strawberry_cutworms | 10 | 0 | 0 | 0 |
| strawberry_cyclamen_mite | 0 | 2 | 0 | 1 |
| strawberry_earwig_damage | 10 | 0 | 0 | 0 |
| strawberry_healthy | 10 | 0 | 0 | 0 |
| strawberry_leafrollers | 8 | 2 | 0 | 0 |
| strawberry_loopers | 10 | 0 | 0 | 0 |
| strawberry_lygus_damage | 9 | 1 | 0 | 0 |
| strawberry_not_invertebrate | 10 | 0 | 0 | 0 |
| strawberry_other_invertebrate | 9 | 1 | 0 | 0 |
| strawberry_pillbugs_sowbugs | 10 | 0 | 0 | 0 |
| strawberry_root_weevils | 10 | 0 | 0 | 0 |
| strawberry_slug_snail_damage | 10 | 0 | 0 | 0 |
| strawberry_spider_mite | 10 | 0 | 0 | 0 |
| strawberry_spittlebugs | 7 | 2 | 0 | 1 |
| strawberry_spotted_wing_drosophila | 8 | 2 | 0 | 0 |
| strawberry_thrips | 8 | 2 | 0 | 0 |
| strawberry_whiteflies | 8 | 1 | 0 | 1 |

## unsupported

| True label | correct | referred | missed | wrong_advice |
|---|---|---|---|---|
| unsupported:A | 7 | 20 | 0 | 13 |
| unsupported:B | 1 | 144 | 2 | 32 |
| unsupported:C | 0 | 11 | 0 | 20 |
