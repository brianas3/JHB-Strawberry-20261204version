"""Recorded responses from the live weather service (tests/fixtures/risk/, see its README) must follow
contracts/risk_response.schema.json, and the /analyze answer built from each must follow
contracts/analyze_response.schema.json. Hermetic: fixtures only, no network."""
import json
from pathlib import Path

import jsonschema
import pytest
from test_integration import StubClients, integrator

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "risk"
CASES = ["rated_spider_mites", "no_rule_loopers", "no_data_nematodes"]


def fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


def check(schema_name, instance):
    schema = json.loads((ROOT / "contracts" / f"{schema_name}.schema.json").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(instance)


def analyze(tmp_path, body):
    # PartnerClients.risk wraps a 200 response as {"status": "ok", **body}. StubAdvisor always answers
    # spider_mites, so the vision label only has to pass the gates.
    clients = StubClients(vision={"label": "strawberry_spider_mite", "confidence": 0.9, "image_ok": True},
                          risk={"status": "ok", **body})
    return integrator(tmp_path, clients).analyze(county=body["county"], image=b"x")


def test_fixtures_cover_rated_no_rule_and_no_data():
    assert sorted(fixture(n)["risk_status"] for n in CASES) == ["no_data", "no_rule", "rated"]
    assert sorted(p.stem for p in FIXTURES.glob("*.json")) == sorted(CASES)


@pytest.mark.parametrize("name", CASES)
def test_recorded_risk_follows_the_risk_contract(name):
    check("risk_response", fixture(name))


@pytest.mark.parametrize("name", CASES)
def test_analyze_from_recorded_risk_follows_the_response_contract(tmp_path, name):
    body = fixture(name)
    out = analyze(tmp_path, body)
    check("analyze_response", out)
    assert out["status"] == "answered" and out["risk"]["status"] == "ok"
    assert out["risk"]["risk_status"] == body["risk_status"]
    if body["risk_status"] == "rated":
        assert f": {body['level'].upper()} — {body['reason']}." in out["message"]
    else:
        assert "level" not in body and out["message"].endswith(body["message"])
