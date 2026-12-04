#!/usr/bin/env bash
# Start our own Ollama server and make sure the configured local model is pulled.
set -euo pipefail
. "$(dirname "$0")/_common.sh"
MODEL="${OLLAMA_MODEL:-qwen2.5:7b}"
if is_running ollama; then echo "ollama already running (pid $(cat "$RUN_DIR/ollama.pid"))"; else
  # Use the GPU with the most free memory right now (the GPUs are shared).
  GPU="${GPU:-$(nvidia-smi --query-gpu=index,memory.free --format=csv,noheader,nounits | sort -t, -k2 -nr | head -1 | cut -d, -f1)}"
  CUDA_VISIBLE_DEVICES="$GPU" OLLAMA_HOST="127.0.0.1:$OLLAMA_PORT" \
  OLLAMA_CONTEXT_LENGTH=8192 OLLAMA_NUM_PARALLEL=2 OLLAMA_KEEP_ALIVE=30m \
    nohup "$OLLAMA_BIN" serve >> "$LOG_DIR/ollama.log" 2>&1 &
  echo $! > "$RUN_DIR/ollama.pid"
  for _ in $(seq 1 30); do curl -sf "http://127.0.0.1:$OLLAMA_PORT/api/version" >/dev/null && break; sleep 1; done
  echo "ollama started on :$OLLAMA_PORT (GPU $GPU, pid $(cat "$RUN_DIR/ollama.pid"))"
fi
[ -n "${OLLAMA_SKIP_PULL:-}" ] || OLLAMA_HOST="127.0.0.1:$OLLAMA_PORT" "$OLLAMA_BIN" pull "$MODEL" 2>&1 | tail -1
