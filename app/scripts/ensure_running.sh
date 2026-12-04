#!/usr/bin/env bash
# Watchdog step: start whatever is not running (never restarts healthy services).
set -uo pipefail
. "$(dirname "$0")/_common.sh"
cd "$ROOT"
{
  echo "--- $(date -Is)"
  if ! curl -sf "http://127.0.0.1:$SITE_PORT/" >/dev/null; then rm -f "$RUN_DIR/site.pid"; scripts/start_site.sh; fi
  if ! is_running tunnel; then scripts/start_tunnel.sh; fi   # a new quick tunnel gets a NEW URL (run/public_url)
} >> "$LOG_DIR/watchdog.log" 2>&1
