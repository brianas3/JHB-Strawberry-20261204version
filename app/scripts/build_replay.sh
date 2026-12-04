#!/usr/bin/env bash
# Offline booth demo: a separate static build in build/web_replay that needs no network and no API.
# The 11 sample photos answer with their recorded /app-api/analyze responses (replay_data/, made by
# scripts/record_replay.py); any other photo says "Offline demo: sample photos only". build/web (the live site) is
# not touched. Serve it with scripts/serve_replay.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="${FLUTTER_HOME:-/workspace/users/genai01/tools/flutter}/bin:$PATH"
DATA=replay_data OUT="$PWD/build/web_replay"
[ -f "$DATA/manifest.json" ] || { echo "no $DATA/manifest.json: run python3 scripts/record_replay.py first" >&2; exit 1; }
NOTE="$(python3 -c 'import json, datetime as d, sys
m = json.load(open(sys.argv[1]))
t = d.datetime.fromisoformat(m["recorded_at"]).astimezone()
print("on {:%Y-%m-%d} for {} County".format(t, m["county"]))' "$DATA/manifest.json")"
flutter test --dart-define=REPLAY=true test_replay   # the replay paths, compiled as this build is
flutter build web --release --base-href / --no-web-resources-cdn --dart-define=REPLAY=true \
  --dart-define="REPLAY_NOTE=$NOTE" -o "$OUT"
rm -rf "$OUT/demo" "$OUT/replay"
cp -r "$DATA/demo" "$OUT/demo"                 # /demo/demo.json + photos, same paths as the live site
mkdir -p "$OUT/replay"
cp "$DATA"/responses/*.json "$DATA/manifest.json" "$OUT/replay/"   # replay/<slug>.json, read instead of the API
echo "built $OUT ($NOTE): scripts/serve_replay.sh"
