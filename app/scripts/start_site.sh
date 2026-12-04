#!/usr/bin/env bash
# Start the end-product site (server/site.py) on 127.0.0.1:$SITE_PORT.
set -euo pipefail
. "$(dirname "$0")/_common.sh"
if is_running site; then echo "site already running (pid $(cat "$RUN_DIR/site.pid"))"; exit 0; fi
cd "$ROOT"
nohup python3 -I server/site.py --port "$SITE_PORT" --api "$API_URL" >> "$LOG_DIR/site.log" 2>&1 &
echo $! > "$RUN_DIR/site.pid"
for _ in $(seq 1 20); do curl -sf "http://127.0.0.1:$SITE_PORT/" >/dev/null && break; sleep 0.5; done
echo "site on http://127.0.0.1:$SITE_PORT (pid $(cat "$RUN_DIR/site.pid"))"
