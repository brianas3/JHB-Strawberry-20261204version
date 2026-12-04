#!/usr/bin/env bash
# Run ensure_running.sh every 5 minutes under nohup (survives SSH disconnects, not reboots).
source "$(dirname "$0")/_common.sh"
if is_running vision_watchdog; then echo "watchdog already running (pid $(cat "$RUN_DIR/vision_watchdog.pid"))"; exit 0; fi
nohup bash -c "while true; do '$ROOT/scripts/ensure_running.sh'; sleep 300; done" >> "$LOG_DIR/watchdog.log" 2>&1 &
echo $! > "$RUN_DIR/vision_watchdog.pid"
echo "watchdog started (pid $!), log: logs/watchdog.log"
