#!/usr/bin/env bash
. "$(dirname "$0")/_common.sh"
for s in ollama api tunnel watchdog; do is_running $s && echo "$s: running (pid $(cat "$RUN_DIR/$s.pid"))" || echo "$s: stopped"; done
[ -f "$RUN_DIR/public_url" ] && echo "public URL: $(cat "$RUN_DIR/public_url")"
curl -s "http://127.0.0.1:$API_PORT/health" 2>/dev/null | head -c 800; echo
