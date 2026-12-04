# Shared settings for the end-product site scripts. Override in the environment.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT/run"; LOG_DIR="$ROOT/logs"
mkdir -p "$RUN_DIR" "$LOG_DIR"
SITE_PORT="${SITE_PORT:-8040}"
API_URL="${API_URL:-http://127.0.0.1:8010}"   # the strawberry-rag API

# Zombies count as dead (PID 1 never reaps children here, and kill -0 succeeds on a zombie).
is_running() {
  local pid; pid="$(cat "$RUN_DIR/$1.pid" 2>/dev/null)" || return 1
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null && ! ps -o stat= -p "$pid" | grep -q '^Z'
}
