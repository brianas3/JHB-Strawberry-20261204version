# Contract checks 2026-11-10_0140

`integration/check_contracts.py` against the live services (weather :8050, app site :8040 → RAG :8010 → vision :8030). Contracts: `strawberry-rag/contracts/`.

## Weather GET /risk → risk_response.schema.json: PASS

- 21 pests = 20 distinct pest_groups (+ the shared group's pests asked by `pest=`) × 8 counties (Fresno, Monterey, Orange, San Diego, San Luis Obispo, Santa Barbara, Santa Cruz, Ventura), date 2026-11-10
- calls 176, HTTP errors 0, schema errors 0

| risk_status (pest_group calls) | count |
|---|---|
| no_rule | 24 |
| rated:high | 1 |
| rated:low | 114 |
| rated:medium | 21 |

| query | per-county outcome (8 counties) |
|---|---|
| pest=hoplia_beetle | low 8 |
| pest=weevils | low 8 |
| pest_group=aphids | low 8 |
| pest_group=armyworms | low 8 |
| pest_group=corn_earworm | low 8 |
| pest_group=cutworms | medium 8 |
| pest_group=cyclamen_and_broad_mites | low 8 |
| pest_group=earwigs | low 6, medium 2 |
| pest_group=garden_symphylans | no_rule 8 |
| pest_group=leafrollers | low 8 |
| pest_group=loopers | no_rule 8 |
| pest_group=lygus_bugs | high 1, low 7 |
| pest_group=nematodes | low 6, medium 2 |
| pest_group=pillbugs_and_sowbugs | low 8 |
| pest_group=root_weevils_and_beetles | low 8 |
| pest_group=snails_and_slugs | low 6, medium 2 |
| pest_group=spider_mites | low 4, medium 4 |
| pest_group=spittlebugs | low 8 |
| pest_group=spotted_wing_drosophila | low 5, medium 3 |
| pest_group=strawberry_crown_moth | low 8 |
| pest_group=thrips | low 8 |
| pest_group=wireworms | no_rule 8 |


## App POST /app-api/analyze → analyze_response.schema.json: PASS

11 demo photos from http://127.0.0.1:8040/demo/demo.json. `risk match` compares the analyze `risk` (level, risk_status, reason, rule_source, pest_group, date) with a direct weather call.

| photo | county | expect | status | label | schema | risk | risk match | s | result | note |
|---|---|---|---|---|---|---|---|---|---|---|
| spider-mite | Fresno | answered | answered | strawberry_spider_mite | ok | low | yes | 0.8 | pass |  |
| lygus | Monterey | answered | answered | strawberry_lygus_damage | ok | low | yes | 5.8 | pass |  |
| spittlebug-foam | Orange | answered | answered | strawberry_spittlebugs | ok | low | yes | 6.9 | pass |  |
| corn-earworm | San Diego | answered | answered | strawberry_corn_earworm | ok | low | yes | 7.0 | pass |  |
| aphids | San Luis Obispo | answered | answered | strawberry_aphids | ok | low | yes | 7.1 | pass |  |
| leaf-spot | Santa Barbara | unknown_label | unknown_label | strawberry_not_invertebrate | ok | None | no risk part (no pest diagnosed) | 7.0 | pass |  |
| healthy | Santa Cruz | healthy | healthy | strawberry_healthy | ok | None | no risk part (no pest diagnosed) | 6.9 | pass |  |
| whitefly | Ventura | unknown_label | unknown_label | strawberry_whiteflies | ok | None | no risk part (no pest diagnosed) | 7.0 | pass |  |
| beneficial | Fresno | unknown_label | unknown_label | strawberry_other_invertebrate | ok | None | no risk part (no pest diagnosed) | 6.9 | pass |  |
| unfamiliar | Monterey | low_confidence | low_confidence | strawberry_whiteflies | ok | None | no risk part (no pest diagnosed) | 6.9 | pass |  |
| blurred | Orange | retake_photo | retake_photo | None | ok | None | no risk part (no pest diagnosed) | 6.3 | pass |  |

HTTP 429 retries: 0
