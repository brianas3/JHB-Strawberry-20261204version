import json
import logging
import threading
import time

import pytest

from kb import answer_eval
from kb import llm as llm_mod
from kb.config import load_config
from kb.llm import LLMRouter, LLMUnavailable, TokenLedger

MSG = [{"role": "user", "content": "hi"}]
TPD_429 = ("Rate limit reached for model `m-big` in organization `org_x` service tier `on_demand` on tokens per "
           "day (TPD): Limit 200000, Used 198927, Requested 2128. Please try again in 7m36s.")


class Reply:
    def __init__(self, status=200, data=None, headers=None, text=""):
        self.status_code, self._data, self.headers, self.text = status, data, headers or {}, text

    def json(self):
        if isinstance(self._data, Exception):
            raise self._data
        return self._data


def ok(content='{"ok": 1}', **extra):
    return Reply(200, {"choices": [{"message": {"content": content}}], **extra})


def _cfg(tmp_path, providers, **llm):
    cfg = load_config()
    cfg.data["llm"]["providers"] = providers
    cfg.data["llm"]["token_log"] = str(tmp_path / "llm_tokens.json")
    cfg.data["llm"].update(llm)
    return cfg


def _groq(name="groq", model="m-big", **extra):
    return {"name": name, "base_url": "http://g/v1", "model": model, "api_key_env": None,
            "daily_token_limit": 200000, **extra}


LOCAL = {"name": "local", "base_url": "http://local/v1", "model": "m", "api_key_env": None}


def _fake_post(monkeypatch, reply_for):
    calls = []

    def fake_post(url, json, headers, timeout):
        calls.append((url, json.get("model")))
        return reply_for(url, json)

    monkeypatch.setattr(llm_mod.requests, "post", fake_post)
    return calls


# ---------------------------------------------------------------- PLAN #2: broken reply shapes
@pytest.mark.parametrize("content", [[{"type": "text", "text": "hi"}], {"text": "hi"}, 42, True])
def test_non_text_content_is_empty_output_and_next_provider_answers(monkeypatch, tmp_path, content):
    calls = _fake_post(monkeypatch, lambda url, body: ok(content) if "bad/" in url else ok())
    bad = {"name": "bad", "base_url": "http://bad/v1", "model": "x", "api_key_env": None}
    out = LLMRouter(_cfg(tmp_path, [bad, LOCAL])).chat(MSG)
    assert out["provider"] == "local" and len(calls) == 2
    assert out["attempts"][0]["result"] == "empty_output"
    assert out["attempts"][0]["content_type"] == type(content).__name__


@pytest.mark.parametrize("reply", [
    Reply(200, ValueError("not json")), Reply(200, ["not", "a", "dict"]), Reply(200, {"choices": "x"}),
    Reply(200, {"choices": []}), Reply(200, {"choices": ["x"]}), Reply(200, {"choices": [{"message": "x"}]}),
    Reply(200, {"choices": [{}]})])
def test_malformed_reply_is_bad_response_and_only_llm_unavailable_escapes(monkeypatch, tmp_path, reply):
    _fake_post(monkeypatch, lambda url, body: reply)
    with pytest.raises(LLMUnavailable) as e:
        LLMRouter(_cfg(tmp_path, [LOCAL])).chat(MSG)
    assert [a["result"] for a in e.value.attempts] == ["bad_response"]


def test_odd_headers_and_model_field_do_not_crash(monkeypatch, tmp_path):
    _fake_post(monkeypatch, lambda url, body: Reply(200, {"model": 7, "choices": [{"message": {"content": "{}"}}]},
                                                    {"x-ratelimit-remaining-requests": "lots"}))
    out = LLMRouter(_cfg(tmp_path, [LOCAL])).chat(MSG)
    assert out["model"] == "m" and out["provider"] == "local"


# ---------------------------------------------------------------- PLAN #5: pools and queue time
def test_twelve_concurrent_slow_calls_all_succeed_without_cooldown(monkeypatch, tmp_path):
    """Done when (#5): 12 slow calls on a pool of 8 — queue time no longer counts toward the timeout."""
    monkeypatch.setattr(llm_mod, "WALL_CLOCK_GRACE", 0.5)
    running, peak, lock = [0], [0], threading.Lock()

    def slow_post(url, json, headers, timeout):
        with lock:
            running[0] += 1
            peak[0] = max(peak[0], running[0])
        time.sleep(0.6)       # longer than the 0.5 s timeout; within the 1.0 s wall-clock limit
        with lock:
            running[0] -= 1
        return ok()

    monkeypatch.setattr(llm_mod.requests, "post", slow_post)
    r = LLMRouter(_cfg(tmp_path, [dict(LOCAL, timeout_seconds=0.5)], max_concurrent=8))
    results = []

    def ask():
        try:
            results.append(r.chat(MSG)["attempts"])
        except LLMUnavailable as e:
            results.append(e.attempts)

    threads = [threading.Thread(target=ask) for _ in range(12)]
    t0 = time.monotonic()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert all(a == [{"provider": "local", "result": "ok"}] for a in results) and len(results) == 12
    assert peak[0] == 8                                     # 4 calls really waited in the queue
    assert r.status()[0]["cooldown_remaining_s"] == 0 and r.status()[0]["cooldown_reason"] == ""
    assert time.monotonic() - t0 < 2.5


def test_queue_timeout_is_busy_without_cooldown_and_nothing_is_sent(monkeypatch, tmp_path):
    monkeypatch.setattr(llm_mod, "WALL_CLOCK_GRACE", 0.1)
    calls = _fake_post(monkeypatch, lambda url, body: ok())
    r = LLMRouter(_cfg(tmp_path, [dict(LOCAL, timeout_seconds=0.1), dict(LOCAL, name="local-2")],
                       max_concurrent=1))
    release = threading.Event()
    r._pool.submit(release.wait, 5)                         # the only worker is taken
    try:
        with pytest.raises(LLMUnavailable) as e:
            r.chat(MSG)
    finally:
        release.set()
    assert e.value.attempts == [{"provider": "local", "result": "busy"}]   # stops: the next one shares the pool
    assert calls == [] and all(s["cooldown_remaining_s"] == 0 for s in r.status())
    assert r.chat(MSG)["provider"] == "local"               # pool free again → normal call


def test_each_router_has_its_own_pool(tmp_path):
    cfg = _cfg(tmp_path, [LOCAL], max_concurrent=3)
    writer, judge = LLMRouter(cfg), LLMRouter(cfg)
    assert writer._pool is not judge._pool and writer._pool._max_workers == 3


# ---------------------------------------------------------------- PLAN #7: token counter and brake
def test_total_tokens_are_counted_per_model_over_the_last_24_hours(monkeypatch, tmp_path):
    usage = {"m-big": [2300, 1700], "m-small": [900]}
    _fake_post(monkeypatch, lambda url, body: ok(usage={"total_tokens": usage[body["model"]].pop(0)}))
    ledger = TokenLedger(tmp_path / "llm_tokens.json")
    stale = TokenLedger._hour(time.time() - 30 * 3600)
    ledger._update(lambda t, b, now: t.update({"g/m-big": {stale: 150000}}))   # written, then pruned
    cfg = _cfg(tmp_path, [_groq(), _groq("groq-alt", "m-small")])
    big, small = LLMRouter(cfg, only=["groq"]), LLMRouter(cfg, only=["groq-alt"])
    big.chat(MSG)
    big.chat(MSG)
    small.chat(MSG)
    st = {s["name"]: s for s in LLMRouter(cfg).status()}
    assert (st["groq"]["tokens_today"], st["groq"]["daily_token_limit"]) == (4000, 200000)
    assert st["groq-alt"]["tokens_today"] == 900
    saved = json.loads((tmp_path / "llm_tokens.json").read_text())["tokens"]
    assert saved == {"g/m-big": {TokenLedger._hour(time.time()): 4000},
                     "g/m-small": {TokenLedger._hour(time.time()): 900}}
    assert "tokens_today" not in LLMRouter(_cfg(tmp_path, [LOCAL])).status()[0]   # no limit, no field


def test_tokens_of_an_empty_reasoning_reply_are_counted_too(monkeypatch, tmp_path):
    _fake_post(monkeypatch, lambda url, body: Reply(200, {"choices": [{"message": {"content": ""}}],
                                                         "usage": {"total_tokens": 1200}})
               if "g/" in url else ok())
    r = LLMRouter(_cfg(tmp_path, [_groq(), LOCAL]))
    assert r.chat(MSG)["provider"] == "local"
    assert r.status()[0]["tokens_today"] == 1200


def test_near_the_daily_limit_groq_is_skipped_without_any_http_call(monkeypatch, tmp_path):
    """Done when (#7): a simulated day near the limit skips Groq with no request (so no 429)."""
    TokenLedger(tmp_path / "llm_tokens.json").add("g/m-big", 196000)   # + reserve 5000 > 200000
    calls = _fake_post(monkeypatch, lambda url, body: Reply(429, {"error": {"message": TPD_429}})
                       if "g/" in url else ok())
    r = LLMRouter(_cfg(tmp_path, [_groq(), LOCAL]))
    out = r.chat(MSG)
    assert [u for u, _ in calls] == ["http://local/v1/chat/completions"]
    assert out["provider"] == "local"
    assert out["attempts"][0] == {"provider": "groq", "result": "token_budget", "tokens_today": 196000,
                                  "daily_token_limit": 200000, "retry_in_s": 0}
    # A smaller reserve leaves room for one more question: Groq is called again.
    out = LLMRouter(_cfg(tmp_path, [_groq(token_reserve=3000), LOCAL])).chat(MSG)
    assert calls[-2][0] == "http://g/v1/chat/completions" and out["attempts"][0]["result"] == "http_429"


def test_tpd_429_blocks_the_model_for_other_routers_until_retry_after(monkeypatch, tmp_path):
    calls = _fake_post(monkeypatch, lambda url, body: Reply(429, {"error": {"message": TPD_429}},
                                                            {"Retry-After": "456"}) if "g/" in url else ok())
    cfg = _cfg(tmp_path, [_groq(), LOCAL])
    assert LLMRouter(cfg).chat(MSG)["attempts"][0]["result"] == "http_429"
    calls.clear()
    fresh = LLMRouter(cfg)                                  # e.g. another process: no in-memory cooldown
    out = fresh.chat(MSG)
    assert [u for u, _ in calls] == ["http://local/v1/chat/completions"]
    assert out["attempts"][0]["result"] == "token_budget" and 450 < out["attempts"][0]["retry_in_s"] <= 456
    assert 450 < fresh.status()[0]["token_budget_blocked_s"] <= 456


def test_broken_ledger_file_counts_as_empty(monkeypatch, tmp_path):
    (tmp_path / "llm_tokens.json").write_text("{not json")
    _fake_post(monkeypatch, lambda url, body: ok(usage={"total_tokens": 10}))
    r = LLMRouter(_cfg(tmp_path, [_groq()]))
    assert r.chat(MSG)["provider"] == "groq" and r.status()[0]["tokens_today"] == 10


# ---------------------------------------------------------------- PLAN #7: eval-answers estimate and pace
class FakeAdvisor:
    def __init__(self, cfg, router=None, embedder=None):
        self.embedder = embedder

    def ask(self, q):
        return {"status": "not_found", "steps": [], "sources": []}


def _eval_setup(monkeypatch, tmp_path, used):
    queries = tmp_path / "q.yaml"
    queries.write_text("in_scope:\n  - {q: a}\n  - {q: b}\n  - {q: c}\nout_of_scope:\n  - {q: d}\n")
    cfg = _cfg(tmp_path, [_groq(tokens_per_minute=8000)])
    cfg.data["paths"]["reports_dir"] = str(tmp_path / "reports")
    if used:
        TokenLedger(tmp_path / "llm_tokens.json").add("g/m-big", used)
    monkeypatch.setattr(answer_eval, "Advisor", FakeAdvisor)
    sleeps = []
    monkeypatch.setattr(answer_eval.time, "sleep", sleeps.append)
    monkeypatch.setattr(llm_mod.requests, "post", lambda *a, **k: pytest.fail("no HTTP in eval tests"))
    return cfg, str(queries), sleeps


def test_eval_answers_refuses_when_the_estimate_exceeds_todays_budget(monkeypatch, tmp_path):
    """4 questions × 2500 = 10000 tokens > 200000 − 186000 used − 5000 reserve = 9000."""
    cfg, queries, sleeps = _eval_setup(monkeypatch, tmp_path, used=186000)
    with pytest.raises(SystemExit, match="token budget too small"):
        answer_eval.evaluate_answers(cfg, ["groq"], queries=queries)
    assert sleeps == [] and not (tmp_path / "reports").exists()
    out = answer_eval.evaluate_answers(cfg, ["groq"], queries=queries, force=True)   # --force
    assert out["token_budget_at_start"]["g/m-big"]["estimated_tokens"] == 10000


def test_eval_answers_warns_when_tight_and_paces_by_tokens_per_minute(monkeypatch, tmp_path, caplog):
    cfg, queries, sleeps = _eval_setup(monkeypatch, tmp_path, used=184000)   # 11000 left: 10000 > 80 %
    with caplog.at_level(logging.WARNING, logger="kb.answer_eval"):
        out = answer_eval.evaluate_answers(cfg, ["groq"], pace=2.0, queries=queries)
    assert "token budget tight" in caplog.text
    assert out["token_budget_at_start"]["g/m-big"]["remaining_tokens"] == 11000
    assert sleeps == [60 * 2500 / 8000] * 4                 # 18.75 s, not the 2 s given
