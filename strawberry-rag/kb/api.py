"""HTTP API for the advisor (FastAPI).

    uvicorn kb.api:app --port 8010          # or scripts/start_api.sh

Endpoints: GET / (test page), GET /health, GET /labels, POST /ask, POST /advise,
POST /analyze (photo or label + county → diagnosis, advice, regional risk), GET /diagnoses, GET /usage.
For the grower app ../app (its own site and URL), without the key: POST /app-api/analyze (photo only);
KB_APP_PUBLIC=0 puts it behind the key. The MCP tools are served over streamable HTTP at /mcp/.

Access (docs/INTEGRATION.md → "Access, rate limit and client address"):
* If KB_API_KEY is set (in .env), every endpoint except GET /, /health, /labels, /demo/* and /app-api/* needs
  header ``X-API-Key`` (compared in constant time); /diagnoses, /usage and /mcp/ included.
* Each client may make ``KB_RATE_LIMIT`` requests per minute (default 10). The client is the TCP peer, or the
  ``cf-connecting-ip`` header only when the request also carries ``X-Proxy-Secret`` equal to KB_PROXY_SECRET
  (sent by the app's own site, app/server/site.py). Without KB_PROXY_SECRET the header is never trusted.
* KEY_FAIL_LIMIT wrong keys from one client within KEY_FAIL_WINDOW seconds lock that client out for
  KEY_LOCKOUT seconds (HTTP 429).
* ``X-KB-Via: eval`` (accepted only with the right key) marks test traffic, left out of /usage and /diagnoses.
"""
from __future__ import annotations

import hmac
import math
import os
import threading
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from .advisor import Advisor
from .cli import _load_env
from .config import load_config
from .integration import COUNTY_MAX, Integrator, InvalidInput
from .mcp_server import build_server

cfg = load_config()
_load_env(cfg)
advisor = Advisor(cfg)
advisor.via = "api"
integrator = Integrator(cfg, advisor)
API_KEY = os.environ.get("KB_API_KEY") or None
PROXY_SECRET = os.environ.get("KB_PROXY_SECRET") or None
RATE = int(os.environ.get("KB_RATE_LIMIT", "10"))
KEY_FAIL_LIMIT, KEY_FAIL_WINDOW, KEY_LOCKOUT = 5, 900.0, 900.0
MAX_PHOTO_BYTES = 10_000_000
# Multipart overhead allowed on top of the photo before the body is rejected unread.
MAX_BODY_BYTES = MAX_PHOTO_BYTES + 1_000_000
# The grower app analyzes photos without a key (/app-api/analyze), rate-limited per client like everything else;
# /ask, /usage, /diagnoses and MCP keep the key. KB_APP_PUBLIC=0 turns the app endpoint off.
APP_PUBLIC = os.environ.get("KB_APP_PUBLIC", "1") != "0"

# MCP over streamable HTTP. Host checks are off because the public hostname is the
# tunnel's; access is controlled by the API key instead.
mcp = build_server(cfg, advisor, integrator)
mcp_app = mcp.streamable_http_app(streamable_http_path="/", stateless_http=True, json_response=True,
                                  transport_security=TransportSecuritySettings(
                                      enable_dns_rebinding_protection=False))


@asynccontextmanager
async def lifespan(_app):
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="Strawberry Pest Advisor", version="0.1", lifespan=lifespan,
              description="Cited advice on strawberry invertebrate pests from UC IPM sources.")
app.add_middleware(CORSMiddleware, allow_origins=os.environ.get("KB_CORS_ORIGINS", "*").split(","),
                   allow_methods=["GET", "POST"], allow_headers=["*"])

_hits: dict[str, deque] = defaultdict(deque)      # request times per client (last 60 s)
_fails: dict[str, deque] = defaultdict(deque)     # wrong-key times per client (last KEY_FAIL_WINDOW s)
_locked: dict[str, float] = {}                    # client → monotonic time its lockout ends
_lock = threading.Lock()
_last_sweep = 0.0


def _same(given: str | None, secret: str | None) -> bool:
    """Constant-time comparison; False when either side is missing."""
    return bool(given) and bool(secret) and hmac.compare_digest(given.encode(), secret.encode())


def client_id(request: Request) -> str:
    """The client to rate-limit: cf-connecting-ip only from our own proxy (X-Proxy-Secret), else the TCP peer."""
    peer = request.client.host if request.client else "?"
    forwarded = (request.headers.get("cf-connecting-ip") or "").strip()
    if forwarded and _same(request.headers.get("x-proxy-secret"), PROXY_SECRET):
        return forwarded[:64]
    return peer


def _sweep(now: float) -> None:
    """Drop per-client counters with nothing recent, at most once a minute (caller holds _lock)."""
    global _last_sweep
    if now - _last_sweep < 60:
        return
    _last_sweep = now
    for ip in [ip for ip, q in _hits.items() if not q or now - q[-1] > 60]:
        del _hits[ip]
    for ip in [ip for ip, q in _fails.items() if not q or now - q[-1] > KEY_FAIL_WINDOW]:
        del _fails[ip]
    for ip in [ip for ip, until in _locked.items() if until <= now]:
        del _locked[ip]


def _check(request: Request, key: str | None, key_required: bool = True) -> None:
    """Lockout, then rate limit (every request counts, wrong keys too), then the key."""
    ip = client_id(request)
    now = time.monotonic()
    with _lock:
        _sweep(now)
        until = _locked.get(ip, 0.0)
        if until > now:
            raise HTTPException(429, "Too many wrong API keys from this client — try again later.",
                                headers={"Retry-After": str(int(until - now) + 1)})
        q = _hits[ip]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= RATE:
            raise HTTPException(429, "Too many requests — please wait a minute and try again.")
        q.append(now)
        if API_KEY and key_required and not _same(key, API_KEY):
            if key:                     # a wrong key counts toward the lockout; a missing one does not
                f = _fails[ip]
                while f and now - f[0] > KEY_FAIL_WINDOW:
                    f.popleft()
                f.append(now)
                if len(f) >= KEY_FAIL_LIMIT:
                    _locked[ip] = now + KEY_LOCKOUT
                    f.clear()
            raise HTTPException(401, "Missing or wrong X-API-Key.")


def guard(request: Request, x_api_key: str | None = Header(default=None)) -> None:
    _check(request, x_api_key)


def app_guard(request: Request, x_api_key: str | None = Header(default=None)) -> None:
    """Rate limit only (the key is not required) while KB_APP_PUBLIC is on."""
    _check(request, x_api_key, key_required=not APP_PUBLIC)


def via_of(x_api_key: str | None = Header(default=None), x_kb_via: str | None = Header(default=None)) -> str:
    """'eval' for test runners (X-KB-Via: eval together with the right key), else 'api'."""
    if (x_kb_via or "").strip().lower() == "eval" and _same(x_api_key, API_KEY):
        return "eval"
    return "api"


def _finite(value):
    """Non-finite floats (a client's NaN/Infinity) as text, so a 422 that echoes the input can be encoded."""
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, dict):
        return {k: _finite(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_finite(v) for v in value]
    return value


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, exc: RequestValidationError):
    # FastAPI's default handler fails with a 500 on {"confidence": NaN}: the error echoes the input.
    return JSONResponse({"detail": _finite(jsonable_encoder(exc.errors()))}, status_code=422)


@app.middleware("http")
async def guard_mcp(request: Request, call_next):
    if request.url.path.startswith("/mcp"):
        bearer = request.headers.get("authorization", "").removeprefix("Bearer ").strip() or None
        try:
            _check(request, request.headers.get("x-api-key") or bearer)
        except HTTPException as e:
            return JSONResponse({"detail": e.detail}, status_code=e.status_code, headers=e.headers)
    return await call_next(request)


@app.middleware("http")
async def limit_body(request: Request, call_next):
    """Reject an oversized upload from its Content-Length before the body is read."""
    length = request.headers.get("content-length")
    if request.method == "POST" and length and length.isdigit() and int(length) > MAX_BODY_BYTES:
        return JSONResponse({"detail": "Photo is larger than 10 MB."}, status_code=413)
    return await call_next(request)


async def _read_photo(photo: UploadFile) -> bytes:
    """The upload, read at most MAX_PHOTO_BYTES + 1 bytes (413 when larger)."""
    if photo.size is not None and photo.size > MAX_PHOTO_BYTES:
        raise HTTPException(413, "Photo is larger than 10 MB.")
    image = await photo.read(MAX_PHOTO_BYTES + 1)
    if len(image) > MAX_PHOTO_BYTES:
        raise HTTPException(413, "Photo is larger than 10 MB.")
    return image


async def _analyze(**kwargs) -> dict:
    try:
        return await run_in_threadpool(integrator.analyze, **kwargs)
    except InvalidInput as e:
        raise HTTPException(422, str(e)) from e


class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=500,
                          examples=["How do I know if lygus bugs are damaging my strawberries?"])
    pest_group: str | None = Field(default=None, max_length=60)


class AdviseIn(BaseModel):
    label: str = Field(max_length=100, examples=["strawberry_spider_mite"])
    confidence: float = Field(ge=0, le=1, allow_inf_nan=False, examples=[0.92])
    county: str | None = Field(default=None, max_length=COUNTY_MAX)
    risk: dict | None = Field(default=None, description="Output of the weather/risk module, passed through.")


@app.get("/health")
def health():
    return {"ok": True, "auth_required": bool(API_KEY), **advisor.health(),
            "partners": {"vision_url": integrator.clients.vision_url, "risk_url": integrator.clients.risk_url}}


@app.get("/labels")
def labels():
    return advisor.labels


@app.post("/ask", dependencies=[Depends(guard)])
def ask(body: AskIn, via: str = Depends(via_of)):
    if body.pest_group and body.pest_group not in advisor.pest_groups:
        raise HTTPException(422, f"Unknown pest_group {body.pest_group!r}; see GET /labels for the pest groups.")
    return advisor.ask(body.question, pest_group=body.pest_group, via=via)


@app.post("/advise", dependencies=[Depends(guard)])
def advise(body: AdviseIn, via: str = Depends(via_of)):
    out = advisor.advise(body.label, body.confidence, risk=body.risk, via=via)
    if body.county:
        out["county"] = body.county
    return out


@app.post("/analyze", dependencies=[Depends(guard)])
async def analyze(county: str | None = Form(default=None, max_length=COUNTY_MAX),
                  photo: UploadFile | None = File(default=None),
                  label: str | None = Form(default=None, max_length=100),
                  confidence: float | None = Form(default=None, ge=0, le=1, allow_inf_nan=False),
                  via: str = Depends(via_of)):
    """End-to-end: photo (→ vision service) or a label + confidence (0-1), plus county → diagnosis + advice + risk."""
    image = None
    if photo is not None:
        ctype = (photo.content_type or "").lower()
        if ctype and not (ctype.startswith("image/") or ctype == "application/octet-stream"):
            raise HTTPException(415, f"The photo must be an image (got {ctype}).")
        image = await _read_photo(photo)
    return await _analyze(county=county, image=image, filename=photo.filename if photo else None,
                          label=label, confidence=confidence, via=via)


@app.post("/app-api/analyze", dependencies=[Depends(app_guard)])
async def app_analyze(photo: UploadFile = File(...), county: str | None = Form(default=None, max_length=COUNTY_MAX),
                      via: str = Depends(via_of)):
    """The grower app's photo analysis: same answer as /analyze, but photo-only and no API key needed."""
    image = await _read_photo(photo)
    return await _analyze(county=county, image=image, filename=photo.filename, via=via)


@app.get("/diagnoses", dependencies=[Depends(guard)])
def diagnoses(limit: int = 50, county: str | None = None, include_eval: bool = False):
    """Diagnosis history (newest first) for the grower dashboard; test runs only with include_eval=true."""
    return integrator.history(limit=max(0, min(limit, 500)), county=county, include_eval=include_eval)


@app.get("/usage", dependencies=[Depends(guard)])
def usage(days: int = 7, include_eval: bool = False):
    """What the advisor answered per day and with which provider (evaluation runs excluded unless asked)."""
    from .usage import summarize
    return summarize(cfg, days=max(1, min(days, 90)), providers=advisor.router.status(), include_eval=include_eval)


@app.get("/", response_class=HTMLResponse)
def page():
    return (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")


# Demo photos for the test page (real vision test-split images + one blurred copy; licenses in demo.json).
app.mount("/demo", StaticFiles(directory=Path(__file__).parent / "static" / "demo"), name="demo")
app.mount("/mcp", mcp_app)
