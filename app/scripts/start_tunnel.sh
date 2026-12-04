#!/usr/bin/env bash
# Publish the site through its own Cloudflare quick tunnel (a random *.trycloudflare.com URL, separate from the
# API's test URL; it changes on every tunnel restart). A fixed URL needs a named tunnel (Cloudflare account + domain).
set -euo pipefail
. "$(dirname "$0")/_common.sh"
if is_running tunnel; then echo "tunnel already running"; else
  : > "$LOG_DIR/tunnel.log"
  nohup cloudflared tunnel --no-autoupdate --url "http://127.0.0.1:$SITE_PORT" >> "$LOG_DIR/tunnel.log" 2>&1 &
  echo $! > "$RUN_DIR/tunnel.pid"
fi
for _ in $(seq 1 30); do grep -qo 'https://[a-z0-9-]*\.trycloudflare\.com' "$LOG_DIR/tunnel.log" && break; sleep 1; done
URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$LOG_DIR/tunnel.log" | head -1)
echo "$URL" > "$RUN_DIR/public_url"
echo "app URL: ${URL:-not ready yet, see logs/tunnel.log}"
