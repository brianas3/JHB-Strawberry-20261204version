# End-to-end photo evaluation

Run 2026-10-25T05:20:57+00:00 against `http://127.0.0.1:8010` (tag `hand_test_set`): photo → vision service → /analyze → what the grower gets.

| Set | Photos | Correct | Referred (no advice) | Missed (said healthy) | Wrong advice |
|---|---|---|---|---|---|
| test_photos_eval | 93 | 76 (82%) | 11 (12%) | 1 (1%) | 5 (5%) |

## test_photos_eval

| True label | correct | referred | missed | wrong_advice |
|---|---|---|---|---|
| strawberry_aphids | 4 | 1 | 0 | 0 |
| strawberry_armyworms | 2 | 0 | 0 | 0 |
| strawberry_corn_earworm | 5 | 0 | 0 | 0 |
| strawberry_cutworms | 5 | 0 | 0 | 0 |
| strawberry_earwig_damage | 3 | 0 | 0 | 0 |
| strawberry_healthy | 2 | 0 | 0 | 0 |
| strawberry_leafrollers | 3 | 1 | 0 | 1 |
| strawberry_loopers | 5 | 0 | 0 | 0 |
| strawberry_lygus_damage | 4 | 1 | 0 | 0 |
| strawberry_not_invertebrate | 2 | 0 | 0 | 0 |
| strawberry_other_invertebrate | 2 | 0 | 0 | 0 |
| strawberry_pillbugs_sowbugs | 3 | 1 | 1 | 0 |
| strawberry_root_weevils | 5 | 0 | 0 | 0 |
| strawberry_slug_snail_damage | 5 | 0 | 0 | 0 |
| strawberry_spider_mite | 4 | 1 | 0 | 0 |
| strawberry_spittlebugs | 5 | 0 | 0 | 0 |
| strawberry_spotted_wing_drosophila | 5 | 0 | 0 | 0 |
| strawberry_thrips | 5 | 0 | 0 | 0 |
| strawberry_whiteflies | 5 | 0 | 0 | 0 |
| unsupported:A | 2 | 2 | 0 | 2 |
| unsupported:B | 0 | 3 | 0 | 0 |
| unsupported:C | 0 | 1 | 0 | 2 |
