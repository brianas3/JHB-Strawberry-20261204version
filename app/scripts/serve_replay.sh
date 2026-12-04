#!/usr/bin/env bash
# Serve the offline booth demo (build/web_replay) as static files: scripts/serve_replay.sh [port] [bind address]
# Default 127.0.0.1:8045 (the next free port if 8045 is taken). Bind 0.0.0.0 only to open it from a phone on the
# same hotspot; it serves nothing but the demo files. Stops with Ctrl+C.
set -euo pipefail
cd "$(dirname "$0")/.."
DIR="$PWD/build/web_replay"
[ -f "$DIR/index.html" ] || { echo "no $DIR: run scripts/build_replay.sh first" >&2; exit 1; }
PORT="${1:-8045}" BIND="${2:-127.0.0.1}"
until python3 -c 'import socket, sys; socket.socket().bind((sys.argv[1], int(sys.argv[2])))' "$BIND" "$PORT" 2>/dev/null; do
  PORT=$((PORT + 1))
done
echo "offline demo on http://$BIND:$PORT/ (Ctrl+C stops it)"
exec python3 -m http.server "$PORT" --bind "$BIND" --directory "$DIR"
