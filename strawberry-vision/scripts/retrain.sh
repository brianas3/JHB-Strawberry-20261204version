#!/usr/bin/env bash
# Retrain with the champion/challenger gate, under nohup (SSH may drop). Log: logs/retrain.log
source "$(dirname "$0")/_common.sh"
cd "$ROOT" || exit 1
nohup "$PY" -m sv retrain "$@" >> "$LOG_DIR/retrain.log" 2>&1 &
echo "retrain started (pid $!), log: logs/retrain.log"
