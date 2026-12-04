#!/usr/bin/env bash
# Publish the API through a Cloudflare quick tunnel (random *.trycloudflare.com URL,
# changes on every restart; no account needed).
set -euo pipefail
. "$(dirname "$0")/_common.sh"
if is_running tunnel; then echo "tunnel already running"; else
  : > "$LOG_DIR/tunnel.log"
  nohup cloudflared tunnel --no-autoupdate --url "http://127.0.0.1:$API_PORT" >> "$LOG_DIR/tunnel.log" 2>&1 &
  echo $! > "$RUN_DIR/tunnel.pid"
fi
for _ in $(seq 1 30); do grep -qo 'https://[a-z0-9-]*\.trycloudflare\.com' "$LOG_DIR/tunnel.log" && break; sleep 1; done
URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$LOG_DIR/tunnel.log" | head -1)
echo "$URL" > "$RUN_DIR/public_url"
echo "public URL: ${URL:-not ready yet, see logs/tunnel.log}"
