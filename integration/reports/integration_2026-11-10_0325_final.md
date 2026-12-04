# Integration run integration_2026-11-10_0325_final

Started 2026-11-10 03:25:54 CST, took 10 min. Command: `integration/run_all.sh --tag final`.
Logs: [logs/integration_2026-11-10_0325_final/](logs/integration_2026-11-10_0325_final/). Block tests are offline; the live checks use the running services.

| check | result | s | summary | block report |
|---|---|---|---|---|
| [rag_pytest](logs/integration_2026-11-10_0325_final/rag_pytest.log) | pass | 15 | 163 passed in 13.77s | - |
| [vision_unittest](logs/integration_2026-11-10_0325_final/vision_unittest.log) | pass | 145 | OK / Ran 49 tests in 144.192s | - |
| [weather_pytest](logs/integration_2026-11-10_0325_final/weather_pytest.log) | pass | 23 | 94 passed in 22.55s | - |
| [app_flutter_test](logs/integration_2026-11-10_0325_final/app_flutter_test.log) | pass | 6 | 00:03 +28: All tests passed! | - |
| [rag_demo_check](logs/integration_2026-11-10_0325_final/rag_demo_check.log) | pass | 108 | READY —   ok    13 pass, 0 degraded (AI writer busy, sources shown), 0 fail → reports/demo_2026-11-10_032742.md | [reports/demo_2026-11-10_032742.md](../../strawberry-rag/reports/demo_2026-11-10_032742.md) |
| [rag_e2e](logs/integration_2026-11-10_0325_final/rag_e2e.log) | pass | 106 | "counts":{"pass":14,"degraded":0,"fail":0} | [reports/e2e_2026-11-10_032928.md](../../strawberry-rag/reports/e2e_2026-11-10_032928.md) |
| [contracts](logs/integration_2026-11-10_0325_final/contracts.log) | pass | 420 | {"ok": true, "report": "integration/reports/contracts_2026-11-10_0325_final.md", "risk": {"ok": true, "calls": 176, "dist": {"rated:low": 114, "rated:medium": 21, "no_rule": 24, "rated:high": 1}}, "analyze": {"ok": true, "photos": 11, "fail": []}} | [contracts_2026-11-10_0325_final.md](contracts_2026-11-10_0325_final.md) |
| [status](logs/integration_2026-11-10_0325_final/status.log) | pass | 1 | see table below | - |

## Services (scripts/status.sh)

```
BLOCK       PORT   HEALTH    PID      WATCHDOG  PUBLIC URL                                              ANSWERS
weather     8050   ok        834754   alive     https://titled-riverside-argue-glad.trycloudflare.com   yes
vision      8030   ok        1727870  alive     -                                                       -
rag-api     8010   ok        1769349  alive     https://attacks-sponsor-tribal-heather.trycloudflare.com yes
rag-ollama  11435  ok        1699160  -         -                                                       -
app-site    8040   ok        1719201  alive     https://conscious-crest-focal-latina.trycloudflare.com  yes
```

## Failure details

None.
