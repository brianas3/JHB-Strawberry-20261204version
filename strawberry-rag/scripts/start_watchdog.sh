#!/usr/bin/env bash
# Run ensure_running.sh every 5 minutes in the background (survives SSH disconnects;
# not reboots — this server has no cron or systemd user services, so after a reboot
# run scripts/start_all.sh once).
. "$(dirname "$0")/_common.sh"
if is_running watchdog; then echo "watchdog already running (pid $(cat "$RUN_DIR/watchdog.pid"))"; exit 0; fi
nohup bash -c "while true; do '$ROOT/scripts/ensure_running.sh'; sleep 300; done" >/dev/null 2>&1 &
echo $! > "$RUN_DIR/watchdog.pid"
echo "watchdog started (pid $(cat "$RUN_DIR/watchdog.pid")), log: logs/watchdog.log"
