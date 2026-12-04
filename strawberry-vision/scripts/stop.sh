#!/usr/bin/env bash
# Stop the vision services: scripts/stop.sh [vision|vision_watchdog|weekly]  (default: all)
source "$(dirname "$0")/_common.sh"
for name in ${1:-vision vision_watchdog weekly}; do
  if is_running "$name"; then kill "$(cat "$RUN_DIR/$name.pid")" && echo "stopped $name"; else echo "$name not running"; fi
done
