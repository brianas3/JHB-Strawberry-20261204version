"""The advisor's decision logic with a real Advisor on a tiny hermetic KB and a scripted LLM (tests/conftest.py):
retry or not, not answerable, broken output, which checker runs, expert hand-off, and the advice cache."""
import json

import pytest
import requests
from conftest import ABAMECTIN, ScriptedRouter
from test_integration import StubClients

from kb.integration import Integrator, InvalidInput
from kb.llm import LLMUnavailable

# Diagnosis sources for spider_mites come in DIAGNOSIS_CATEGORIES order: S1 identification, S2 damage,
# S3 monitoring ("Sample 60 midtier leaflets ... 5 mites per leaflet"), S4 cultural, S5 biological,
# S6 organic, S7 chemical (abamectin entry).
MONITOR = {"category": "monitoring", "text": "Sample 60 midtier leaflets per field each week.", "citations": ["S3"]}
CULTURAL = {"category": "cultural_control", "text": "Reduce dust on roads near fields.", "citations": ["S4"]}
INVENTED = {"category": "chemical_control", "text": "Spray 9 quarts every week.", "citations": ["S3"]}
NO_CITE = {"category": "chemical_control", "text": "Spray abamectin every week.", "citations": ["S99"]}


def answer(*steps, summary="Watch for mites and act early."):
    return {"answerable": True, "summary": summary, "confirm_in_field": "", "steps": list(steps)}


def verdicts(*vs):
    return {"verdicts": [{"id": f"C{i}", "verdict": v, "reason": "r"} for i, v in enumerate(vs, 1)]}


def cache_files(adv):
    return list(adv.cache_dir.glob("*.json")) if adv.cache_dir.exists() else []


# ---------------------------------------------------------------- PLAN #1
def test_all_steps_rejected_is_sources_only_not_answered_and_not_cached(make_advisor):
    adv = make_advisor(writer=[answer(NO_CITE, INVENTED, summary="Spray abamectin every week."),
                               answer(NO_CITE, summary="Spray abamectin every week.")])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert out["status"] == "sources_only" and out["reason"] == "invalid_llm_output"
    assert out["summary"] == "" and out["steps"] == [] and "abamectin" not in out["message"].lower()
    assert out["talk_to_expert"]["recommended"] and out["sources"]
    assert len(adv.router.calls) == 2                       # one retry with the problems listed
    assert "Fix these problems" in adv.router.calls[1][-1]["content"]
    assert cache_files(adv) == []                           # never cached


def test_all_steps_dropped_by_the_claim_check_is_sources_only(make_advisor):
    adv = make_advisor(writer=[answer(MONITOR, CULTURAL)], judge=[verdicts("unsupported", "unsupported", "supported")])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert out["status"] == "sources_only" and out["summary"] == ""
    assert out["validation"]["claims"]["verdicts"]["unsupported"] == 2
    assert cache_files(adv) == []


def test_question_answer_without_steps_is_not_answered(make_advisor):
    adv = make_advisor(writer=[answer(summary="Use any spray you like.")])     # answerable, no steps, no issues
    out = adv.ask("How do I control spider mites?")
    assert out["status"] == "sources_only" and out["summary"] == "" and out["talk_to_expert"]["recommended"]
    assert len(adv.router.calls) == 1                       # no issues to fix → no retry


# ---------------------------------------------------------------- PLAN #2
@pytest.mark.parametrize("judge_reply", [
    {"verdicts": [{"verdict": "supported"}, {"id": 3, "verdict": "unsupported"}, "C1", None]},   # no / bad ids
    {"verdicts": "all fine"}, {"verdicts": 7}, [1, 2], "not json"])
def test_malformed_judge_output_counts_as_unverified(make_advisor, judge_reply):
    adv = make_advisor(writer=[answer(MONITOR)], judge=[judge_reply])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert out["status"] == "answered" and [s["text"] for s in out["steps"]] == [MONITOR["text"]]
    assert out["steps"][0].get("support", "unverified") == "unverified"


def test_one_item_list_answer_is_unwrapped(make_advisor):
    adv = make_advisor(writer=[[answer(MONITOR)]], judge=[[verdicts("supported", "supported")]])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert out["status"] == "answered" and out["steps"][0]["support"] == "supported"


@pytest.mark.parametrize("reply", ["[]", "null", "42", '"text"', "[{}, {}]", '{"steps": {"a": 1}}',
                                   '{"steps": [null, 3, "x"]}', '{"steps": [{"text": "a", "citations": 5}]}'])
def test_broken_answer_shapes_degrade_to_sources_only(make_advisor, reply):
    adv = make_advisor(writer=[reply, reply])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert out["status"] == "sources_only" and out["talk_to_expert"]["recommended"]


# ---------------------------------------------------------------- PLAN #8: every branch of _generate
def test_invalid_json_then_valid_answer_is_retried_once(make_advisor):
    adv = make_advisor(writer=["Sure! Here you go", answer(MONITOR)], judge=[verdicts("supported", "supported")])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert out["status"] == "answered" and len(adv.router.calls) == 2
    assert adv.router.calls[1][-1]["content"] == "Return only the JSON object described."


def test_twice_invalid_json_is_sources_only(make_advisor):
    adv = make_advisor(writer=["nope", "still nope"])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert out["status"] == "sources_only" and out["issues"] == ["answer was not valid JSON"]


def test_partly_invalid_answer_keeps_good_steps_without_retry(make_advisor):
    adv = make_advisor(writer=[answer(MONITOR, INVENTED)], judge=[verdicts("supported", "supported")])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert out["status"] == "answered" and len(adv.router.calls) == 1
    assert [s["text"] for s in out["steps"]] == [MONITOR["text"]] and not out["validation"]["ok"]


def test_not_answerable_is_not_found_with_expert(make_advisor):
    adv = make_advisor(writer=[{"answerable": False, "summary": "The sources do not cover this.", "steps": []}])
    out = adv.ask("How do I grow bigger strawberries?")
    assert out["status"] == "not_found" and out["talk_to_expert"]["recommended"]
    assert out["reason"] == "The sources do not cover this."


def test_no_provider_is_sources_only_busy(make_advisor):
    adv = make_advisor(writer=[])                                         # every provider down
    out = adv.ask("How do I control spider mites?")
    assert out["status"] == "sources_only" and out["reason"] == "llm_unavailable" and "busy" in out["message"]


def src(sid, text, category):
    return {"id": sid, "url": f"https://ipm.ucanr.edu/test/{sid}/", "title": "T", "source_name": "UC IPM",
            "section": "", "category": category, "pest_group": "spider_mites", "tier": "supplementary",
            "updated": "2018-07", "score": 0.9, "text": text}


DOSE_SOURCES = [src("S1", ABAMECTIN, "chemical_control"),
                src("S2", "Spray a narrow range oil at 1 gallon per 100 gallons of water.", "organic_control")]
ENTRY_DOSE = {"category": "chemical_control", "text": "Abamectin (Agri-Mek SC) at 3.5 fl oz per acre.",
              "citations": ["S1"]}
OIL_DOSE = {"category": "organic_control", "text": "Narrow range oil at 1 gallon per 100 gallons of water.",
            "citations": ["S2"]}


@pytest.mark.parametrize("verify_claims, step, judge_calls, claims_status", [
    ("diagnosis", ENTRY_DOSE, 0, "attribution_checked"),   # one treatment entry → deterministic check, no judge
    ("diagnosis", OIL_DOSE, 1, "checked"),                 # not a treatment entry → the LLM judge decides
    ("off", OIL_DOSE, 0, None),                            # checks switched off
])
def test_which_checker_runs_for_a_live_dose_answer(make_advisor, verify_claims, step, judge_calls, claims_status):
    adv = make_advisor(writer=[answer(step, summary="")], judge=[verdicts("supported")])
    adv.a = dict(adv.a, verify_claims=verify_claims)
    out = adv._generate("question", DOSE_SOURCES, verify=False)
    assert out["status"] == "answered" and len(adv.judge_router.calls) == judge_calls
    assert (out["validation"]["claims"] or {}).get("status") == claims_status
    # a pesticide step always brings the label warning and the PCA hand-off
    if step is ENTRY_DOSE:
        assert out["talk_to_expert"]["recommended"] and "product label" in out["warnings"][0]


# ---------------------------------------------------------------- PLAN #8: cache and gates
def test_advice_cache_miss_writes_and_hit_needs_no_llm(make_advisor):
    adv = make_advisor(writer=[answer(MONITOR)], judge=[verdicts("supported", "supported")])
    first = adv.advise("strawberry_spider_mite", 0.9)
    assert first["status"] == "answered" and first["cached"] is False and len(cache_files(adv)) == 1
    adv.router.replies, adv.router.calls = [], []
    second = adv.advise("strawberry_spider_mite", 0.8)
    assert second["cached"] is True and adv.router.calls == [] and second["steps"] == first["steps"]
    assert second["message"].startswith("Possible spider mites: an AI photo prediction")
    third = adv.advise("strawberry_spider_mite", 0.8, use_cache=False)    # bypass → LLM (down) → sources only
    assert third["status"] == "sources_only"


def test_a_cached_answer_without_steps_is_ignored(make_advisor):
    adv = make_advisor(writer=[answer(MONITOR)], judge=[verdicts("supported", "supported")])
    adv.advise("strawberry_spider_mite", 0.9)
    path = cache_files(adv)[0]
    bad = json.loads(path.read_text()) | {"steps": [], "summary": "Spray abamectin every week."}
    path.write_text(json.dumps(bad))
    out = adv.advise("strawberry_spider_mite", 0.9)                     # LLM script used up → sources only
    assert out["status"] == "sources_only" and out["cached"] is False
    path.write_text("{broken")
    assert adv.advise("strawberry_spider_mite", 0.9)["status"] == "sources_only"


def test_low_confidence_and_unknown_labels_need_no_llm(make_advisor):
    adv = make_advisor(writer=[])
    low = adv.advise("strawberry_spider_mite", 0.05)
    assert low["status"] == "low_confidence" and low["talk_to_expert"]["recommended"] and not low.get("steps")
    assert adv.advise("no_such_label", 0.99)["status"] == "unknown_label"
    assert adv.router.calls == []


def test_every_request_is_logged_with_its_via(make_advisor):
    adv = make_advisor(writer=[])
    adv.advise("strawberry_healthy", 0.9, via="eval")
    adv.advise("strawberry_healthy", 0.9)
    lines = [json.loads(x) for x in adv.log_path.read_text().splitlines()]
    assert [x["via"] for x in lines] == ["eval", "test"]


# ---------------------------------------------------------------- PLAN #8: integration with the real advisor
def test_photo_flow_with_the_real_advisor_and_a_fake_llm(make_advisor, kb_cfg):
    adv = make_advisor(writer=[answer(MONITOR)], judge=[verdicts("supported", "supported")])
    clients = StubClients(vision={"label": "strawberry_spider_mite", "confidence": 0.9, "image_ok": True},
                          risk={"status": "ok", "level": "high", "reason": "hot and dusty"})
    out = Integrator(kb_cfg, adv, clients).analyze(county="Ventura", image=b"x", filename="a.jpg", via="eval")
    assert out["status"] == "answered" and out["advice"]["steps"][0]["citations"] == ["S3"]
    assert out["message"].endswith("Today's Spider mites risk in Ventura: HIGH — hot and dusty.")
    assert clients.risk_calls == [("Ventura", "spider_mites")]
    line = json.loads((kb_cfg.root / kb_cfg.data["integration"]["diagnosis_log"]).read_text().splitlines()[-1])
    assert line["via"] == "eval" and line["status"] == "answered"


def test_writer_down_still_gives_risk_and_sources(make_advisor, kb_cfg):
    adv = make_advisor(writer=[])
    clients = StubClients(vision_url=None, risk={"status": "ok", "level": "low"})
    out = Integrator(kb_cfg, adv, clients).analyze(county="Ventura", label="strawberry_spider_mite", confidence=0.9)
    assert out["status"] == "sources_only" and out["risk"]["level"] == "low" and out["talk_to_expert"]["recommended"]


@pytest.mark.parametrize("kwargs", [{"label": "strawberry_spider_mite"},
                                    {"label": "strawberry_spider_mite", "confidence": float("nan")},
                                    {"label": "strawberry_spider_mite", "confidence": 1.5},
                                    {"label": "strawberry_spider_mite", "confidence": True},
                                    {"label": "strawberry_spider_mite", "confidence": 0.9, "county": "x" * 61}])
def test_integrator_rejects_bad_inputs_before_logging(make_advisor, kb_cfg, kwargs):
    integ = Integrator(kb_cfg, make_advisor(), StubClients(vision_url=None))
    with pytest.raises(InvalidInput):
        integ.analyze(**kwargs)
    assert not (kb_cfg.root / kb_cfg.data["integration"]["diagnosis_log"]).exists()


def test_non_finite_vision_confidence_is_a_vision_failure(make_advisor, kb_cfg, monkeypatch):
    from kb.integration import PartnerClients

    class Reply:
        def raise_for_status(self):
            pass

        def json(self):
            return {"label": "strawberry_spider_mite", "confidence": float("nan")}

    monkeypatch.setattr(requests, "post", lambda *a, **k: Reply())
    clients = PartnerClients(kb_cfg)
    clients.vision_url = "http://vision.invalid/vision"
    out = Integrator(kb_cfg, make_advisor(), clients).analyze(county="X", image=b"x")
    assert out["status"] == "vision_unavailable"


def test_scripted_router_reports_unavailable_when_used_up():
    with pytest.raises(LLMUnavailable):
        ScriptedRouter().chat([])
