#!/usr/bin/env bash
# Every 7 days: fetch new iNaturalist observations (--update), rebuild the manifest, assign splits
# to the new images and validate. Existing split assignments never change, so the test set stays fixed.
# Retraining is a separate, deliberate step: scripts/retrain.sh (it promotes only if the new model is
# at least as good on the same test set).
source "$(dirname "$0")/_common.sh"
if is_running weekly; then echo "weekly collector already running (pid $(cat "$RUN_DIR/weekly.pid"))"; exit 0; fi
cd "$ROOT" || exit 1
nohup bash -c "while true; do
  '$PY' -m sv collect-inat --update && '$PY' -m sv manifest && '$PY' -m sv split && '$PY' -m sv validate
  sleep 604800
done" >> "$LOG_DIR/weekly_collect.log" 2>&1 &
echo $! > "$RUN_DIR/weekly.pid"
echo "weekly collector started (pid $!), log: logs/weekly_collect.log"
