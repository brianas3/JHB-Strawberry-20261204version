#!/usr/bin/env bash
# Watchdog for Option A: start whatever is not running (no model pull, no restarts of
# healthy services). Safe to call from cron every few minutes and at @reboot.
set -uo pipefail
. "$(dirname "$0")/_common.sh"
cd "$ROOT"
# A process from run/<name>.pid that is alive but failed its health check: stop it (TERM, up to 15 s,
# then KILL) so a second copy never starts next to it. Only that PID is touched, never pkill -f.
stop_stale() {
  is_running "$1" || return 0
  local pid; pid="$(cat "$RUN_DIR/$1.pid")"
  echo "$1 (pid $pid) runs but is unhealthy: stopping it"
  kill "$pid" 2>/dev/null
  for _ in $(seq 15); do is_running "$1" || return 0; sleep 1; done
  kill -9 "$pid" 2>/dev/null; sleep 1
  is_running "$1" && { echo "$1 (pid $pid) does not exit; not starting a second copy"; return 1; }
  return 0
}
{
  echo "--- $(date -Is)"
  if ! curl -sf --max-time 10 "http://127.0.0.1:$OLLAMA_PORT/api/version" >/dev/null; then
    rm -f "$RUN_DIR/ollama.pid"; OLLAMA_SKIP_PULL=1 scripts/start_ollama.sh
  fi
  # A busy API may answer /health slowly: a second, longer check before it counts as down.
  if ! curl -sf --max-time 10 "http://127.0.0.1:$API_PORT/health" >/dev/null \
     && ! curl -sf --max-time 30 "http://127.0.0.1:$API_PORT/health" >/dev/null; then
    stop_stale api || exit 1
    rm -f "$RUN_DIR/api.pid"; scripts/start_api.sh
  fi
  if ! is_running tunnel; then
    scripts/start_tunnel.sh   # note: a new quick tunnel gets a NEW public URL (run/public_url)
  fi
} >> "$LOG_DIR/watchdog.log" 2>&1
