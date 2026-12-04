#!/usr/bin/env bash
# Build the web app into build/web; server/site.py serves it at / on its own URL (static files: a rebuild
# needs no restart).
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="${FLUTTER_HOME:-/workspace/users/genai01/tools/flutter}/bin:$PATH"
flutter analyze
flutter test
# Local CanvasKit (no Google CDN at runtime), base path /app/.
flutter build web --release --base-href / --no-web-resources-cdn
echo "built build/web → served by server/site.py (scripts/start_all.sh): http://127.0.0.1:8040/ and run/public_url"
