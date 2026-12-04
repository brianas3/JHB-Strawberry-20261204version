#!/usr/bin/env bash
# Pre-flight before a live demo: ./demo_check.sh [--quick]
#   1. services: vision (:8030), API (:8010), local Ollama (:11435), tunnel + public URL;
#   2. the API serves the production model's τ and the demo photos;
#   3. AI writers: none paused; OpenRouter free requests left today (GET /key, uses no quota);
#   4. unless --quick: the demo scenarios (eval/demo_scenarios.yaml = every sample photo + the example questions),
#      about 3 minutes because the API allows 10 requests per minute.
# Ends with READY or NOT READY (exit 1). Secrets come from .env as KEY=value and are never printed.
. "$(dirname "$0")/_common.sh"
cd "$ROOT"
VISION_URL="${VISION_URL:-http://127.0.0.1:8030}"
problems=0
ok()   { echo "  ok    $*"; }
bad()  { echo "  FAIL  $*"; problems=$((problems + 1)); }
warn() { echo "  warn  $*"; }

echo "Services"
curl -sf "$VISION_URL/health" >/dev/null && ok "vision $(curl -s "$VISION_URL/health" | .venv/bin/python -c 'import json,sys; print(json.load(sys.stdin)["model_version"])')" \
  || bad "vision service not answering on $VISION_URL (strawberry-vision: scripts/start_vision.sh)"
HEALTH="$(curl -sf "http://127.0.0.1:$API_PORT/health")" && ok "API on :$API_PORT" || bad "API not answering on :$API_PORT (scripts/start_api.sh)"
curl -sf "http://127.0.0.1:$OLLAMA_PORT/api/tags" >/dev/null && ok "local Ollama on :$OLLAMA_PORT (last-resort writer)" \
  || warn "local Ollama not answering on :$OLLAMA_PORT (scripts/start_ollama.sh); cloud writers still work"
URL="$(cat "$RUN_DIR/public_url" 2>/dev/null)"
if is_running tunnel && [ -n "$URL" ] && curl -sf -m 20 "$URL/health" >/dev/null; then ok "public URL $URL"
else warn "public URL not reachable (scripts/start_tunnel.sh); demo from http://127.0.0.1:$API_PORT/ instead"; fi

echo "Configuration"
if [ -n "$HEALTH" ]; then
  CARD="$(ls -d ../strawberry-vision/runs/production 2>/dev/null)/model_card.json"
  HEALTH_JSON="$HEALTH" .venv/bin/python - "$CARD" <<'PY' || problems=$((problems + 1))
import json, os, sys
h = json.loads(os.environ["HEALTH_JSON"])
bad = 0
def say(good, text):
    global bad
    print(("  ok    " if good else "  FAIL  ") + text)
    bad += not good
try:
    card = json.load(open(sys.argv[1]))
    tau = card.get("threshold", card.get("tau"))
    say(tau is not None and abs(float(tau) - h["diagnosis_min_confidence"]) < 1e-6,
        f"τ {h['diagnosis_min_confidence']} (model card {tau})")
except (OSError, ValueError) as e:
    say(False, f"model card not readable: {e}")
say(bool(h["partners"]["vision_url"]), f"photo model connected ({h['partners']['vision_url']})")
writers = [p for p in h["llm_providers"] if p["configured"]]
paused = [p["name"] for p in writers if p["cooldown_remaining_s"] > 0]
say(len(writers) > len(paused), f"AI writers ready {len(writers) - len(paused)}/{len(writers)}"
    + (f" (paused: {', '.join(paused)})" if paused else ""))
print("  info  regional risk " + ("connected" if h["partners"]["risk_url"] else "not connected (shown as such)"))
print(f"  info  JH products configured: {h['jh_products_configured']} (0 = 'pending JH review')")
sys.exit(1 if bad else 0)
PY
  curl -sf "http://127.0.0.1:$API_PORT/demo/demo.json" >/dev/null && ok "demo photos served at /demo" || bad "/demo/demo.json missing"
fi
if [ -n "$OPENROUTER_API_KEY" ]; then
  # The key is read from the environment inside Python, never put on a command line (visible in ps).
  left="$(.venv/bin/python -c '
import json, os, urllib.request
req = urllib.request.Request("https://openrouter.ai/api/v1/key",
                             headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]})
try:
    with urllib.request.urlopen(req, timeout=15) as r:
        f = (json.load(r).get("data") or {}).get("free_model_daily_requests") or {}
    print(f"{f.get("remaining")}/{f.get("limit")}")
except (OSError, ValueError):
    print("unknown")')"
  case "$left" in 0/*) warn "OpenRouter free requests used up today ($left); Groq and local Ollama take over";;
                  *)   ok "OpenRouter free requests left today: $left";; esac
fi

if [ "$1" != "--quick" ] && [ -n "$HEALTH" ]; then
  echo "Demo scenarios (eval/demo_scenarios.yaml)"
  out="$(.venv/bin/python -m kb e2e --scenarios eval/demo_scenarios.yaml 2>>"$LOG_DIR/demo_check.log")"
  echo "$out" | .venv/bin/python -c '
import json, sys
s = json.load(sys.stdin); c = s["counts"]
print(f"  {"ok   " if not c["fail"] else "FAIL "} {c["pass"]} pass, {c["degraded"]} degraded (AI writer busy, sources shown), {c["fail"]} fail → {s["report"]}")
sys.exit(1 if c["fail"] else 0)' || problems=$((problems + 1))
fi

echo
if [ "$problems" -eq 0 ]; then echo "READY"; else echo "NOT READY ($problems problem(s) above)"; exit 1; fi
