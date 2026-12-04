#!/usr/bin/env bash
# Stop services: ./stop.sh [tunnel|api|ollama ...]  (default: all)
# Waits until each process has exited, so a following start never talks to the old one (it can answer
# /health for a few seconds while shutting down).
. "$(dirname "$0")/_common.sh"
for s in "${@:-watchdog tunnel api ollama}"; do
  for name in $s; do
    if is_running "$name"; then
      kill "$(cat "$RUN_DIR/$name.pid")"
      for _ in $(seq 1 30); do is_running "$name" || break; sleep 0.5; done
      if is_running "$name"; then echo "$name still stopping (pid $(cat "$RUN_DIR/$name.pid"))"; else echo "stopped $name"; fi
    else echo "$name not running"; fi
    rm -f "$RUN_DIR/$name.pid"
  done
done
