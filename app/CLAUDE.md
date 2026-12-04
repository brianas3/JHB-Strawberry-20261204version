# CLAUDE.md

The mobile web app (Flutter) of the strawberry pest system. Owned by the user, like `strawberry-vision/` and
`strawberry-rag/`. See `README.md` for screens, build and limits; root `CLAUDE.md` for repository rules.

- **For growers, photo input only** (user's decision 2026-10-25): no typed questions (the Ask tab was removed), no
  settings, no access key or server address, nothing for administrators. The county is the only setting.
- **Client only.** It talks to the RAG API over HTTP (`/demo/demo.json` and the keyless `POST /app-api/analyze`)
  and never reads another block's code. The contract is
  `../strawberry-rag/contracts/analyze_response.schema.json`; tests read its recorded examples. Parse new optional
  fields leniently.
- **Commands** (from this folder; `export PATH=/workspace/users/genai01/tools/flutter/bin:$PATH`):
  `flutter analyze`, `flutter test`, `scripts/build_web.sh` (analyze + test + build into `build/web`,
  base href `/`, local CanvasKit). `server/site.py` (port 8040, own quick tunnel, `scripts/start_all.sh`) serves
  it (gzipped) and forwards only the app's API paths with `X-Proxy-Secret` (`KB_PROXY_SECRET` parsed from
  `app/.env`, never logged, never sent to the browser) and `cf-connecting-ip`; a rebuild needs no restart. After
  changing `site.py`: `scripts/stop.sh site && scripts/start_site.sh`.
- **Design: "field scanner"** (approved by the user 2026-10-25; the review mockups were a Claude Design canvas).
  Tokens in `theme.dart` (`C.*`, `display()`); Archivo widened for titles only, Atkinson for text. Yellow = the
  main action and "check in the field"; berry = only "talk to an expert" / stop. The IPM ladder
  (`widgets/ladder.dart`) is the signature: categories numbered in IPM order, chemical last as "Last resort".
- **Mobile only** (user's choice, reference vcgamers.com): `PhoneFrame` in `MaterialApp.builder` keeps every screen
  a 480 px column on wider screens. Don't add wide-screen layouts. Light theme only.
- **Honesty in the UI:** results say "AI photo guess, not confirmed"; "no supported pest" never says "healthy";
  the waiting screen is a plain progress line (`/analyze` is one call, so no fake step-by-step progress).
- **Caching:** `site.py` serves each build under `/b/<build id>/` (rewrites `<base href>` in index.html). Never go
  back to long-cached unversioned asset paths: Flutter reuses file names across builds (the tree-shaken icon font,
  FontManifest.json), and a cached old icon font showed blank icons in the user's Chrome.
- **Dependencies:** D10 (Flutter SDK 3.47.6 + `http`, `image_picker`, `shared_preferences`, `url_launcher`) and
  D11 (Archivo font), both approved 2026-10-25. Anything new needs the user's approval and an entry in
  `DEPENDENCIES.md`. Archivo is bundled as a Latin subset (2026-11-10; original in `assets/fonts/source/`): a
  title with a character outside it falls back to Roboto, so re-cut it from the original (`DEPENDENCIES.md`).
- **Regional risk row** (`riskLine` in `result_screen.dart`): rated → level + "Weather-based" / "Seasonal
  (calendar)"; `no_rule` / `no_data` → their label + the service's reason; never "Not connected" for a pest the
  service answered.
- **Offline replay build** (booth, `BOOTH.md`): `--dart-define=REPLAY=true` via `scripts/build_replay.sh` →
  `build/web_replay`. Branch only on the const `replayMode` (`lib/replay.dart`), so the normal build compiles the
  replay code out. Never pass it as a runtime flag. Replay reads `replay/<slug>.json` (recorded by
  `scripts/record_replay.py`, never hand-edited) and never calls the API. A non-sample photo says "Offline demo:
  sample photos only". The same grower rules hold there. Replay tests live in `test_replay/` (run with the define).
- **Lessons:**
  - `Align` inside a Scaffold `bottomNavigationBar` fills the whole screen unless `heightFactor: 1`.
  - A `Container` with `alignment` stretches to the full width inside a `Wrap` or `WidgetSpan`; size chips with
    `Center(widthFactor: 1)` (`SourceChip`).
  - A `BoxDecoration` with `borderRadius` needs a uniform border.
  - Flutter web ignores mouse drags on lists unless `scrollBehavior.dragDevices` includes the mouse.
  - On a laptop, `<input capture>` (image_picker's camera on web) only opens a file picker. Laptops get
    `CameraScreen` (getUserMedia, `lib/camera/`, SDK-only bindings, conditional import so tests and app builds use
    the stub); phones keep their camera app. Start the picker before any `await`: browsers open pickers only
    straight from a tap (`pickPhoto`).
  - The product site must pass `cf-connecting-ip` to the API, or every phone shares one rate-limit bucket. Local
    tools (QA, curl, other blocks) all share the 127.0.0.1 bucket (10 photos a minute): headless QA must pace
    itself and retry a 429 after a minute.
  - Image decoding (`makeThumbnail`) hangs in widget tests: tests pass a no-op `thumbnail` to `AppServices`.
  - After `stop.sh`, wait for the old process to exit (the scripts now do): a dying API still answered `/health`,
    so a quick start and test talked to the old code.
  - Headless screenshots: enable the semantics tree (click `flt-semantics-placeholder`), find nodes by text, send
    real pointer events through DevTools; widgets scrolled off screen have no semantics node. `history.back()`
    leaves the app (routes are not browser history): close sheets by tapping the scrim.
