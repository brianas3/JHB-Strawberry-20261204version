# Integration run integration_2026-11-10_0136_baseline

Started 2026-11-10 01:36:58 CST, took 10 min. Command: `integration/run_all.sh --tag baseline`.
Logs: [logs/integration_2026-11-10_0136_baseline/](logs/integration_2026-11-10_0136_baseline/). Block tests are offline; the live checks use the running services.

| check | result | s | summary | block report |
|---|---|---|---|---|
| [rag_pytest](logs/integration_2026-11-10_0136_baseline/rag_pytest.log) | FAIL (exit 1) | 17 | 2 failed, 158 passed in 15.07s | - |
| [vision_unittest](logs/integration_2026-11-10_0136_baseline/vision_unittest.log) | FAIL (exit 1) | 119 | FAILED (errors=4) / Ran 31 tests in 117.381s | - |
| [weather_pytest](logs/integration_2026-11-10_0136_baseline/weather_pytest.log) | pass | 25 | 94 passed in 23.43s | - |
| [app_flutter_test](logs/integration_2026-11-10_0136_baseline/app_flutter_test.log) | pass | 9 | 00:04 +28: All tests passed! | - |
| [rag_demo_check](logs/integration_2026-11-10_0136_baseline/rag_demo_check.log) | pass | 121 | READY —   ok    13 pass, 0 degraded (AI writer busy, sources shown), 0 fail → reports/demo_2026-11-10_013859.md | [reports/demo_2026-11-10_013859.md](../../strawberry-rag/reports/demo_2026-11-10_013859.md) |
| [rag_e2e](logs/integration_2026-11-10_0136_baseline/rag_e2e.log) | pass | 101 | "counts":{"pass":14,"degraded":0,"fail":0} | [reports/e2e_2026-11-10_014040.md](../../strawberry-rag/reports/e2e_2026-11-10_014040.md) |
| [contracts](logs/integration_2026-11-10_0136_baseline/contracts.log) | pass | 420 | {"ok": true, "report": "integration/reports/contracts_2026-11-10_0136_baseline.md", "risk": {"ok": true, "calls": 176, "dist": {"rated:low": 114, "rated:medium": 21, "no_rule": 24, "rated:high": 1}}, "analyze": {"ok": true, "photos": 11, "fail": []}} | [contracts_2026-11-10_0136_baseline.md](contracts_2026-11-10_0136_baseline.md) |
| [status](logs/integration_2026-11-10_0136_baseline/status.log) | pass | 2 | see table below | - |

## Services (scripts/status.sh)

```
BLOCK       PORT   HEALTH    PID      WATCHDOG  PUBLIC URL                                              ANSWERS
weather     8050   ok        834754   alive     https://titled-riverside-argue-glad.trycloudflare.com   yes
vision      8030   ok        1727870  alive     -                                                       -
rag-api     8010   ok        1724163  alive     https://attacks-sponsor-tribal-heather.trycloudflare.com yes
rag-ollama  11435  ok        1699160  -         -                                                       -
app-site    8040   ok        1719201  alive     https://conscious-crest-focal-latina.trycloudflare.com  yes
```

## Failure details

### rag_pytest

```
=================================== FAILURES ===================================
            (StubClients(vision=requests.ConnectionError()), {"image": b"x"}),
>       assert on_disk == api_module.app.openapi(), "run: python -m kb contracts"
E       AssertionError: run: python -m kb contracts
E       assert {'openapi': '...post'}, ...}}} == {'openapi': '...post'}, ...}}}
E                                   'description': 'Validation Error',
E                                               '$ref': '#/components/schemas/HTTPValidationError',
E                                   'description': 'Validation Error',
E                                               '$ref': '#/components/schemas/HTTPValidationError',
E                                   'description': 'Validation Error',
E                                               '$ref': '#/components/schemas/HTTPValidationError',
E                                   'description': 'Validation Error',
E                                               '$ref': '#/components/schemas/HTTPValidationError',
E                                   'description': 'Validation Error',
E                                               '$ref': '#/components/schemas/HTTPValidationError',
E                                   'description': 'Validation Error',
E                                               '$ref': '#/components/schemas/HTTPValidationError',
E                       'HTTPValidationError': {
E                                       '$ref': '#/components/schemas/ValidationError',
E                           'title': 'HTTPValidationError',
E                       'ValidationError': {
E                                   'title': 'Error Type',
E                           'title': 'ValidationError',
tests/test_contracts.py:79: AssertionError
FAILED tests/test_contracts.py::test_every_analyze_outcome_follows_the_response_contract - kb.integration.InvalidInput: confidence (0-1) is required when a label is given
```

### vision_unittest

```
Traceback (most recent call last):
ModuleNotFoundError: No module named 'sv.croprej'
Traceback (most recent call last):
ModuleNotFoundError: No module named 'sv.multicrop'
Traceback (most recent call last):
ModuleNotFoundError: No module named 'sv.multicrop'
Traceback (most recent call last):
ModuleNotFoundError: No module named 'sv.multicrop'
FAILED (errors=4)
```

