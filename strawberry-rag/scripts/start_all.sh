#!/usr/bin/env bash
# Option A: run everything on this server and publish it. Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")"
./start_ollama.sh
./start_api.sh
./start_tunnel.sh
./start_watchdog.sh
