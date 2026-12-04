#!/usr/bin/env bash
. "$(dirname "$0")/_common.sh"
for s in site tunnel watchdog; do
  if is_running "$s"; then echo "$s: running (pid $(cat "$RUN_DIR/$s.pid"))"; else echo "$s: stopped"; fi
done
echo "app URL: $(cat "$RUN_DIR/public_url" 2>/dev/null || echo none)"
curl -s -o /dev/null -w "local site: %{http_code}\n" "http://127.0.0.1:$SITE_PORT/" || true
curl -s -o /dev/null -w "API through site: %{http_code}\n" "http://127.0.0.1:$SITE_PORT/health" || true
