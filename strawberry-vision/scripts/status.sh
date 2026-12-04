#!/usr/bin/env bash
# What is running, which model is in production, and the /vision health answer.
source "$(dirname "$0")/_common.sh"
for s in vision vision_watchdog weekly; do is_running $s && echo "$s: running (pid $(cat "$RUN_DIR/$s.pid"))" || echo "$s: stopped"; done
echo "production model: $(readlink "$ROOT/runs/production" || echo none)"
curl -s -m 5 "http://127.0.0.1:$VISION_PORT/health" | head -c 300; echo
