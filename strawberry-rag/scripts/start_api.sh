#!/usr/bin/env bash
# Start the advisor HTTP API (FastAPI) in the background.
set -euo pipefail
. "$(dirname "$0")/_common.sh"
if is_running api; then echo "api already running (pid $(cat "$RUN_DIR/api.pid"))"; exit 0; fi
cd "$ROOT"
nohup .venv/bin/uvicorn kb.api:app --host 127.0.0.1 --port "$API_PORT" >> "$LOG_DIR/api.log" 2>&1 &
echo $! > "$RUN_DIR/api.pid"
for _ in $(seq 1 60); do curl -sf "http://127.0.0.1:$API_PORT/health" >/dev/null && break; sleep 1; done
echo "api on http://127.0.0.1:$API_PORT (pid $(cat "$RUN_DIR/api.pid"))"
