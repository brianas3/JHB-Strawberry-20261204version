# Shared settings for the service scripts. Override any of these in the environment.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUN_DIR="$ROOT/run"; LOG_DIR="$ROOT/logs"
mkdir -p "$RUN_DIR" "$LOG_DIR"
OLLAMA_BIN="${OLLAMA_BIN:-$HOME/.local/ollama/bin/ollama}"
OLLAMA_PORT="${OLLAMA_PORT:-11435}"        # 11434 belongs to another user's Ollama
API_PORT="${API_PORT:-8010}"
# Load .env as plain KEY=value pairs (never executed as shell code).
if [ -f "$ROOT/.env" ]; then
  while IFS='=' read -r k v || [ -n "$k" ]; do
    [[ "$k" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
    v="${v#"${v%%[![:space:]]*}"}"; v="${v%"${v##*[![:space:]]}"}"; v="${v%\"}"; v="${v#\"}"
    export "$k=$v"
  done < "$ROOT/.env"
fi

# A dead child can stay a zombie here (PID 1 never reaps it), and kill -0 succeeds on zombies,
# so check the process state too.
is_running() {
  local pid; pid="$(cat "$RUN_DIR/$1.pid" 2>/dev/null)" || return 1
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null && ! ps -o stat= -p "$pid" | grep -q '^Z'
}
