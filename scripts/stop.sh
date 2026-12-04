#!/usr/bin/env bash
# Stop the blocks in reverse start order through their own stop scripts:
#   scripts/stop.sh --yes [app] [rag] [vision] [weather]     (no block names = all four: app → RAG → vision → weather)
# Requires --yes. Watchdogs are stopped too (each block's stop.sh does that), so nothing comes back by itself
# until scripts/start_all.sh or scripts/ensure_all.sh runs (an interactive shell runs ensure_all.sh, see ~/.bashrc).
set -uo pipefail
. "$(dirname "$0")/_blocks.sh"
yes=0; blocks=()
for a in "$@"; do
  case "$a" in
    --yes) yes=1 ;;
    app|rag|vision|weather) blocks+=("$a") ;;
    *) echo "unknown argument: $a"; exit 2 ;;
  esac
done
if [ "$yes" != 1 ]; then
  echo "This stops the live services (public URLs change when the tunnels restart). Re-run with --yes:"
  echo "  scripts/stop.sh --yes [app] [rag] [vision] [weather]"
  exit 2
fi
[ ${#blocks[@]} -eq 0 ] && blocks=(app rag vision weather)
want() { local b; for b in "${blocks[@]}"; do [ "$b" = "$1" ] && return 0; done; return 1; }

want app     && { echo "== app";     "$APP/scripts/stop.sh"; }
want rag     && { echo "== rag";     "$RAG/scripts/stop.sh"; }
want vision  && { echo "== vision";  "$VS/scripts/stop.sh"; }
want weather && { echo "== weather"; "$WX/scripts/stop.sh"; }
exit 0
