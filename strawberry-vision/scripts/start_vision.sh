#!/usr/bin/env bash
# Serve the production model at http://127.0.0.1:$VISION_PORT/vision (for the RAG block's vision_url).
source "$(dirname "$0")/_common.sh"
if is_running vision; then echo "vision already running (pid $(cat "$RUN_DIR/vision.pid"))"; exit 0; fi
cd "$ROOT" || exit 1
nohup "$PY" -m sv serve --port "$VISION_PORT" >> "$LOG_DIR/vision.log" 2>&1 &
echo $! > "$RUN_DIR/vision.pid"
echo "vision on http://127.0.0.1:$VISION_PORT/vision (pid $!)"
