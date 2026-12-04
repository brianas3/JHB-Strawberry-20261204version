#!/usr/bin/env bash
# Run by the watchdog every 5 min. Restart /vision if it is down, not answering, or serving a different
# model than runs/production (so `python -m sv promote` takes effect without a manual restart).
source "$(dirname "$0")/_common.sh"
want="$(readlink "$ROOT/runs/production")"
# The served threshold must match the model card too (re-evaluating a run rewrites its card).
tau="$("$PY" -c "import json;print(json.load(open('$ROOT/runs/production/model_card.json'))['threshold'])")"
health="$(curl -s -m 10 "http://127.0.0.1:$VISION_PORT/health")"
if ! is_running vision || [ -z "$health" ] || [[ "$health" != *"$want"* ]] || [[ "$health" != *"\"threshold\": $tau"* ]]; then
  echo "$(date -Is) vision down or stale (want $want), restarting"
  "$(dirname "$0")/stop.sh" vision
  # Also free the port from any older server whose pid file was lost.
  stale="$(ss -ltnp 2>/dev/null | grep ":$VISION_PORT " | grep -o 'pid=[0-9]*' | cut -d= -f2)"
  [ -n "$stale" ] && kill $stale 2>/dev/null
  sleep 2
  "$(dirname "$0")/start_vision.sh"
fi
