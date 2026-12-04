# Shared settings for the vision scripts.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT/logs/run"; LOG_DIR="$ROOT/logs"
mkdir -p "$RUN_DIR" "$LOG_DIR"
PY="$ROOT/.venv/bin/python"
VISION_PORT="${VISION_PORT:-8030}"
# Zombies count as dead: PID 1 on this server never reaps children, and kill -0 succeeds on a zombie.
is_running() {
  local pid; pid="$(cat "$RUN_DIR/$1.pid" 2>/dev/null)" || return 1
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null && ! ps -o stat= -p "$pid" | grep -q '^Z'
}
