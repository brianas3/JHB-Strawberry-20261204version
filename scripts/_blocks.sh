# Shared helpers for the root service scripts (start_all, status, stop, ensure_all).
# They only CALL each block's own scripts and read its pid files; no block code is imported or changed.
PROJECT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WX="$PROJECT/strawberry-weather"; VS="$PROJECT/strawberry-vision"; RAG="$PROJECT/strawberry-rag"; APP="$PROJECT/app"
LOG_DIR="$PROJECT/logs"

# Pid file of each process the blocks manage (each block keeps its own run dir).
pidfile() {
  case "$1" in
    wx_api) echo "$WX/run/api.pid" ;;          wx_tunnel) echo "$WX/run/tunnel.pid" ;;
    wx_watchdog) echo "$WX/run/watchdog.pid" ;;
    vision) echo "$VS/logs/run/vision.pid" ;;  vision_watchdog) echo "$VS/logs/run/vision_watchdog.pid" ;;
    rag_api) echo "$RAG/run/api.pid" ;;        rag_ollama) echo "$RAG/run/ollama.pid" ;;
    rag_tunnel) echo "$RAG/run/tunnel.pid" ;;  rag_watchdog) echo "$RAG/run/watchdog.pid" ;;
    app_site) echo "$APP/run/site.pid" ;;      app_tunnel) echo "$APP/run/tunnel.pid" ;;
    app_watchdog) echo "$APP/run/watchdog.pid" ;;
  esac
}

# Same rule as the blocks' _common.sh: a zombie counts as dead (PID 1 here never reaps children).
# Reads /proc/<pid>/stat instead of `ps` (ps costs ~0.4 s per call on this server).
alive() {
  local pid stat; pid="$(cat "$(pidfile "$1")" 2>/dev/null)" || return 1
  [ -n "$pid" ] && stat="$(cat "/proc/$pid/stat" 2>/dev/null)" && [[ "$stat" != *") Z "* ]]
}
pid_of() { if alive "$1"; then cat "$(pidfile "$1")"; else echo "-"; fi; }

# Local health probes (fast: loopback, short timeouts).
up() { curl -sf -o /dev/null -m "${2:-3}" "$1"; }
wx_up()     { up http://127.0.0.1:8050/health 5; }
vision_up() { up http://127.0.0.1:8030/health 5; }
rag_up()    { up http://127.0.0.1:8010/health 5; }
ollama_up() { up http://127.0.0.1:11435/api/version; }
site_up()   { up http://127.0.0.1:8040/; }

# wait_for <probe function> <seconds>
wait_for() { local i; for ((i = 0; i < $2; i++)); do "$1" && return 0; sleep 1; done; "$1"; }
