#!/usr/bin/env bash
# One table for the four blocks: scripts/status.sh [--local]   (--local: skip the public-URL checks)
# Columns: block, port, local /health, pid, watchdog alive, public URL (each block's run/public_url), URL answers.
# Exit 1 if any local health check fails. Reads pid files and probes HTTP only; starts and stops nothing.
set -uo pipefail
. "$(dirname "$0")/_blocks.sh"
LOCAL=0; [ "${1:-}" = "--local" ] && LOCAL=1

code() { local c; c="$(curl -s -o /dev/null -m "${2:-5}" -w '%{http_code}' "$1" 2>/dev/null)"; echo "${c:-000}"; }
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# Public URL checks go over the internet: run them in parallel, before the table.
declare -A URL=([weather]="$(head -1 "$WX/run/public_url" 2>/dev/null)" [rag-api]="$(head -1 "$RAG/run/public_url" 2>/dev/null)"
                [app-site]="$(head -1 "$APP/run/public_url" 2>/dev/null)")
declare -A TUN=([weather]=wx_tunnel [rag-api]=rag_tunnel [app-site]=app_tunnel)
declare -A PATHQ=([weather]=/health [rag-api]=/health [app-site]=/)
for b in weather rag-api app-site; do
  if [ "$LOCAL" = 0 ] && [ -n "${URL[$b]}" ] && alive "${TUN[$b]}"; then
    ( code "${URL[$b]}${PATHQ[$b]}" 20 > "$TMP/$b" ) &
  fi
done
wait

bad=0
fmt='%-11s %-6s %-9s %-8s %-9s %-55s %s\n'
row() {  # block port health_url pid_name watchdog_name
  local h wd="-" u="-" s="-"
  h="$(code "$3")"; if [ "$h" = 200 ]; then h=ok; else h="DOWN($h)"; bad=1; fi
  [ -n "$5" ] && { if alive "$5"; then wd=alive; else wd=DEAD; fi; }
  if [ -n "${TUN[$1]:-}" ]; then
    u="${URL[$1]:-none}"
    if [ "$LOCAL" = 1 ]; then s="not checked"
    elif ! alive "${TUN[$1]}"; then s="no tunnel"
    elif [ -f "$TMP/$1" ]; then s="$(cat "$TMP/$1")"; [ "$s" = 200 ] && s="yes" || s="NO($s)"; fi
  fi
  printf "$fmt" "$1" "$2" "$h" "$(pid_of "$4")" "$wd" "$u" "$s"
}
printf "$fmt" BLOCK PORT HEALTH PID WATCHDOG "PUBLIC URL" ANSWERS
row weather 8050 http://127.0.0.1:8050/health wx_api wx_watchdog
row vision 8030 http://127.0.0.1:8030/health vision vision_watchdog
row rag-api 8010 http://127.0.0.1:8010/health rag_api rag_watchdog
row rag-ollama 11435 http://127.0.0.1:11435/api/version rag_ollama ""
row app-site 8040 http://127.0.0.1:8040/ app_site app_watchdog
exit $bad
