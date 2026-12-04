"""Offline checks of the e2e acceptance runner's response checks (no API call)."""
import pytest
import yaml

from kb.config import load_config
from kb.e2e import check

ANSWER = {"status": "answered", "message": "Possible spider mites: an AI photo prediction, not a confirmed diagnosis.",
          "advice": {"status": "answered", "jh_products": [],
                     "jh_products_note": "JH Biotech product recommendations are pending JH review.",
                     "steps": [{"category": "monitoring", "text": "x", "citations": ["S1"]}],
                     "sources": [{"id": "S1", "url": "https://ipm.ucanr.edu/agriculture/strawberry/spider-mites/",
                                  "pest_group": "spider_mites"}]},
          "risk": {"status": "not_connected"}, "talk_to_expert": {"recommended": False}}
E1 = {"status": "answered", "message_starts": "Possible spider mites: an AI photo prediction",
      "steps_cited": True, "risk_status": ["ok", "not_connected", "unavailable"], "products_pending": True,
      "cited_pest_group_any": ["spider_mites"]}


def test_a_correct_answer_passes():
    assert check(E1, 200, ANSWER) == []


def test_each_violation_is_reported():
    bad = ANSWER | {"message": "Spider mites identified.", "risk": None}
    bad["advice"] = ANSWER["advice"] | {"jh_products": [{"name": "x"}],
                                        "steps": [{"category": "monitoring", "text": "x", "citations": ["S9"]}],
                                        "sources": [{"id": "S1", "url": "https://example.com/", "pest_group": "x"}]}
    problems = " | ".join(check(E1, 200, bad))
    for text in ("does not start with", "no valid citation", "not a UC IPM page", "risk status None",
                 "JH products shown", "cited pest groups"):
        assert text in problems, text


def test_http_errors_and_expected_error_codes():
    assert check({"status": "answered"}, 500, {}) == ["HTTP 500, expected [200]"]
    assert check({"http_status": [200, 400, 422], "status": "retake_photo"}, 422, {"detail": "x"}) == []
    assert check({"no_steps": True, "expert": True}, 200, ANSWER) == ["1 advice steps given, expected none",
                                                                       "talk_to_expert.recommended is not true"]


def test_scenario_file_is_complete():
    cfg = load_config()
    spec = yaml.safe_load((cfg.root / "eval/e2e_scenarios.yaml").read_text())
    ids = [s["id"] for s in spec["scenarios"]]
    assert {f"E{i}" for i in range(1, 13)} <= set(ids) and len(ids) == len(set(ids))
    for s in spec["scenarios"]:
        assert s["expect"] and s["call"] in ("analyze", "ask")
        if s.get("photo"):
            if not (cfg.root / "../strawberry-vision/data/raw").is_dir():
                pytest.skip("vision block photos not present (read-only data check)")
            assert (cfg.root / s["photo"]).exists(), s["id"]          # real test-split photos only
            assert s.get("photo_label") and s.get("photo_id"), s["id"]


def test_photo_eval_outcomes():
    from kb.photo_eval import outcome
    pest = {"pest_group": "spider_mites"}
    assert outcome(pest, "strawberry_spider_mite", "answered", "spider_mites") == "correct"
    assert outcome(pest, "strawberry_spider_mite", "answered", "thrips") == "wrong_advice"
    assert outcome(pest, "strawberry_spider_mite", "low_confidence", None) == "referred"
    assert outcome(pest, "strawberry_spider_mite", "healthy", None) == "missed"
    assert outcome(pest, "strawberry_spider_mite", "unknown_label", None) == "referred"
    assert outcome({"healthy": True}, "strawberry_healthy", "healthy", None) == "correct"
    assert outcome({"out_of_scope": True}, "strawberry_not_invertebrate", "unknown_label", None) == "correct"
    assert outcome({"out_of_scope": True}, "strawberry_not_invertebrate", "healthy", None) == "missed"
    assert outcome(None, "unsupported:A", "answered", "spider_mites") == "wrong_advice"
    assert outcome(None, "unsupported:A", "low_confidence", None) == "referred"
    assert outcome(None, "unsupported:A", "unknown_label", None) == "correct"


def test_call_marks_requests_as_eval_traffic(monkeypatch):
    import kb.e2e as e2e

    sent = []

    class Resp:
        status_code = 200

        def json(self):
            return {"status": "answered"}

    monkeypatch.setattr(e2e.requests, "post", lambda url, **kw: sent.append(kw["headers"]) or Resp())
    assert e2e._call(None, "http://x", "k", {"call": "ask", "question": "q"}) == (200, {"status": "answered"})
    assert sent == [{"X-API-Key": "k", "X-KB-Via": "eval"}]
