"""LLM access with ordered fallback across OpenAI-compatible providers.

Every provider in ``config.yaml → llm.providers`` speaks the OpenAI
``/chat/completions`` API (OpenRouter, Groq, Ollama, vLLM, ...). They are tried
in order; when none answers, ``LLMUnavailable`` is raised and the caller shows a
non-LLM fallback instead. ``chat()`` raises nothing else: a malformed reply is
recorded as ``bad_response``/``empty_output`` and the next provider is tried.

Free tiers are protected from wasted calls, following each provider's docs:
* OpenRouter: ``fallback_models`` are sent as the ``models`` array, so OpenRouter
  itself rolls over between free models within ONE request; with
  ``quota_check: openrouter`` the remaining free requests for the UTC day are read
  from ``GET /key`` (cached) and the provider is skipped until midnight UTC at 0.
* Groq: ``x-ratelimit-remaining-requests`` (per day) is read from every response;
  at 0 the provider is skipped until ``x-ratelimit-reset-requests``.
* Groq's tokens-per-day limit is not in its headers, so a provider with
  ``daily_token_limit`` has its ``usage.total_tokens`` counted in a JSON ledger
  (``llm.token_log``) over the last 24 h (Groq's window is rolling) and is skipped
  (``token_budget``) once used + ``token_reserve`` would pass the limit. A 429 on
  "tokens per day" blocks it in the ledger until Groq's Retry-After.
* On 429/402/5xx the cooldown follows ``Retry-After`` or ``X-RateLimit-Reset``,
  falling back to the provider's ``cooldown_seconds``.

Each router has its own HTTP thread pool (``llm.max_concurrent``, default 8), so
the writer and the claim judge never queue behind each other. The wall-clock limit
of a call starts when its HTTP request starts; a call that cannot even start in
time is ``busy`` (no cooldown: the provider did nothing wrong).
"""
from __future__ import annotations

import fcntl
import json
import logging
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from functools import cache
from pathlib import Path
from urllib.parse import urlparse

import requests

from .config import Config

log = logging.getLogger(__name__)
QUOTA_CACHE_SECONDS = 60
WALL_CLOCK_GRACE = 5.0          # seconds allowed beyond requests' own timeout (and for waiting in the queue)
TOKEN_WINDOW_HOURS = 24         # Groq's tokens-per-day window is rolling, not a calendar day
DEFAULT_TOKEN_RESERVE = 5000    # ≈ 2 questions (1.7–2.6k tokens each, measured 2026-10-25)
TPD_BLOCK_FALLBACK_S = 3600     # TPD 429 without Retry-After: wait an hour


class LLMBusy(Exception):
    """The HTTP call did not start within its queue limit: every pool worker was busy."""


@cache
def _default_pool() -> ThreadPoolExecutor:
    return ThreadPoolExecutor(max_workers=8, thread_name_prefix="llm-http")


def _post(url: str, body: dict, headers: dict, timeout: float, pool: ThreadPoolExecutor | None = None):
    """POST with a hard wall-clock limit. requests' own timeout only bounds the gap
    between bytes, so a slow free-tier upstream could otherwise hold a request for minutes.

    The limit (timeout + WALL_CLOCK_GRACE) runs from the moment a worker starts the
    request; time spent waiting for a free worker does not count. A call that is still
    queued after the same limit is cancelled and raises ``LLMBusy``."""
    pool = pool or _default_pool()
    started = threading.Event()

    def run():
        started.set()
        return requests.post(url, json=body, headers=headers, timeout=timeout)

    limit = timeout + WALL_CLOCK_GRACE
    future = pool.submit(run)
    if not started.wait(limit) and future.cancel():
        raise LLMBusy(f"no free HTTP worker within {limit:.1f}s")
    try:
        return future.result(timeout=limit)
    except FutureTimeout as e:
        raise requests.Timeout(f"no complete response within {limit:.0f}s") from e


class LLMUnavailable(Exception):
    def __init__(self, attempts: list[dict]):
        super().__init__("no LLM provider available")
        self.attempts = attempts


class TokenLedger:
    """Tokens used per provider model, in UTC-hour buckets of a JSON file shared by every
    process (API, CLI, evals). ``used`` sums the buckets of the last TOKEN_WINDOW_HOURS plus
    the partly expired oldest hour, so it never undercounts Groq's rolling window.

    File: {"tokens": {key: {"YYYY-MM-DDTHH": n}}, "blocked_until": {key: epoch seconds}}.
    Writes are atomic (temp file + os.replace) under a thread lock and an flock."""
    _locks: dict[str, threading.Lock] = {}

    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = TokenLedger._locks.setdefault(str(self.path), threading.Lock())

    @staticmethod
    def _hour(ts: float) -> str:
        return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H")

    def _read(self) -> tuple[dict, dict]:
        """(tokens, blocked_until) from the file; a missing or broken file counts as empty."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            data = {}
        except (OSError, ValueError) as e:
            log.warning("token ledger %s unreadable (%s); counting from zero", self.path, e)
            data = {}
        data = data if isinstance(data, dict) else {}
        return tuple(data.get(k) if isinstance(data.get(k), dict) else {} for k in ("tokens", "blocked_until"))

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock, open(f"{self.path}.lock", "a") as lock_file:
            fcntl.flock(lock_file, fcntl.LOCK_EX)
            yield

    def _update(self, change) -> None:
        now = time.time()
        try:
            with self._locked():
                tokens, blocked = self._read()
                change(tokens, blocked, now)
                oldest = self._hour(now - TOKEN_WINDOW_HOURS * 3600)
                tokens = {k: kept for k, hours in tokens.items() if isinstance(hours, dict)
                          and (kept := {h: n for h, n in hours.items() if h >= oldest})}
                blocked = {k: t for k, t in blocked.items() if isinstance(t, (int, float)) and t > now}
                tmp = self.path.with_name(f".{self.path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
                tmp.write_text(json.dumps({"tokens": tokens, "blocked_until": blocked}, indent=1, sort_keys=True),
                               encoding="utf-8")
                os.replace(tmp, self.path)
        except OSError as e:
            log.warning("token ledger %s not updated: %s", self.path, e)

    def usage(self, key: str) -> tuple[int, float]:
        """(tokens used in the window, seconds the key is still blocked by a tokens-per-day 429)."""
        (tokens, blocked), now = self._read(), time.time()
        hours = tokens.get(key) if isinstance(tokens.get(key), dict) else {}
        oldest = self._hour(now - TOKEN_WINDOW_HOURS * 3600)
        used = sum(n for h, n in hours.items() if h >= oldest and isinstance(n, int))
        until = blocked.get(key)
        return used, max(0.0, until - now) if isinstance(until, (int, float)) else 0.0

    def add(self, key: str, tokens: int) -> None:
        def change(t, _b, now):
            hours = t.get(key)
            if not isinstance(hours, dict):
                hours = t[key] = {}
            h = self._hour(now)
            prev = hours.get(h)
            hours[h] = (prev if isinstance(prev, int) else 0) + tokens
        self._update(change)

    def block(self, key: str, seconds: float) -> None:
        def change(_t, b, now):
            prev = b.get(key)
            b[key] = max(prev if isinstance(prev, (int, float)) else 0.0, now + seconds)
        self._update(change)


class LLMRouter:
    def __init__(self, cfg: Config, only: list[str] | None = None):
        """``only`` (or env KB_LLM_PROVIDERS) picks and orders providers by name;
        "name@model" swaps the model, e.g. "local-ollama@qwen2.5:14b"."""
        c = cfg.data["llm"]
        specs = only or [s.strip() for s in os.environ.get("KB_LLM_PROVIDERS", "").split(",") if s.strip()]
        if specs:
            by_name = {p["name"]: p for p in c["providers"]}
            self.providers = []
            for spec in specs:
                name, _, model = spec.partition("@")
                if name in by_name:
                    self.providers.append(dict(by_name[name], model=model or by_name[name]["model"]))
        else:
            self.providers = list(c["providers"])
        self.temperature = float(c.get("temperature", 0.1))
        self.max_tokens = int(c.get("max_tokens", 1200))
        self.cooldown = float(c.get("cooldown_seconds", 300))
        self._until: dict[str, float] = {}
        self._why: dict[str, str] = {}
        self._quota: dict[str, dict] = {}
        self._lock = threading.Lock()
        # Own pool per router: the writer and the judge (separate routers) never queue behind each other.
        self._pool = ThreadPoolExecutor(max_workers=int(c.get("max_concurrent", 8)), thread_name_prefix="llm-http")
        self.tokens = TokenLedger(cfg.root / c.get("token_log", "data/logs/llm_tokens.json"))

    # ------------------------------------------------------------- bookkeeping
    def _key(self, p: dict) -> str | None:
        env = p.get("api_key_env")
        return os.environ.get(env) if env else None

    def _configured(self, p: dict) -> bool:
        return not p.get("api_key_env") or bool(self._key(p))

    def _cool(self, name: str, seconds: float | None = None, why: str = "") -> None:
        with self._lock:
            self._until[name] = time.monotonic() + (seconds or self.cooldown)
            self._why[name] = why

    def token_budget(self, p: dict) -> dict | None:
        """Daily token use of a provider with ``daily_token_limit`` (None otherwise). Limits are per
        model, so the ledger key is host + model: two providers on the same model share a count."""
        limit = p.get("daily_token_limit")
        if not limit:
            return None
        key = f"{urlparse(p['base_url']).netloc}/{p['model']}"
        used, blocked = self.tokens.usage(key)
        return {"key": key, "used": used, "limit": int(limit), "blocked_s": blocked,
                "reserve": int(p.get("token_reserve", DEFAULT_TOKEN_RESERVE))}

    def status(self) -> list[dict]:
        now = time.monotonic()
        out = []
        for p in self.providers:
            st = {"name": p["name"], "model": p["model"], "fallback_models": p.get("fallback_models", []),
                  "configured": self._configured(p),
                  "cooldown_remaining_s": max(0, round(self._until.get(p["name"], 0) - now)),
                  "cooldown_reason": self._why.get(p["name"], "") if self._until.get(p["name"], 0) > now else "",
                  "quota": self._quota.get(p["name"])}
            budget = self.token_budget(p)
            if budget:
                st.update(tokens_today=budget["used"], daily_token_limit=budget["limit"],
                          token_budget_blocked_s=round(budget["blocked_s"]))
            out.append(st)
        return out

    # ------------------------------------------------------------------ quota
    def _openrouter_quota(self, p: dict) -> dict | None:
        """Remaining free-model requests today, from GET {base}/key (no quota used)."""
        cached = self._quota.get(p["name"])
        if cached and time.monotonic() - cached["_checked"] < QUOTA_CACHE_SECONDS:
            return cached
        try:
            r = requests.get(p["base_url"].rstrip("/") + "/key", timeout=10,
                             headers={"Authorization": f"Bearer {self._key(p)}"})
            free = (r.json().get("data") or {}).get("free_model_daily_requests") or {}
            remaining, limit = free.get("remaining"), free.get("limit")
        except (requests.RequestException, ValueError, AttributeError):
            return cached  # unknown: don't block the request on a failed check
        info = {"free_requests_remaining": remaining if isinstance(remaining, (int, float)) else None,
                "free_requests_limit": limit, "_checked": time.monotonic()}
        self._quota[p["name"]] = info
        return info

    def _note_headers(self, p: dict, r: requests.Response) -> None:
        """Groq-style headers on a successful call: skip the provider once the daily
        request budget is spent instead of waiting for a 429."""
        try:
            remaining = int(float(r.headers.get("x-ratelimit-remaining-requests")))
        except (TypeError, ValueError, OverflowError):
            return
        info = {"requests_remaining_today": remaining,
                "tokens_remaining_this_minute": r.headers.get("x-ratelimit-remaining-tokens"),
                "_checked": time.monotonic()}
        self._quota[p["name"]] = info
        if remaining <= 0:
            self._cool(p["name"], _duration(r.headers.get("x-ratelimit-reset-requests")) or 3600,
                       "daily request limit reached")

    # ------------------------------------------------------------------- call
    def chat(self, messages: list[dict], json_mode: bool = True) -> dict:
        attempts: list[dict] = []
        for p in self.providers:
            name = p["name"]
            if not self._configured(p):
                attempts.append({"provider": name, "result": "not_configured"})
                continue
            if self._until.get(name, 0) > time.monotonic():
                attempts.append({"provider": name, "result": "cooling_down", "reason": self._why.get(name, "")})
                continue
            if p.get("quota_check") == "openrouter":
                q = self._openrouter_quota(p)
                if q and q.get("free_requests_remaining") is not None and q["free_requests_remaining"] <= 0:
                    self._cool(name, _seconds_to_utc_midnight(), "free daily requests used up")
                    attempts.append({"provider": name, "result": "quota_exhausted"})
                    continue
            budget = self.token_budget(p)
            if budget and (budget["blocked_s"] > 0 or budget["used"] + budget["reserve"] > budget["limit"]):
                # Skipped each time (not cooled): the ledger is shared, so another process's count counts too.
                attempts.append({"provider": name, "result": "token_budget", "tokens_today": budget["used"],
                                 "daily_token_limit": budget["limit"], "retry_in_s": round(budget["blocked_s"])})
                continue
            body = {"model": p["model"], "messages": messages,
                    "temperature": self.temperature, "max_tokens": self.max_tokens}
            if p.get("fallback_models"):
                body["models"] = [p["model"], *p["fallback_models"]]
            body.update(p.get("extra_body") or {})  # provider-specific knobs, e.g. reasoning effort
            if json_mode:
                body["response_format"] = {"type": "json_object"}
            headers = {"Content-Type": "application/json"}
            if self._key(p):
                headers["Authorization"] = f"Bearer {self._key(p)}"
            url = p["base_url"].rstrip("/") + "/chat/completions"
            timeout = float(p.get("timeout_seconds", 60))
            t0 = time.monotonic()
            try:
                r = _post(url, body, headers, timeout, self._pool)
                if r.status_code == 400 and json_mode and "json" in str(r.text).lower():
                    # The provider's strict JSON mode rejected the output (e.g. Groq json_validate_failed);
                    # retry once without it — parse_json tolerates extra text around the object.
                    body.pop("response_format", None)
                    r = _post(url, body, headers, timeout, self._pool)
            except LLMBusy:
                # Our own pool is saturated, not the provider: no cooldown. The other providers
                # share the same pool, so give up now instead of queueing again.
                attempts.append({"provider": name, "result": "busy"})
                log.warning("LLM pool busy, request not sent: %s", attempts)
                raise LLMUnavailable(attempts) from None
            except requests.RequestException as e:
                self._cool(name, p.get("cooldown_seconds"), "unreachable")
                attempts.append({"provider": name, "result": "unreachable", "error": type(e).__name__})
                continue
            latency = round(time.monotonic() - t0, 2)
            # 429 = rate limited; 402 = some free tiers' "limit reached"; 5xx = provider trouble.
            if r.status_code in (402, 429) or r.status_code >= 500:
                wait = _cooldown_from_headers(r.headers) or p.get("cooldown_seconds")
                self._cool(name, wait, f"http {r.status_code}")
                error = _error_message(r)
                attempts.append({"provider": name, "result": f"http_{r.status_code}",
                                 "retry_in_s": round(wait or self.cooldown), "error": error})
                if budget and r.status_code == 429 and "tokens per day" in error.lower():
                    # Groq: "... on tokens per day (TPD): Limit 200000, Used 198927, ..." — our count
                    # missed some use; block every process until Groq's Retry-After.
                    self.tokens.block(budget["key"], _cooldown_from_headers(r.headers) or TPD_BLOCK_FALLBACK_S)
                if p.get("quota_check") == "openrouter":
                    self._quota.pop(name, None)  # re-check the daily quota next time
                continue
            if r.status_code != 200:
                attempts.append({"provider": name, "result": f"http_{r.status_code}", "error": _error_message(r)})
                continue
            self._note_headers(p, r)
            try:
                data = r.json()
            except ValueError:
                data = None
            if budget and isinstance(data, dict) and (used := _total_tokens(data)):
                self.tokens.add(budget["key"], used)  # counted even when the content turns out empty
            choices = data.get("choices") if isinstance(data, dict) else None
            choice = choices[0] if isinstance(choices, list) and choices else None
            message = choice.get("message") if isinstance(choice, dict) else None
            if not isinstance(message, dict):
                attempts.append({"provider": name, "result": "bad_response"})
                continue
            content = message.get("content")
            text = content if isinstance(content, str) else ""
            if not text.strip():
                # e.g. a reasoning model spent the whole max_tokens budget thinking
                # (finish_reason "length", empty content), or content that is not text:
                # move on, don't retry the same model.
                attempt = {"provider": name, "result": "empty_output",
                           "finish_reason": choice.get("finish_reason"), "model": data.get("model")}
                if content is not None and not isinstance(content, str):
                    attempt["content_type"] = type(content).__name__
                attempts.append(attempt)
                continue
            if p.get("quota_check") == "openrouter" and name in self._quota:
                q = self._quota[name]
                if q.get("free_requests_remaining") is not None:
                    q["free_requests_remaining"] -= 1  # keep the cached count honest between checks
            attempts.append({"provider": name, "result": "ok"})
            # With a models array the answering model may differ from the first one listed.
            model = data.get("model")
            return {"text": text, "provider": name, "model": model if isinstance(model, str) and model else p["model"],
                    "latency_s": latency, "attempts": attempts}
        log.warning("all LLM providers failed: %s", attempts)
        raise LLMUnavailable(attempts)


def _total_tokens(data: dict) -> int:
    """``usage.total_tokens`` of a chat completion (OpenAI field; Groq also streams it under
    ``x_groq.usage``), 0 when absent or not a number."""
    x_groq = data.get("x_groq")
    for usage in (data.get("usage"), x_groq.get("usage") if isinstance(x_groq, dict) else None):
        if isinstance(usage, dict):
            n = usage.get("total_tokens")
            if isinstance(n, (int, float)) and not isinstance(n, bool) and 0 < n < 1e9:
                return int(n)
    return 0


def _error_message(r: requests.Response) -> str:
    try:
        err = r.json().get("error")
        msg = err.get("message") if isinstance(err, dict) else err
        return str(msg)[:200]
    except (ValueError, AttributeError):
        return str(r.text)[:200]


def _seconds(value: str | None) -> float | None:
    """Retry-After as seconds ("7", "7.66"); HTTP-date values are ignored."""
    try:
        return max(1.0, float(value)) if value else None
    except ValueError:
        return None


def _duration(value: str | None) -> float | None:
    """Groq reset durations like "1h29m16.8s", "7.66s" or "697ms" → seconds."""
    if not value:
        return None
    total, found = 0.0, False
    for num, unit in re.findall(r"([\d.]+)(ms|h|m|s)", value):
        total += float(num) * {"h": 3600, "m": 60, "s": 1, "ms": 0.001}[unit]
        found = True
    return max(1.0, total) if found else None


def _cooldown_from_headers(headers) -> float | None:
    """Seconds to wait after a rate-limit response: Retry-After first, then
    X-RateLimit-Reset (OpenRouter: epoch milliseconds)."""
    wait = _seconds(headers.get("Retry-After"))
    if wait:
        return wait
    reset = headers.get("X-RateLimit-Reset")
    try:
        reset = float(reset)
    except (TypeError, ValueError):
        return None
    if reset > 1e12:          # epoch milliseconds
        return max(1.0, reset / 1000 - time.time())
    if reset > 1e9:           # epoch seconds
        return max(1.0, reset - time.time())
    return max(1.0, reset)    # already a duration


def _seconds_to_utc_midnight() -> float:
    now = datetime.now(timezone.utc)
    return ((now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0) - now).total_seconds()


def parse_json(text: str) -> dict:
    """Parse a JSON object from model output, tolerating code fences or chatter."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)
        if not m:
            raise
        return json.loads(m.group(0))
