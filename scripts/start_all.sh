#!/usr/bin/env bash
# Start every block through its own scripts, in dependency order (safe to re-run: each block script skips what runs):
#   1. weather  strawberry-weather/scripts/start_all.sh (API :8050 + tunnel + watchdog); if its owner turned the
#               public tunnel off (no run/tunnel.enabled), only start_api.sh + start_watchdog.sh;
#   2. vision   start_vision.sh + start_watchdog.sh (never start_weekly_collect.sh: disk);
#   3. RAG      strawberry-rag/scripts/start_all.sh (own Ollama :11435, API :8010, tunnel, watchdog), with
#               OLLAMA_SKIP_PULL=1: the models are on disk, and a pull could download GBs (disk is shared);
#   4. app      app/scripts/start_all.sh (site :8040, tunnel, watchdog).
# Then prints scripts/status.sh. Quick tunnels get a NEW public URL whenever they are (re)started.
set -uo pipefail
. "$(dirname "$0")/_blocks.sh"
fail=0
step() { echo "== $1"; shift; "$@" || { echo "   FAILED: $*"; fail=1; }; }

if [ -f "$WX/run/tunnel.enabled" ]; then step "weather" "$WX/scripts/start_all.sh"
else step "weather (tunnel off by its owner)" bash -c "'$WX/scripts/start_api.sh' && '$WX/scripts/start_watchdog.sh'"; fi

step "vision" "$VS/scripts/start_vision.sh"
echo "   waiting for /vision to load the model (up to 180 s)"
wait_for vision_up 180 || { echo "   vision /health not answering yet (strawberry-vision/logs/vision.log)"; fail=1; }
step "vision watchdog" "$VS/scripts/start_watchdog.sh"

step "rag" env OLLAMA_SKIP_PULL=1 "$RAG/scripts/start_all.sh"
step "app" "$APP/scripts/start_all.sh"

echo; "$(dirname "$0")/status.sh"
exit $fail
