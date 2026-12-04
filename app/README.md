# Strawberry pest advisor: mobile web app

Flutter client of the `strawberry-rag` API, in the "field scanner" design (approved 2026-10-25). The grower
**scans a plant** (camera) or **uploads a photo** and gets the **recommendation**: the possible pest (an AI photo
guess, not a diagnosis), what to check in the field, and what to do as a ladder in IPM order with a UC IPM source
on every step. When the system is not sure, it says "Ask an expert" or "Take a new photo" instead. Every result
is kept in History on the device.

**For growers, photo input only** (the user's decision, 2026-10-25): no typed questions, no settings, nothing an
administrator would use. The county is the only thing the grower sets.

One code base: the web build runs now, and the same code builds Android and iOS apps later.

## Open it

The app has its **own site and public URL**, separate from the API's test URL:

- `scripts/start_all.sh` starts `server/site.py` on 127.0.0.1:8040, its own Cloudflare quick tunnel and a watchdog
  (`scripts/status.sh`, `scripts/stop.sh`). The strawberry-rag API must be running.
- Public URL: `run/public_url` (a random `*.trycloudflare.com`, new on every tunnel restart; a fixed address needs a
  named tunnel with a Cloudflare account and domain). HTTPS lets the phone camera open.
- The site serves only the app plus the API paths it uses (`GET /health`, `GET /demo/*`, `POST /app-api/analyze`),
  passing the phone's IP on for the rate limit (10 photos per minute per phone) and proving to the API that the
  request came through this site (`X-Proxy-Secret`, the shared `KB_PROXY_SECRET` read from `app/.env`; never sent
  back to the browser; without it the site still runs and logs one warning). The test page, `/ask`, `/docs`
  and MCP are not reachable from it. No access key. Static files are sent gzipped.
- Each build is served under its own path (`/b/<build id>/`), so a browser never mixes cached files of two builds
  (that once left the icons blank).

## Screens

| Screen | What it does |
|---|---|
| **Scan** (tab) | Green header with the app name and the county (tap to change); the dark scan card with viewfinder corners and the yellow shutter (phone: its camera app; laptop: an in-page webcam screen); **Upload from gallery** ("Upload a photo file" on a laptop); three examples and **See all 11** (`/demo/demo.json`) |
| **Result: pest found** | Photo with "AI photo guess, not confirmed"; pest name, photo match %, county, date; yellow **Check in the field first**; berry **Talk to a PCA before you spray**; **What to do** as the IPM ladder (Identify → Monitor → Cultural → Biological → Organic → Chemical, the last marked "Last resort"), each step with source chips and "Partly in source" (tap: what is missing); regional risk today (below), JH products, all sources. Bottom: **Share with PCA**, **New scan** |
| **Regional risk today** (row in a result) | From the weather service via the API's `risk`: a rated level (Low / Medium / High) with how it was made, "Weather-based" or "Seasonal (calendar)", and the reason; "No weather rule for this pest" (e.g. loopers: UC IPM gives no weather condition) or "No weather data", each with the service's reason; "Unavailable" when the service failed; "Not connected" when the API has no weather link; "Not rated" for an answer without a level in a shape the app does not know yet |
| **Result: no advice** | Unfamiliar photo, not sure, off-list pest, no guidance, or photo check offline: what happened, "Take a close-up", "Ask an expert", and "Why no answer?" (the server's reason) |
| **Result: no supported pest** | Says what it found without claiming the plant is healthy |
| **Result: retake** | Dark screen with a dashed frame, three photo tips and **Retake photo** |
| **Source sheet** | The UC IPM page, section, date, the cited excerpt, **Open on UC IPM** |
| **Share** | Copy text, Email or WhatsApp: the guess, the field check, the steps with sources (photo not attached) |
| **History** (tab) | Past scans with a small thumbnail, newest first, at most 20, on this device only; tap to see one again without the network; **Clear** (asks first) |

**Mobile only:** on any wider screen the whole app stays one 480 px phone column on a darker backdrop (like
vcgamers.com's mobile-first web), sheets included. Light theme only: the app is used outdoors.

## Build and test

```bash
scripts/build_web.sh        # flutter analyze + flutter test + web build into build/web
```

`server/site.py` serves `build/web` from disk, so a rebuild needs no restart (reload the page).

- `flutter test` runs offline (28 tests): the RAG block's recorded contract examples
  (`../strawberry-rag/contracts/examples`) parse, the client speaks the API, history persists, every result
  screen renders its outcome through a fake API, the regional risk row shows every weather-service answer
  (recorded `/risk` answers in `test/fixtures/risk/`), and the Share text, Copy, Email and WhatsApp links carry the
  exact text (special characters, long advice).
- The SDK is in `/workspace/users/genai01/tools/flutter` (Flutter 3.47.6 stable, Dart 3.13.5; analytics off).

Later, for a phone app: `flutter build apk --dart-define=API_BASE=https://<server>/` (Android SDK needed), and iOS
on a Mac. Without `API_BASE`, the web build talks to the server it was loaded from.

## Offline demo for the booth (`BOOTH.md`)

A second static build, `build/web_replay` (`scripts/build_replay.sh`, `--dart-define=REPLAY=true`), needs no
network and no API. The 11 sample photos show their real answers, recorded from the live site by
`scripts/record_replay.py` into `replay_data/` (photos, `responses/<slug>.json`, `manifest.json` with the date and
county). Any other photo says "Offline demo: sample photos only". History works. `scripts/serve_replay.sh` serves
it on 127.0.0.1:8045. In the normal build the replay code is compiled out (`replayMode` is a compile-time
constant), and the replay paths have their own tests (`flutter test --dart-define=REPLAY=true test_replay`, 3
tests, run by the build script). `BOOTH.md` is the demo-day runbook: live URL → replay → backup video
(`demo_video/`, git-ignored), the QR code, and what to say out loud.

## Layout

```
lib/main.dart                 app, PhoneFrame, the three tabs (HomeShell)
lib/theme.dart                tokens (field green, sticky-trap yellow, berry for experts only), Archivo display style
lib/app_services.dart         settings + history + thumbnail maker, passed to every screen
lib/settings.dart             county (shared_preferences); API base URL
lib/history.dart              on-device history (shared_preferences) and PNG thumbnails
lib/api/client.dart           GET /demo/demo.json; POST /app-api/analyze
lib/api/models.dart           lenient typed views of the /analyze response
lib/screens/scan_tab.dart     home
lib/screens/photo_flow.dart   camera / gallery / webcam → result
lib/screens/result_screen.dart  waiting, pest found, no advice, no supported pest, retake; share text
lib/screens/history_tab.dart  History tab
lib/screens/camera_screen.dart, lib/camera/  in-page webcam for laptop browsers (getUserMedia, SDK only)
lib/widgets/ladder.dart       the IPM ladder, source chips, "Partly in source"
lib/widgets/sheets.dart       county, source, sources list, share, partial-note sheets
lib/widgets/ui.dart           PhoneFrame, tab header, photo header, sheet, field check, expert row, rows, bottom bar
server/site.py                the end-product site: static build under /b/<build id>/ + the app's API paths (stdlib)
scripts/                      build_web, start_all, start_site, start_tunnel, ensure_running, status, stop;
                              booth: record_replay.py, build_replay.sh, serve_replay.sh, booth_qr.py
lib/replay.dart               the replay build's constants (REPLAY, REPLAY_NOTE, the "sample photos only" text)
replay_data/                  recorded sample answers for the offline demo (manifest.json: date, county)
assets/fonts/                 Archivo (variable, Latin subset; original in source/, not bundled), Atkinson Hyperlegible (SIL OFL)
test/app_test.dart            28 offline tests; test/fixtures/risk/ recorded weather-service answers
test_replay/replay_test.dart  3 tests of the replay build (run with --dart-define=REPLAY=true)
BOOTH.md                      demo-day runbook
```

## Limits (2026-11-10)

- First load is about 3.4 MB over the network (measured cold in headless Chrome, 2026-11-10: 3.40 MB through the
  tunnel, was 3.54 MB): CanvasKit wasm 2.06 MB and app code 0.81 MB gzipped, fonts, three example photos. Later
  loads come from the browser cache. Brotli would save about 0.75 MB more but needs a build tool and a check that
  the tunnel passes it on (owner's decision).
- Photos are resized on the phone to at most 2048 px (the model reads 1024 px) before upload.
- Share sends text only (no photo attachment without a new package). History lives in the browser's storage:
  clearing site data removes it.
- No offline queue, no login.
- English only.
