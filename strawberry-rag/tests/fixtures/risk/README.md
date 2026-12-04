# Recorded weather-service /risk responses

Real response bodies from the live `../strawberry-weather` service, saved unchanged (only pretty-printed with
`json.dumps(body, indent=2, ensure_ascii=False)`). Never hand-edit them; re-record instead. Used by
`tests/test_live_contracts.py` (no network at test time).

Recorded 2026-11-10T01:30:47+08:00 (the service's `/health` said `today` 2026-11-09, `last_forecast_day`
2026-11-23, `rules_version` 2, provider open-meteo), with read-only GET requests via
`requests.get("http://127.0.0.1:8050/risk", params={"county": ..., "pest_group": ..., "date": ...}, timeout=30)`:

| File | Request | HTTP | `risk_status` |
|---|---|---|---|
| `rated_spider_mites.json` | `GET /risk?county=Ventura&pest_group=spider_mites&date=2026-11-09` | 200 | `rated` (`level` low) |
| `no_rule_loopers.json` | `GET /risk?county=Ventura&pest_group=loopers&date=2026-11-09` | 200 | `no_rule` |
| `no_data_nematodes.json` | `GET /risk?county=Ventura&pest_group=nematodes&date=2026-11-20` | 200 | `no_data` |

`no_data` comes from the nematode rule, which needs the 7-day mean soil temperature; the soil forecast reaches
about 7 days ahead, so a date 11 days after the service's today has no value. Dates after `last_forecast_day`
are not `no_data` but HTTP 400 `bad_date`. `nematodes` is not a vision label / knowledge-base pest group in
`labels.yaml`, so the RAG block never asks for it; the fixture is only the service's `no_data` shape.
