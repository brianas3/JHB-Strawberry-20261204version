import pytest
import requests

from kb import llm as llm_mod
from kb.advisor import Advisor, _clip
from kb.config import load_config
from kb.llm import LLMRouter, LLMUnavailable, parse_json


class FakeResponse:
    def __init__(self, status, content="", headers=None):
        self.status_code, self._content, self.headers, self.text = status, content, headers or {}, ""

    def json(self):
        return {"choices": [{"message": {"content": self._content}}]}


def router(monkeypatch, behaviours, providers=None):
    cfg = load_config()
    cfg.data["llm"]["providers"] = providers or [
        {"name": "local", "base_url": "http://local/v1", "model": "m1", "api_key_env": None},
        {"name": "cloud-a", "base_url": "http://a/v1", "model": "m2", "api_key_env": "A_KEY"},
        {"name": "cloud-b", "base_url": "http://b/v1", "model": "m3", "api_key_env": "B_KEY"},
    ]
    monkeypatch.setenv("A_KEY", "x")
    monkeypatch.setenv("B_KEY", "y")
    calls = []

    def fake_post(url, json, headers, timeout):
        calls.append(url)
        b = behaviours[url.split("/")[2]]
        if isinstance(b, Exception):
            raise b
        return b

    monkeypatch.setattr(llm_mod.requests, "post", fake_post)
    return LLMRouter(cfg), calls


def test_rolls_to_next_provider_and_cools_down_failed_ones(monkeypatch):
    r, calls = router(monkeypatch, {"local": requests.ConnectionError(), "a": FakeResponse(429),
                                    "b": FakeResponse(200, '{"ok": 1}')})
    out = r.chat([{"role": "user", "content": "hi"}])
    assert out["provider"] == "cloud-b" and [a["result"] for a in out["attempts"]] == ["unreachable", "http_429", "ok"]
    calls.clear()
    out = r.chat([{"role": "user", "content": "again"}])
    assert calls == ["http://b/v1/chat/completions"]          # failed providers are skipped while cooling down
    assert [s["cooldown_remaining_s"] > 0 for s in r.status()] == [True, True, False]


def test_unconfigured_provider_is_skipped_and_all_failing_raises(monkeypatch):
    r, _ = router(monkeypatch, {"local": FakeResponse(503), "a": FakeResponse(200, "{}"), "b": FakeResponse(500)})
    monkeypatch.delenv("A_KEY")
    with pytest.raises(LLMUnavailable) as e:
        r.chat([{"role": "user", "content": "hi"}])
    assert [a["result"] for a in e.value.attempts] == ["http_503", "not_configured", "http_500"]


def test_strict_json_rejection_is_retried_without_json_mode(monkeypatch):
    cfg_providers = [{"name": "groq", "base_url": "http://g/v1", "model": "m", "api_key_env": None}]
    replies = [FakeResponse(400), FakeResponse(200, 'Sure: {"ok": 1}')]
    replies[0].text = '{"error":{"code":"json_validate_failed"}}'
    bodies = []

    def fake_post(url, json, headers, timeout):
        bodies.append(dict(json))
        return replies.pop(0)

    r, _ = router(monkeypatch, {}, providers=cfg_providers)
    monkeypatch.setattr(llm_mod.requests, "post", fake_post)
    out = r.chat([{"role": "user", "content": "hi"}])
    assert parse_json(out["text"]) == {"ok": 1}
    assert "response_format" in bodies[0] and "response_format" not in bodies[1]


def test_retry_after_parsing():
    assert llm_mod._seconds("7.66") == 7.66 and llm_mod._seconds("0") == 1.0
    assert llm_mod._seconds(None) is None and llm_mod._seconds("Wed, 21 Oct 2026 07:28:00 GMT") is None


def test_parse_json_tolerates_fences():
    assert parse_json('```json\n{"a": 1}\n```') == {"a": 1}


SOURCES = [{"id": "S1", "text": "Apply sprays when one lygus nymph is found in 20 plants sampled."},
           {"id": "S2", "text": "Release 10,000 to 20,000 predatory mites per acre."}]


def test_validator_keeps_supported_steps_and_drops_unsupported_ones():
    draft = {"summary": "Monitor weekly.", "confirm_in_field": "Use a beat sheet (S1).",
             "steps": [{"category": "monitoring", "text": "Treat at 1 nymph per 20 plants.", "citations": ["S1"]},
                       {"category": "biological_control", "text": "Release 10,000 to 20,000 mites per acre.",
                        "citations": ["S2"]},
                       {"category": "chemical_control", "text": "Spray 2 pints per acre.", "citations": ["S1"]},
                       {"category": "monitoring", "text": "Check traps.", "citations": ["S9"]},
                       {"category": "not-a-category", "text": "Keep weeds down.", "citations": ["S1"]}]}
    answer, issues = Advisor._validate(None, draft, SOURCES)
    assert [s["text"] for s in answer["steps"]] == ["Treat at 1 nymph per 20 plants.",
                                                    "Release 10,000 to 20,000 mites per acre.", "Keep weeds down."]
    assert answer["steps"][-1]["category"] == "management"
    assert any("numbers not in its cited sources: 2" in i for i in issues)
    assert any("no valid citation" in i for i in issues)


def test_validator_blanks_summary_with_invented_numbers():
    answer, issues = Advisor._validate(None, {"summary": "Use 3 sprays.", "steps": []}, SOURCES)
    assert answer["summary"] == "" and issues


class StubRouter:
    def __init__(self, text=None, fail=False):
        self.text, self.fail = text, fail

    def chat(self, messages, json_mode=True):
        if self.fail:
            raise LLMUnavailable([])
        return {"text": self.text, "provider": "stub", "model": "judge", "latency_s": 0}


def test_judge_drops_unsupported_steps_and_unsupported_summary():
    adv = Advisor.__new__(Advisor)
    adv.router = adv.judge_router = StubRouter('{"verdicts": [{"id": "C1", "verdict": "supported"}, '
                            '{"id": "C2", "verdict": "unsupported", "reason": "not in text"}, '
                            '{"id": "C3", "verdict": "partial"}]}')
    answer = {"summary": "Monitor and treat.", "confirm_in_field": "",
              "steps": [{"category": "monitoring", "text": "Treat at 1 nymph per 20 plants.", "citations": ["S1"]},
                        {"category": "cultural_control", "text": "Avoid nitrogen.", "citations": ["S2"]}]}
    out, info = adv._judge(answer, SOURCES)
    assert [s["text"] for s in out["steps"]] == ["Treat at 1 nymph per 20 plants."]
    unverified_summary = Advisor.__new__(Advisor)
    unverified_summary.router = unverified_summary.judge_router = StubRouter(
        '{"verdicts": [{"id": "C1", "verdict": "supported"}]}')
    kept, _ = unverified_summary._judge({"summary": "Monitor.", "confirm_in_field": "", "steps": answer["steps"][:1]},
                                        SOURCES)
    assert kept["summary"] == "Monitor."      # no verdict → kept, like steps
    assert out["steps"][0]["support"] == "supported" and out["summary"] == ""
    assert info["dropped"][0]["reason"] == "not in text" and info["summary_removed"]


def test_partial_step_keeps_the_judges_reason():
    adv = Advisor.__new__(Advisor)
    adv.router = adv.judge_router = StubRouter(
        '{"verdicts": [{"id": "C1", "verdict": "partial", "reason": "source gives no interval"}, '
        '{"id": "C2", "verdict": "supported", "reason": "matches"}]}')
    answer = {"summary": "", "confirm_in_field": "",
              "steps": [{"category": "monitoring", "text": "Sample weekly.", "citations": ["S1"]},
                        {"category": "monitoring", "text": "Sample plants.", "citations": ["S1"]}]}
    out, _ = adv._judge(answer, SOURCES)
    assert out["steps"][0]["support_note"] == "source gives no interval"
    assert "support_note" not in out["steps"][1]
    long = "word " * 80
    assert _clip(long).endswith("word…") and len(_clip(long)) <= 241


def test_judge_unavailable_keeps_answer_unverified():
    adv = Advisor.__new__(Advisor)
    adv.router = adv.judge_router = StubRouter(fail=True)
    answer = {"summary": "x", "confirm_in_field": "", "steps": [{"category": "monitoring", "text": "y",
                                                                  "citations": ["S1"]}]}
    out, info = adv._judge(answer, SOURCES)
    assert out == answer and info == {"status": "unverified"}


class JsonResponse:
    def __init__(self, status, payload, headers=None):
        self.status_code, self._payload, self.headers, self.text = status, payload, headers or {}, ""

    def json(self):
        return self._payload


def _openrouter_router(monkeypatch, remaining, post_reply):
    cfg = load_config()
    cfg.data["llm"]["providers"] = [
        {"name": "openrouter", "base_url": "http://or/api/v1", "model": "a:free", "api_key_env": "OR_KEY",
         "fallback_models": ["b:free", "c:free"], "quota_check": "openrouter"},
        {"name": "local", "base_url": "http://local/v1", "model": "m", "api_key_env": None}]
    monkeypatch.setenv("OR_KEY", "k")
    posted = []
    monkeypatch.setattr(llm_mod.requests, "get", lambda url, timeout, headers: JsonResponse(
        200, {"data": {"free_model_daily_requests": {"remaining": remaining, "limit": 50}}}))

    def fake_post(url, json, headers, timeout):
        posted.append((url, json))
        return post_reply if "or/" in url else JsonResponse(200, {"choices": [{"message": {"content": "{}"}}]})

    monkeypatch.setattr(llm_mod.requests, "post", fake_post)
    return LLMRouter(cfg), posted


def test_openrouter_models_array_and_reported_model(monkeypatch):
    reply = JsonResponse(200, {"model": "b:free", "choices": [{"message": {"content": '{"ok": 1}'}}]})
    r, posted = _openrouter_router(monkeypatch, remaining=49, post_reply=reply)
    out = r.chat([{"role": "user", "content": "hi"}])
    assert posted[0][1]["models"] == ["a:free", "b:free", "c:free"]
    assert out["provider"] == "openrouter" and out["model"] == "b:free"     # the model that actually answered
    assert r.status()[0]["quota"]["free_requests_remaining"] == 48


def test_openrouter_skipped_without_a_request_when_daily_quota_is_spent(monkeypatch):
    r, posted = _openrouter_router(monkeypatch, remaining=0, post_reply=None)
    out = r.chat([{"role": "user", "content": "hi"}])
    assert [a["result"] for a in out["attempts"]] == ["quota_exhausted", "ok"]
    assert all("or/" not in url for url, _ in posted)                      # no wasted call
    assert r.status()[0]["cooldown_reason"] == "free daily requests used up"


def test_groq_daily_budget_header_and_reset_parsing(monkeypatch):
    cfg = load_config()
    cfg.data["llm"]["providers"] = [{"name": "groq", "base_url": "http://g/v1", "model": "m", "api_key_env": None}]
    reply = JsonResponse(200, {"choices": [{"message": {"content": "{}"}}]},
                         {"x-ratelimit-remaining-requests": "0", "x-ratelimit-reset-requests": "1h2m3.5s"})
    monkeypatch.setattr(llm_mod.requests, "post", lambda url, json, headers, timeout: reply)
    r = LLMRouter(cfg)
    r.chat([{"role": "user", "content": "hi"}])
    st = r.status()[0]
    assert st["cooldown_reason"] == "daily request limit reached" and 3700 < st["cooldown_remaining_s"] <= 3724
    assert llm_mod._duration("697ms") == 1.0 and llm_mod._duration("7.66s") == 7.66


def test_rate_limit_reset_header_in_epoch_ms():
    import time as _t
    wait = llm_mod._cooldown_from_headers({"X-RateLimit-Reset": str((_t.time() + 90) * 1000)})
    assert 85 < wait <= 90
    assert llm_mod._cooldown_from_headers({"Retry-After": "12"}) == 12.0


def test_router_only_with_model_override():
    r = LLMRouter(load_config(), only=["local-ollama@qwen2.5:14b", "groq"])
    assert [(p["name"], p["model"]) for p in r.providers] == [("local-ollama", "qwen2.5:14b"),
                                                             ("groq", "openai/gpt-oss-120b")]


def test_extra_body_sent_and_empty_reasoning_output_rolls_over(monkeypatch):
    cfg = load_config()
    cfg.data["llm"]["providers"] = [
        {"name": "or", "base_url": "http://or/v1", "model": "a", "api_key_env": None,
         "extra_body": {"reasoning": {"effort": "none"}}},
        {"name": "local", "base_url": "http://local/v1", "model": "m", "api_key_env": None}]
    bodies = []

    def fake_post(url, json, headers, timeout):
        bodies.append(json)
        if "or/" in url:
            return JsonResponse(200, {"choices": [{"message": {"content": ""}, "finish_reason": "length"}]})
        return JsonResponse(200, {"choices": [{"message": {"content": '{"ok": 1}'}}]})

    monkeypatch.setattr(llm_mod.requests, "post", fake_post)
    out = LLMRouter(cfg).chat([{"role": "user", "content": "hi"}])
    assert bodies[0]["reasoning"] == {"effort": "none"} and "reasoning" not in bodies[1]
    assert out["provider"] == "local" and out["attempts"][0]["result"] == "empty_output"


def test_hard_wall_clock_timeout(monkeypatch):
    import time as _t

    def slow_post(url, json, headers, timeout):
        _t.sleep(timeout + 10)

    monkeypatch.setattr(llm_mod.requests, "post", slow_post)
    started = _t.monotonic()
    with pytest.raises(requests.Timeout):
        llm_mod._post("http://slow", {}, {}, timeout=0.2)
    assert _t.monotonic() - started < 7


BIF = ("Treatment option B: BIFENTHRIN*\n- Example trade name: Brigade WSB; Amount per acre: Label rates; "
       "REI‡ (hours): 12; PHI‡ (days): 0\nMode-of-action group: 3A")
FLO = ("Treatment option C: FLONICAMID\n- Example trade name: Beleaf 50SG; Amount per acre: 2.8 oz; "
       "REI‡ (hours): 12; PHI‡ (days): 0\nMode-of-action group: 9C\nComments: Apply when lygus bug first appear.")
NAR = "Spray a narrow range oil at 1 gallon per 100 gallons of water."


def test_product_names_from_treatment_entry():
    from kb.advisor import _product_names
    assert _product_names(BIF) == ["bifenthrin", "brigade"]
    assert _product_names("Treatment option A: NALED PLUS THIAMETHOXAM\n- Example trade name: Dibrom 8E; x") == \
        ["naled", "thiamethoxam", "dibrom"]


def test_attribution_check_catches_a_dose_moved_to_another_product():
    from kb.advisor import _attribution_ok
    by_id = {"S1": {"id": "S1", "text": BIF}, "S2": {"id": "S2", "text": FLO}, "S3": {"id": "S3", "text": NAR}}
    ok = {"text": "Flonicamid (Beleaf 50SG) at 2.8 oz per acre; REI 12 hours.", "citations": ["S2"]}
    moved = {"text": "Bifenthrin (Brigade WSB) at 2.8 oz per acre.", "citations": ["S1", "S2"]}
    both = {"text": "Use bifenthrin (REI 12 hours) or flonicamid at 2.8 oz per acre.", "citations": ["S1", "S2"]}
    narrative = {"text": "Oil at 1 gallon per 100 gallons of water.", "citations": ["S3"]}
    unnamed = {"text": "Apply 2.8 oz per acre.", "citations": ["S2"]}
    assert _attribution_ok(ok, by_id) is True
    assert _attribution_ok(moved, by_id) is False          # 2.8 oz belongs to flonicamid, not bifenthrin
    assert _attribution_ok(both, by_id) is True
    assert _attribution_ok(narrative, by_id) is None       # not a treatment entry → LLM judge decides
    assert _attribution_ok(unnamed, by_id) is None         # no product named → LLM judge decides


def test_balance_caps_treatment_entries_unless_products_are_asked_for():
    def hit(i, treatment):
        return {"id": str(i), "text": "header\n\n" + ("Treatment option A: X" if treatment else "Monitor weekly.")}
    pool = [hit(0, True), hit(1, True), hit(2, True), hit(3, True), hit(4, False), hit(5, False), hit(6, True)]
    picked = Advisor._balance(pool, 4, products_wanted=False)
    assert [h["id"] for h in picked] == ["0", "1", "4", "5"]
    assert [h["id"] for h in Advisor._balance(pool, 4, products_wanted=True)] == ["0", "1", "2", "3"]
    assert len(Advisor._balance(pool[:3], 4, products_wanted=False)) == 3   # tops up from skipped entries


def test_product_intent_detection():
    from kb.advisor import PRODUCT_INTENT
    assert PRODUCT_INTENT.search("Which insecticides control leafrollers?")
    assert PRODUCT_INTENT.search("When should I spray for lygus bugs?")
    assert not PRODUCT_INTENT.search("What is the treatment threshold for western flower thrips?")


def test_every_label_is_known_to_the_real_kb(real_kb):
    import yaml
    cfg = real_kb
    labels = yaml.safe_load((cfg.root / "labels.yaml").read_text())["labels"]
    groups = {c["metadata"]["pest_group"] for c in __import__("kb.chunk", fromlist=["load_chunks"]).load_chunks(cfg)}
    scope = set(cfg.scope["pest_groups"])
    for name, entry in labels.items():           # every label resolves to something the advisor can handle
        assert entry.get("healthy") or entry.get("out_of_scope") or entry["pest_group"] in groups, name
        assert entry.get("healthy") or entry.get("out_of_scope") or entry["pest_group"] in scope, name   # 21 pests
    assert not groups & set(cfg.scope["exclude_pest_groups"])                # off-list pages are not indexed


def test_label_gates_out_of_scope_and_healthy(tmp_path):
    import threading

    import yaml

    from kb.config import load_config
    cfg = load_config()
    labels = yaml.safe_load((cfg.root / "labels.yaml").read_text())["labels"]
    adv = Advisor.__new__(Advisor)
    adv.labels, adv.via, adv._log_lock, adv.a = labels, "test", threading.Lock(), cfg.data["advisor"]
    adv.log_path = tmp_path / "requests.jsonl"
    out = adv.advise("strawberry_not_invertebrate", 0.95)
    assert out["status"] == "unknown_label" and "disease" in out["message"]
    other = adv.advise("strawberry_other_invertebrate", 0.9)
    assert other["status"] == "unknown_label" and "beneficial" in other["message"]
    assert out["talk_to_expert"]["recommended"]
    whitefly = adv.advise("strawberry_whiteflies", 0.99)                   # decision D1: recognised, not advised
    assert whitefly["status"] == "unknown_label" and "not one of the strawberry pests" in whitefly["message"]
    assert whitefly["talk_to_expert"]["recommended"] and not whitefly.get("steps")
    assert adv.advise("strawberry_healthy", 0.9)["status"] == "healthy"


def test_off_list_pest_question_is_declined_before_any_llm_call(tmp_path, real_kb):
    import threading

    cfg = real_kb
    adv = Advisor.__new__(Advisor)
    adv.cfg, adv.a, adv.via, adv._log_lock = cfg, cfg.data["advisor"], "test", threading.Lock()
    adv.log_path = tmp_path / "requests.jsonl"
    assert adv._names_only_excluded_pest("How do I control whiteflies on strawberries?")
    assert adv._names_only_excluded_pest("Is the vinegar fly a pest of strawberry?")
    assert not adv._names_only_excluded_pest("Do aphids or whiteflies cause sticky leaves?")   # in-scope pest named
    assert not adv._names_only_excluded_pest("How do I control thrips?")
    out = adv.ask("How do I control whiteflies on strawberries?")     # no router, no retrieval: would crash if called
    assert out["status"] == "not_found" and out["talk_to_expert"]["recommended"]


def test_supporting_only_page_never_answers_alone():
    from kb.config import load_config
    cfg = load_config()
    adv = Advisor.__new__(Advisor)
    adv.cfg = cfg
    tips = next(e["url"] for e in cfg.crawl["extra_urls"] if e.get("supporting_only"))
    pest = "https://ipm.ucanr.edu/home-and-landscape/snails-and-slugs/"
    only_tips = {"steps": [{"text": "x", "citations": ["S1"]}],
                 "sources": [{"id": "S1", "url": tips}, {"id": "S2", "url": pest}]}
    with_pest = {"steps": [{"text": "x", "citations": ["S1"]}, {"text": "y", "citations": ["S2"]}],
                 "sources": [{"id": "S1", "url": tips}, {"id": "S2", "url": pest}]}
    assert adv._only_supporting_cited(only_tips)
    assert not adv._only_supporting_cited(with_pest)
