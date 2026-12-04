"""The files in contracts/ are what the other teams build against. These tests keep them
in step with the code: the mock partners must satisfy the partner schemas, every
/analyze outcome must satisfy the response schema, and openapi.json must be current."""
import json
import sys
from pathlib import Path

import jsonschema
import pytest
import requests
from fastapi.testclient import TestClient
from test_integration import StubClients, integrator

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contracts"


def schema(name):
    return json.loads((CONTRACTS / f"{name}.schema.json").read_text(encoding="utf-8"))


def check(name, instance):
    jsonschema.Draft202012Validator(schema(name)).validate(instance)


@pytest.fixture(scope="module")
def mock():
    sys.path.insert(0, str(ROOT / "scripts"))
    import mock_partners
    return TestClient(mock_partners.app)


def test_schemas_are_valid_json_schema():
    for path in CONTRACTS.glob("*.schema.json"):
        jsonschema.Draft202012Validator.check_schema(json.loads(path.read_text(encoding="utf-8")))


def test_mock_partners_follow_the_partner_contracts(mock):
    for name in ("spider_mite.jpg", "blurry.jpg", "unsure_aphid.jpg"):
        check("vision_response", mock.post("/vision", files={"photo": (name, b"x")}).json())
    check("risk_response", mock.get("/risk", params={"county": "Ventura", "pest_group": "spider_mites",
                                                     "date": "2026-11-02"}).json())


def test_every_analyze_outcome_follows_the_response_contract(tmp_path):
    cases = [
        (StubClients(vision={"label": "strawberry_spider_mite", "confidence": 0.9, "image_ok": True},
                     risk={"status": "ok", "level": "high", "reason": "hot"}), {"image": b"x"}),
        (StubClients(vision={"label": None, "confidence": 0, "image_ok": False, "reason": "blurry"}),
         {"image": b"x"}),
        (StubClients(vision=requests.ConnectionError()), {"image": b"x"}),
        (StubClients(), {}),                                                   # photo_required
        (StubClients(vision_url=None), {}),                                    # vision_not_connected
        (StubClients(vision_url=None), {"label": "strawberry_healthy", "confidence": 0.9}),
        (StubClients(vision_url=None), {"label": "strawberry_spider_mite", "confidence": 0.3}),
    ]
    seen = set()
    for clients, kwargs in cases:
        out = integrator(tmp_path, clients).analyze(county="Ventura", **kwargs)
        check("analyze_response", out)
        seen.add(out["status"])
    assert seen == {"answered", "retake_photo", "vision_unavailable", "photo_required", "vision_not_connected",
                    "healthy", "low_confidence"}


def test_real_advisor_outcomes_follow_the_response_contract(make_advisor, kb_cfg):
    """answered, and sources_only for an answer whose steps were all rejected (PLAN #1), from the real advisor."""
    from kb.integration import Integrator
    step = {"category": "monitoring", "text": "Sample 60 midtier leaflets per field each week.", "citations": ["S3"]}
    bad = {"category": "chemical_control", "text": "Spray abamectin every week.", "citations": ["S99"]}
    good = make_advisor(writer=[{"answerable": True, "summary": "Monitor.", "steps": [step]}],
                        judge=[{"verdicts": [{"id": "C1", "verdict": "supported"}]}])
    rejected = make_advisor(writer=[{"answerable": True, "summary": "Spray abamectin.", "steps": [bad]}] * 2)
    for adv, status in ((rejected, "sources_only"), (good, "answered")):     # rejected first: nothing is cached
        out = Integrator(kb_cfg, adv, StubClients(vision_url=None)).analyze(
            county="Ventura", label="strawberry_spider_mite", confidence=0.9)
        check("analyze_response", out)
        assert out["status"] == status


def test_a_source_without_a_date_has_updated_as_empty_string(make_advisor, kb_cfg):
    """Live check 2026-11-10: the spittlebug answer had sources[].updated = null, which the schema forbids."""
    from kb.integration import Integrator
    step = {"category": "cultural_control", "text": "Wash the foam off plants with water.", "citations": ["S2"]}
    adv = make_advisor(writer=[{"answerable": True, "summary": "", "steps": [step]}],
                       judge=[{"verdicts": [{"id": "C1", "verdict": "supported"}]}])
    integ = Integrator(kb_cfg, adv, StubClients(vision_url=None))
    fresh = integ.analyze(county="Ventura", label="strawberry_spittlebugs", confidence=0.9)
    check("analyze_response", fresh)
    assert fresh["status"] == "answered" and {s["updated"] for s in fresh["advice"]["sources"]} == {""}
    # advice cached before the fix stored null: it is served as "" too
    cache = next(adv.cache_dir.glob("strawberry_spittlebugs__*.json"))
    body = json.loads(cache.read_text())
    cache.write_text(json.dumps(body | {"sources": [s | {"updated": None} for s in body["sources"]]}))
    cached = integ.analyze(county="Ventura", label="strawberry_spittlebugs", confidence=0.9)
    check("analyze_response", cached)
    assert cached["advice"]["cached"] and {s["updated"] for s in cached["advice"]["sources"]} == {""}


def test_recorded_examples_follow_the_response_contract():
    examples = sorted((CONTRACTS / "examples").glob("analyze_*.json"))
    assert examples
    for path in examples:
        check("analyze_response", json.loads(path.read_text(encoding="utf-8")))
    vision = sorted((CONTRACTS / "examples").glob("vision_*.json"))     # recorded from ../strawberry-vision
    assert vision
    for path in vision:
        check("vision_response", json.loads(path.read_text(encoding="utf-8")))


def test_openapi_file_is_current(api_module):
    on_disk = json.loads((CONTRACTS / "openapi.json").read_text(encoding="utf-8"))
    assert on_disk == api_module.app.openapi(), "run: python -m kb contracts"
