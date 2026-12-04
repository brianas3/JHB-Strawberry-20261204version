#!/usr/bin/env bash
# Whole-project integration run → integration/reports/integration_<YYYY-MM-DD_HHMM>.md (+ logs/ next to it).
#   integration/run_all.sh [--tag NAME]
# Offline block tests run in parallel (rag pytest, vision unittest, weather pytest read-only, app flutter test);
# the checks against the live services run one after another because they share the RAG API's 10/min limit:
# rag scripts/demo_check.sh, rag `kb e2e` (nohup), integration/check_contracts.py, scripts/status.sh.
# Starts and stops no service and edits no block file (weather runs with no pytest cache and no bytecode).
# Exit 1 if any check fails. A failure may come from a block's own pending work: record it, fix it in that block.
set -uo pipefail
INT="$(cd "$(dirname "$0")" && pwd)"; PROJECT="$(dirname "$INT")"
TAG=""; [ "${1:-}" = "--tag" ] && TAG="_${2:?--tag needs a name}"
TS="$(date +%Y-%m-%d_%H%M)"; NAME="integration_${TS}${TAG}"
REPORTS="$INT/reports"; LOGS="$REPORTS/logs/$NAME"
REPORT="$REPORTS/$NAME.md"
[ -e "$REPORT" ] && { echo "$REPORT exists (never overwritten); wait a minute or use --tag"; exit 2; }
mkdir -p "$LOGS"
RAG="$PROJECT/strawberry-rag"; VS="$PROJECT/strawberry-vision"; WX="$PROJECT/strawberry-weather"; APP="$PROJECT/app"
FLUTTER_BIN=/workspace/users/genai01/tools/flutter/bin
declare -A RES DUR SUM
ORDER=(rag_pytest vision_unittest weather_pytest app_flutter_test rag_demo_check rag_e2e contracts status)

# check <name> <dir> <command...>: runs it, log in $LOGS/<name>.log, result pass/fail by exit status.
check() {
  local name="$1" dir="$2"; shift 2
  local t0=$SECONDS
  ( cd "$dir" && "$@" ) > "$LOGS/$name.log" 2>&1
  local rc=$?
  echo "$rc $((SECONDS - t0))" > "$LOGS/$name.rc"
}
collect() {
  local name="$1" rc dur
  read -r rc dur < "$LOGS/$name.rc" 2>/dev/null || { rc=99; dur=0; }
  RES[$name]=$([ "$rc" = 0 ] && echo pass || echo "FAIL (exit $rc)"); DUR[$name]=$dur
}
last() { grep -v '^\s*$' "$LOGS/$1.log" | grep -E "$2" | tail -1 | cut -c1-200; }

echo "integration run $NAME (logs: ${LOGS#"$PROJECT/"})"
# 1. Offline block tests, in parallel.
check rag_pytest "$RAG" .venv/bin/python -m pytest -q -p no:cacheprovider &
check vision_unittest "$VS" env CUDA_VISIBLE_DEVICES= .venv/bin/python -m unittest discover -s tests &
check weather_pytest "$WX" env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider &
check app_flutter_test "$APP" env PATH="$FLUTTER_BIN:$PATH" flutter test &
UNIT_PIDS=$(jobs -p)

# 2. Live checks, one after another.
check rag_demo_check "$RAG" scripts/demo_check.sh
E2E_LOG="logs/e2e_${NAME}.log"
check rag_e2e "$RAG" bash -c "nohup .venv/bin/python -m kb e2e > '$E2E_LOG' 2>&1 & pid=\$!; wait \$pid; rc=\$?; cat '$E2E_LOG'; exit \$rc"
check contracts "$PROJECT" strawberry-rag/.venv/bin/python integration/check_contracts.py --out "$REPORTS/contracts_${TS}${TAG}.md"
wait $UNIT_PIDS
check status "$PROJECT" scripts/status.sh
for c in "${ORDER[@]}"; do collect "$c"; done

# Summaries and links to the block reports.
SUM[rag_pytest]="$(last rag_pytest 'passed|failed|error')"
SUM[vision_unittest]="$(last vision_unittest '^(Ran |OK|FAILED)') / $(last vision_unittest '^Ran ')"
SUM[weather_pytest]="$(last weather_pytest 'passed|failed|error')"
SUM[app_flutter_test]="$(last app_flutter_test 'All tests passed|Some tests failed|[0-9]+:[0-9]+ \+[0-9]+')"
SUM[rag_demo_check]="$(last rag_demo_check '^(READY|NOT READY)') — $(last rag_demo_check 'pass, .* fail')"
SUM[contracts]="$(tail -1 "$LOGS/contracts.log" | cut -c1-300)"
SUM[status]="see table below"
e2e_report="$(grep -o '"report": "[^"]*"' "$LOGS/rag_e2e.log" | tail -1 | cut -d'"' -f4)"
e2e_counts="$(tr -d '\n ' < "$LOGS/rag_e2e.log" | grep -o '"counts":{[^}]*}' | tail -1)"
SUM[rag_e2e]="${e2e_counts:-no summary (see log)}"
demo_report="$(grep -o 'reports/demo_[^ ]*\.md' "$LOGS/rag_demo_check.log" | tail -1)"
# kb e2e exits 0 even with failed scenarios: a "fail" count above 0 is a failure here.
if [[ "$e2e_counts" =~ \"fail\":([0-9]+) ]] && [ "${BASH_REMATCH[1]}" -gt 0 ]; then RES[rag_e2e]="FAIL (${BASH_REMATCH[1]} scenario(s))"; fi
[ -z "$e2e_counts" ] && [ "${RES[rag_e2e]}" = pass ] && RES[rag_e2e]="FAIL (no summary)"

link() { [ -n "$2" ] && [ -e "$1/$2" ] && echo "[${2}](../../${1#"$PROJECT/"}/$2)" || echo "-"; }
declare -A LINK=(
  [rag_pytest]="-" [vision_unittest]="-" [weather_pytest]="-" [app_flutter_test]="-" [status]="-"
  [rag_demo_check]="$(link "$RAG" "$demo_report")"
  [rag_e2e]="$(link "$RAG" "$e2e_report")"
  [contracts]="[contracts_${TS}${TAG}.md](contracts_${TS}${TAG}.md)"
)
fails=0
{
  echo "# Integration run $NAME"
  echo
  echo "Started $(date -d "@$(( $(date +%s) - SECONDS ))" '+%F %T %Z'), took $((SECONDS / 60)) min. Command: \`integration/run_all.sh${TAG:+ --tag ${TAG#_}}\`."
  echo "Logs: [logs/$NAME/](logs/$NAME/). Block tests are offline; the live checks use the running services."
  echo
  echo "| check | result | s | summary | block report |"
  echo "|---|---|---|---|---|"
  for c in "${ORDER[@]}"; do
    [ "${RES[$c]}" = pass ] || fails=$((fails + 1))
    s="${SUM[$c]//|/\\|}"
    echo "| [$c](logs/$NAME/$c.log) | ${RES[$c]} | ${DUR[$c]} | $s | ${LINK[$c]} |"
  done
  echo
  echo "## Services (scripts/status.sh)"
  echo
  echo '```'
  cat "$LOGS/status.log"
  echo '```'
  echo
  echo "## Failure details"
  echo
  for c in "${ORDER[@]}"; do
    [ "${RES[$c]}" = pass ] && continue
    echo "### $c"; echo; echo '```'; grep -E 'FAIL|Error|error|failed|Traceback|assert' "$LOGS/$c.log" | head -25 | cut -c1-240; echo '```'; echo
  done
  [ "$fails" = 0 ] && echo "None."
} > "$REPORT"
echo "$fails failing check(s) → ${REPORT#"$PROJECT/"}"
[ "$fails" = 0 ]
