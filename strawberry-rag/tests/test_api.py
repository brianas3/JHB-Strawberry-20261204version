import pytest
from conftest import ScriptedRouter
from fastapi.testclient import TestClient

KEY = {"X-API-Key": "test-key"}
GOOD_ANSWER = {"answerable": True, "summary": "Sample leaflets weekly.", "confirm_in_field": "",
               "steps": [{"category": "monitoring", "text": "Sample 60 midtier leaflets per field each week.",
                          "citations": ["S1"]}]}


@pytest.fixture(scope="module")
def api(api_module):
    return api_module


@pytest.fixture(scope="module")
def client(api):
    with TestClient(api.app) as c:               # runs the lifespan (MCP session manager)
        yield c


@pytest.fixture(autouse=True)
def fresh_limits(api):
    """Each test starts with empty rate-limit, wrong-key and lockout counters."""
    for d in (api._hits, api._fails, api._locked):
        d.clear()
    yield
    for d in (api._hits, api._fails, api._locked):
        d.clear()


def test_public_endpoints(client):
    h = client.get("/health").json()
    assert h["ok"] and h["auth_required"] and h["kb_chunks"] > 0
    assert "strawberry_spider_mite" in client.get("/labels").json()
    assert "Strawberry Pest Advisor" in client.get("/").text


def test_protected_endpoints_need_the_key(client):
    assert client.post("/ask", json={"question": "spider mites?"}).status_code == 401
    assert client.post("/analyze", data={"county": "Ventura"}).status_code == 401
    assert client.get("/diagnoses").status_code == 401
    assert client.post("/mcp/", json={}).status_code == 401
    assert client.get("/usage").status_code == 401


def test_app_analyze_needs_no_key_but_a_photo(client):
    # Without a photo it is a validation error, not 401: the grower app never needs the key.
    assert client.post("/app-api/analyze", data={"county": "Ventura"}).status_code == 422
    # A label without a photo is not accepted here (that path stays behind the key at /analyze).
    assert client.post("/app-api/analyze", data={"label": "strawberry_spider_mite", "confidence": "0.9"}).status_code == 422


def test_mcp_accepts_the_key(client):
    r = client.post("/mcp/", headers={"X-API-Key": "test-key", "Accept": "application/json, text/event-stream"},
                    json={"jsonrpc": "2.0", "id": 1, "method": "initialize",
                          "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                     "clientInfo": {"name": "test", "version": "0"}}})
    assert r.status_code == 200
    assert r.json()["result"]["serverInfo"]["name"] == "strawberry-pest-advisor"


# ---------------------------------------------------------------- PLAN #3: input validation
@pytest.mark.parametrize("data, why", [
    ({"label": "strawberry_spider_mite"}, "confidence"),                       # no confidence → no 100% default
    ({"label": "strawberry_spider_mite", "confidence": "nan"}, "confidence"),
    ({"label": "strawberry_spider_mite", "confidence": "7"}, "confidence"),
    ({"label": "strawberry_spider_mite", "confidence": "-3"}, "confidence"),
    ({"label": "strawberry_spider_mite", "confidence": "0.9", "county": "x" * 61}, "county"),
])
def test_analyze_rejects_bad_label_inputs_with_422(client, data, why):
    r = client.post("/analyze", data=data, headers=KEY)
    assert r.status_code == 422 and why in r.text


def test_analyze_label_inputs_at_the_limits_are_accepted(client):
    r = client.post("/analyze", data={"label": "strawberry_healthy", "confidence": "1", "county": "x" * 60},
                    headers=KEY)
    assert r.status_code == 200 and r.json()["status"] == "healthy"


def test_photo_size_is_checked_while_reading(client, api, monkeypatch):
    monkeypatch.setattr(api, "MAX_PHOTO_BYTES", 1000)
    big = client.post("/analyze", files={"photo": ("a.jpg", b"x" * 1001, "image/jpeg")}, headers=KEY)
    assert big.status_code == 413 and "10 MB" in big.text
    app_big = client.post("/app-api/analyze", files={"photo": ("a.jpg", b"x" * 1001, "image/jpeg")})
    assert app_big.status_code == 413
    ok = client.post("/analyze", files={"photo": ("a.jpg", b"x" * 1000, "image/jpeg")}, headers=KEY)
    assert ok.status_code == 200 and ok.json()["status"] == "vision_not_connected"   # hermetic: no vision URL


def test_oversized_body_is_rejected_from_content_length(client, api, monkeypatch):
    monkeypatch.setattr(api, "MAX_BODY_BYTES", 500)
    r = client.post("/app-api/analyze", files={"photo": ("a.jpg", b"x" * 800, "image/jpeg")})
    assert r.status_code == 413


def test_analyze_rejects_a_non_image_upload(client):
    r = client.post("/analyze", files={"photo": ("a.txt", b"hello", "text/plain")}, headers=KEY)
    assert r.status_code == 415
    # declared as an image but not one: the vision service decides (retake_photo), as e2e E12 expects
    assert client.post("/analyze", files={"photo": ("a.jpg", b"hello", "image/jpeg")}, headers=KEY).status_code == 200


def test_ask_and_advise_validate_their_fields(client):
    assert client.post("/ask", json={"question": "spider mites?", "pest_group": "dragons"}, headers=KEY).status_code == 422
    assert client.post("/ask", json={"question": "x" * 501}, headers=KEY).status_code == 422
    assert client.post("/advise", json={"label": "strawberry_healthy", "confidence": 0.5, "county": "x" * 61},
                       headers=KEY).status_code == 422
    assert client.post("/advise", content=b'{"label": "strawberry_healthy", "confidence": NaN}',
                       headers=KEY | {"Content-Type": "application/json"}).status_code == 422


# ---------------------------------------------------------------- PLAN #4: client address, key guessing
def test_fake_forwarded_ip_without_the_secret_counts_under_the_real_caller(client, api, monkeypatch):
    monkeypatch.setattr(api, "RATE", 3)
    for i in range(3):
        r = client.get("/usage", headers=KEY | {"cf-connecting-ip": f"10.0.0.{i}"})
        assert r.status_code == 200
    # a fourth fake address does not help: all four were counted under the TCP peer
    assert client.get("/usage", headers=KEY | {"cf-connecting-ip": "10.0.0.99"}).status_code == 429
    assert set(api._hits) == {"testclient"}


def test_forwarded_ip_is_trusted_only_with_the_proxy_secret(client, api, monkeypatch):
    monkeypatch.setattr(api, "RATE", 2)
    proxied = {"X-Proxy-Secret": "proxy-secret"}
    for ip in ("203.0.113.1", "203.0.113.1", "203.0.113.2", "203.0.113.2"):
        assert client.get("/usage", headers=KEY | proxied | {"cf-connecting-ip": ip}).status_code == 200
    assert client.get("/usage", headers=KEY | proxied | {"cf-connecting-ip": "203.0.113.1"}).status_code == 429
    wrong = {"X-Proxy-Secret": "guess", "cf-connecting-ip": "203.0.113.3"}
    client.get("/usage", headers=KEY | wrong)
    assert set(api._hits) == {"203.0.113.1", "203.0.113.2", "testclient"}


def test_forwarded_ip_is_never_trusted_without_a_configured_secret(client, api, monkeypatch):
    monkeypatch.setattr(api, "PROXY_SECRET", None)
    client.get("/usage", headers=KEY | {"X-Proxy-Secret": "", "cf-connecting-ip": "198.51.100.7"})
    assert set(api._hits) == {"testclient"}


def test_repeated_wrong_keys_lock_the_client_out(client, api):
    for _ in range(api.KEY_FAIL_LIMIT):
        assert client.get("/usage", headers={"X-API-Key": "guess"}).status_code == 401
    locked = client.get("/usage", headers=KEY)           # even the right key is refused while locked
    assert locked.status_code == 429 and int(locked.headers["Retry-After"]) > 0
    # other clients (via the app's proxy) are not affected
    other = {"X-Proxy-Secret": "proxy-secret", "cf-connecting-ip": "203.0.113.9"}
    assert client.get("/usage", headers=KEY | other).status_code == 200


def test_missing_key_is_refused_but_does_not_lock_out(client, api):
    for _ in range(api.KEY_FAIL_LIMIT + 2):
        assert client.get("/usage").status_code == 401
    assert client.get("/usage", headers=KEY).status_code == 200


def test_mcp_wrong_keys_count_toward_the_lockout(client, api):
    for _ in range(api.KEY_FAIL_LIMIT):
        assert client.post("/mcp/", json={}, headers={"X-API-Key": "guess"}).status_code == 401
    assert client.post("/mcp/", json={}, headers=KEY).status_code == 429


def test_old_counters_are_cleaned_up(api, monkeypatch):
    now = 10_000.0
    api._hits["old"].append(now - 120)
    api._fails["old"].append(now - api.KEY_FAIL_WINDOW - 1)
    api._locked["old"] = now - 1
    api._hits["recent"].append(now - 5)
    monkeypatch.setattr(api, "_last_sweep", 0.0)
    api._sweep(now)
    assert set(api._hits) == {"recent"} and not api._fails and not api._locked


def test_rate_limit_answers_429(client, api, monkeypatch):
    monkeypatch.setattr(api, "RATE", 1)
    assert client.get("/usage", headers=KEY).status_code == 200
    r = client.get("/usage", headers=KEY)
    assert r.status_code == 429 and "wait a minute" in r.text


# ---------------------------------------------------------------- PLAN #6: test traffic kept out of usage
def test_eval_marked_requests_stay_out_of_usage_and_diagnoses(client, api):
    api.advisor.router = ScriptedRouter([GOOD_ANSWER, GOOD_ANSWER])
    ev = KEY | {"X-KB-Via": "eval"}
    assert client.post("/analyze", data={"label": "strawberry_healthy", "confidence": "0.9", "county": "EvalCounty"},
                       headers=ev).json()["status"] == "healthy"
    assert client.post("/ask", json={"question": "How do I monitor spider mites?"}, headers=ev).status_code == 200
    # real use, and the keyless app endpoint ignores the eval header (no key → not trusted)
    client.post("/analyze", data={"label": "strawberry_healthy", "confidence": "0.9", "county": "RealCounty"},
                headers=KEY)
    client.post("/app-api/analyze", files={"photo": ("a.jpg", b"x", "image/jpeg")}, data={"county": "AppCounty"},
                headers={"X-KB-Via": "eval"})

    history = client.get("/diagnoses", headers=KEY).json()
    assert "EvalCounty" not in [h["county"] for h in history]
    assert {"RealCounty", "AppCounty"} <= {h["county"] for h in history}
    assert "EvalCounty" in [h["county"] for h in client.get("/diagnoses?include_eval=true", headers=KEY).json()]
    usage = client.get("/usage", headers=KEY).json()
    assert "EvalCounty" not in usage["diagnoses"]["by_county"] and "RealCounty" in usage["diagnoses"]["by_county"]
    assert usage["diagnoses_by_source"].get("eval", 0) >= 1 and usage["requests_by_source"].get("eval", 0) >= 2
    assert all(day["questions"] == 0 for day in usage["per_day"].values())   # the eval question is not counted


def test_eval_header_needs_the_key(client, api):
    assert api.via_of(x_api_key=None, x_kb_via="eval") == "api"
    assert api.via_of(x_api_key="guess", x_kb_via="eval") == "api"
    assert api.via_of(x_api_key="test-key", x_kb_via="eval") == "eval"


# ---------------------------------------------------------------- PLAN #2/#8: broken LLM output through HTTP
@pytest.mark.parametrize("reply", ["[]", "null", '[{"steps": 5}]', '{"steps": "S1"}', '{"answerable": true}',
                                   '{"steps": [{"text": ["a"], "citations": {"S1": 1}}]}', "not json at all"])
def test_broken_llm_output_never_gives_500(client, api, reply):
    api.advisor.router = ScriptedRouter([reply, reply])
    r = client.post("/ask", json={"question": "How do I monitor spider mites?"}, headers=KEY)
    assert r.status_code == 200 and r.json()["status"] in ("sources_only", "not_found")
