#!/usr/bin/env bash
# Heal only what is down, through each block's own scripts: scripts/ensure_all.sh [-q]
#   weather → vision → RAG (Ollama :11435, API :8010, tunnel) → app site (:8040, tunnel), plus each block's watchdog.
# Prints nothing and changes nothing when everything is up (about 0.1 s). -q: never print (the ~/.bashrc hook).
# Actions and block-script output go to logs/ensure_all.log. One run at a time (flock); a second run exits at once.
# Exit 1 if a block is still down at the end.
set -uo pipefail
. "$(dirname "$0")/_blocks.sh"
QUIET=0; [ "${1:-}" = "-q" ] && QUIET=1
LOCK_DIR="$HOME/.cache/strawberry"; mkdir -p "$LOCK_DIR" "$LOG_DIR"
exec 9>"$LOCK_DIR/ensure_all.lock"
flock -n 9 || { [ "$QUIET" = 1 ] || echo "another ensure_all.sh is running"; exit 0; }
LOG="$LOG_DIR/ensure_all.log"

say() { echo "$(date '+%F %T') $*" >> "$LOG"; [ "$QUIET" = 1 ] || echo "$*"; }
# fd 9 (the lock) is closed for every block script: services they start would otherwise hold the lock forever.
run() { "$@" 9>&- >> "$LOG" 2>&1; }

# Weather (read-only block): healed only through its own watchdog scripts. Its tunnel comes back only if its owner
# enabled it (run/tunnel.enabled), as its ensure_running.sh decides.
if ! alive wx_watchdog; then
  say "weather: watchdog down → strawberry-weather/scripts/start_watchdog.sh"
  run "$WX/scripts/start_watchdog.sh"; wait_for wx_up 60
elif ! wx_up || { [ -f "$WX/run/tunnel.enabled" ] && ! alive wx_tunnel; }; then
  say "weather: API or tunnel down → strawberry-weather/scripts/ensure_running.sh"
  # Its watchdog step can also run the daily job (minutes), so it runs detached like the watchdog itself.
  nohup "$WX/scripts/ensure_running.sh" 9>&- >/dev/null 2>&1 &
  wait_for wx_up 60
fi

# Vision: its ensure_running.sh restarts /vision when it is down or serves a stale model/τ.
if ! vision_up; then
  say "vision: /health down → strawberry-vision/scripts/ensure_running.sh"
  run "$VS/scripts/ensure_running.sh"; wait_for vision_up 180
fi
if ! alive vision_watchdog; then   # started after /health is up, so its first check does not restart a loading model
  say "vision: watchdog down → strawberry-vision/scripts/start_watchdog.sh"; run "$VS/scripts/start_watchdog.sh"
fi

# RAG: Ollama :11435, API :8010, tunnel (its ensure_running.sh never pulls models or restarts healthy services).
if ! ollama_up || ! rag_up || ! alive rag_tunnel; then
  say "rag: Ollama, API or tunnel down → strawberry-rag/scripts/ensure_running.sh"
  run "$RAG/scripts/ensure_running.sh"
fi
if ! alive rag_watchdog; then
  say "rag: watchdog down → strawberry-rag/scripts/start_watchdog.sh"; run "$RAG/scripts/start_watchdog.sh"
fi

# App site (needs the RAG API for /app-api/analyze, so it comes last).
if ! site_up || ! alive app_tunnel; then
  say "app: site or tunnel down → app/scripts/ensure_running.sh"
  run "$APP/scripts/ensure_running.sh"
fi
if ! alive app_watchdog; then   # app/scripts/start_all.sh is idempotent: here it only adds the watchdog
  say "app: watchdog down → app/scripts/start_all.sh"; run "$APP/scripts/start_all.sh"
fi

down=()
wx_up || down+=(weather); vision_up || down+=(vision); rag_up || down+=(rag-api); ollama_up || down+=(ollama)
site_up || down+=(app-site)
if [ ${#down[@]} -gt 0 ]; then say "still down: ${down[*]} (see $LOG and the blocks' logs/)"; exit 1; fi
