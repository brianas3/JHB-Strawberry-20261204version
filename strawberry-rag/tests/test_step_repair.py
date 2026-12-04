"""PLAN #9 experiment paths (KB_STEP_REPAIR, kb repair-answers): one repair pass after the claim judge. Off unless the
switch is set; hermetic KB and scripted LLMs (tests/conftest.py)."""
import json

import pytest
from conftest import FakeEmbedder, ScriptedRouter
from test_decisions import CULTURAL, MONITOR, answer, verdicts

from kb import advisor as advisor_module
from kb import answer_eval
from kb.advisor import Advisor

SHORT = "Sample 60 midtier leaflets per field."


def test_without_the_switch_the_writer_is_never_asked_to_repair(make_advisor):
    adv = make_advisor(writer=[answer(MONITOR, CULTURAL)], judge=[verdicts("partial", "supported", "supported")])
    out = adv.advise("strawberry_spider_mite", 0.9)
    assert len(adv.router.calls) == 1 and len(adv.judge_router.calls) == 1
    assert out["steps"][0]["text"] == MONITOR["text"] and out["steps"][0]["support"] == "partial"
    assert "repair" not in out["validation"]["claims"]


def test_rewrite_switch_replaces_the_partial_step_and_checks_the_result_again(make_advisor, monkeypatch):
    monkeypatch.setattr(advisor_module, "STEP_REPAIR", "rewrite")
    adv = make_advisor(writer=[answer(MONITOR, CULTURAL), {"steps": [{"id": "P1", "text": SHORT}]}],
                       judge=[verdicts("partial", "supported", "supported"), verdicts("supported", "supported", "supported")])
    out = adv.advise("strawberry_spider_mite", 0.9, use_cache=False)
    assert [s["text"] for s in out["steps"]] == [SHORT, CULTURAL["text"]]
    assert all(s["support"] == "supported" for s in out["steps"])
    claims = out["validation"]["claims"]
    assert claims["repair"]["rewritten"] == 1 and claims["first_check"]["partial"] == 1
    assert claims["verdicts"] == {"supported": 3}                  # the shown verdicts are the second check's
    sent = adv.router.calls[1][1]["content"]
    assert sent.startswith(f"P1: {MONITOR['text']}") and "VERDICT" not in sent and CULTURAL["text"] not in sent


def test_a_repaired_step_the_second_check_rejects_is_still_dropped(make_advisor, monkeypatch):
    monkeypatch.setattr(advisor_module, "STEP_REPAIR", "selfcheck")
    adv = make_advisor(writer=[answer(MONITOR, CULTURAL), {"steps": [{"id": "F1", "text": SHORT}]}],
                       judge=[verdicts("supported", "unsupported", "supported"), verdicts("supported", "unsupported")])
    out = adv.advise("strawberry_spider_mite", 0.9, use_cache=False)
    assert [s["text"] for s in out["steps"]] == [MONITOR["text"]]
    # selfcheck sends the unsupported step with the judge's verdict and reason
    assert "F1: " + CULTURAL["text"] + "\nVERDICT: unsupported. Reason: r" in adv.router.calls[1][1]["content"]


@pytest.fixture
def adv(make_advisor):
    return make_advisor()


SOURCES = [{"id": "S1", "text": "Sample 60 midtier leaflets. Treat at 5 mites per leaflet."},
           {"id": "S2", "text": "Reduce dust on roads."}]


def steps(*pairs):
    return [{"category": "monitoring", "text": t, "citations": [c], "support": v, "support_note": "adds detail"}
            for t, c, v in pairs]


def test_repair_drops_empty_keeps_invalid_and_missing_fixes(adv):
    flagged = steps(("Sample 60 leaflets weekly.", "S1", "partial"), ("Treat at 5 mites early.", "S1", "partial"),
                    ("Reduce dust daily.", "S2", "partial"), ("Reduce dust on roads.", "S2", "supported"))
    adv.router = ScriptedRouter([{"steps": [{"id": "P1", "text": "Sample 99 leaflets."},  # number not in S1
                                            {"id": "P2", "text": ""}]}])                 # P3 missing
    out, info = adv.repair_steps(flagged, SOURCES, "rewrite")
    assert [s["text"] for s in out] == ["Sample 60 leaflets weekly.", "Reduce dust daily.", "Reduce dust on roads."]
    assert (info["dropped"], info["kept_original"], info["rewritten"]) == (1, 2, 0)
    assert all(set(s) == {"category", "text", "citations"} for s in out)


def test_rewrite_leaves_unsupported_steps_to_the_judge_and_an_outage_changes_nothing(adv):
    flagged = steps(("Reduce dust daily.", "S2", "unsupported"), ("Sample 60 leaflets weekly.", "S1", "partial"))
    adv.router = ScriptedRouter([])                                                       # writer down
    out, info = adv.repair_steps(flagged, SOURCES, "rewrite")
    assert info["status"] == "unavailable" and info["flagged"] == 1
    assert [s["text"] for s in out] == [s["text"] for s in flagged]


def test_verdict_steps_puts_the_judge_verdicts_back_on_the_original_steps():
    original = [{"text": "a", "citations": ["S1"]}, {"text": "b", "citations": ["S2"]}, {"text": "c", "citations": ["S1"]}]
    judged = [{"text": "a", "support": "partial", "support_note": "x"}, {"text": "c", "support": "unverified"}]
    out = Advisor.verdict_steps(original, judged, [{"text": "b", "reason": "not in text"}])
    assert [(s["text"], s["support"], s["support_note"]) for s in out] == [
        ("a", "partial", "x"), ("b", "unsupported", "not in text"), ("c", "unverified", "")]


def test_repair_answers_writes_a_new_report_and_a_row_left_without_steps_is_no_longer_answered(kb_cfg, monkeypatch):
    reports = kb_cfg.path("reports_dir")
    reports.mkdir(parents=True, exist_ok=True)
    cited = [{"id": "S1", "url": "https://x/", "section": "Monitoring"}]

    def row(q, kind, status, step_text, verdict):
        st = {"category": "monitoring", "text": step_text, "citations": ["S1"]}
        r = {"provider": "p", "kind": kind, "question": q, "status": status,
             "expected_status": "answered" if kind == "in_scope" else "not_found", "pest_ok": True, "category_ok": None,
             "steps_kept": 1, "steps_dropped": 0, "latency_s": 1.0, "steps": [st] if status == "answered" else [],
             "cited": cited if status == "answered" else [], "correct_status": True}
        if status == "answered":
            r["claims"] = {"status": "checked", "verdicts": {verdict: 1}, "dropped": []}
            r["judged_steps"] = [st | {"support": verdict, "support_note": "adds"}]
        return r

    base = {"evaluated_at": "t", "query_file": "q.yaml", "summary": {"p": {"model": "m"}}, "claims_judge": {},
            "results": [row("q1", "in_scope", "answered", "Check weekly.", "partial"),
                        row("q2", "in_scope", "answered", "Check leaves.", "supported"),
                        row("q3", "out_of_scope", "not_found", "", "")]}
    (reports / "answer_eval_base.json").write_text(json.dumps(base), encoding="utf-8")
    monkeypatch.setattr(advisor_module, "Embedder", FakeEmbedder)
    monkeypatch.setattr(answer_eval, "_router_for", lambda cfg, p: ScriptedRouter([{"steps": [{"id": "P1", "text": ""}]}]))

    out = answer_eval.repair_answers(kb_cfg, "base", "fixed", "rewrite")
    assert out["lost_answer"] == 1 and out["summary"]["p"]["in_scope_answered"] == "1/2"
    new = json.loads((reports / "answer_eval_fixed.json").read_text(encoding="utf-8"))
    assert [r["status"] for r in new["results"]] == ["sources_only", "answered", "not_found"]
    assert "claims" not in new["results"][1] and "claims_judge" not in new      # to be judged again from scratch
    with pytest.raises(SystemExit):
        answer_eval.repair_answers(kb_cfg, "base", "fixed", "rewrite")             # never overwrites
