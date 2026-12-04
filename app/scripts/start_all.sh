#!/usr/bin/env bash
# Site + its own public URL + a watchdog (every 5 min). The strawberry-rag API must be running
# (../strawberry-rag/scripts/start_all.sh). After a server reboot, run this once again.
set -euo pipefail
. "$(dirname "$0")/_common.sh"
"$ROOT/scripts/start_site.sh"
"$ROOT/scripts/start_tunnel.sh"
if is_running watchdog; then echo "watchdog already running"; else
  nohup bash -c "while true; do '$ROOT/scripts/ensure_running.sh'; sleep 300; done" >/dev/null 2>&1 &
  echo $! > "$RUN_DIR/watchdog.pid"; echo "watchdog started (pid $(cat "$RUN_DIR/watchdog.pid"))"
fi
