# Execution log: app (newest first)

## 2026-11-10 (overnight, booth follow-up, worker "app")

- **Offline replay build** for the 14 Dec booth (TODO E8). `lib/replay.dart` (`REPLAY` and `REPLAY_NOTE`
  dart-defines, compile-time constants). In replay, `ResultScreen` reads `replay/<slug>.json` through
  `AdvisorClient.replayAnswer` instead of POSTing. A non-sample photo gets "Offline demo: sample photos only"
  with nothing to retry. Home shows a banner with the recording date and county.
  - `scripts/record_replay.py` (stdlib) recorded the 11 samples from the live site at 03:22 CST, county Ventura,
    via :8040 with the proxy header. All statuses equal demo.json's `expect`. Stored in `replay_data/` (948 KB).
  - `scripts/build_replay.sh` runs `flutter test --dart-define=REPLAY=true test_replay` (3 tests) and builds
    `build/web_replay` without touching `build/web`.
  - `scripts/serve_replay.sh` serves it with `python3 -m http.server` on 127.0.0.1:8045, or the next free port.
  - Normal build: `main.dart.js` 2,734,086 → 2,734,111 bytes (+25 B, no replay string or path in it).
- Headless replay QA with Chrome resolving no host but 127.0.0.1: 22/22, 47 requests, zero `/app-api`, none
  outside the replay server, no POST.
- **Backup video** `demo_video/booth_demo.mp4`: CDP screencast resampled to 25 fps, H.264 (ffmpeg 4.2.2 from a
  throwaway venv), 57 s, 390×844, plus a poster PNG. `demo_video/` is git-ignored.
- **`BOOTH.md`**: runbook (day before, three fallbacks, QR code via `scripts/booth_qr.py`, honest limits).

## 2026-11-10 (overnight run, worker "app")

- **PLAN #4, app side: proxy secret.** `server/site.py` parses `KB_PROXY_SECRET` from `app/.env` (KEY=value
  lines, comments skipped; the site runs as `python3 -I`, so no dotenv) and sends `X-Proxy-Secret` on every
  forwarded request (`/health`, `/demo/*`, `/app-api/analyze`) next to `cf-connecting-ip`. Forwarded request
  headers stay a whitelist, so a browser-sent `X-Proxy-Secret` is dropped, and reply headers are built by the site,
  so the secret never reaches the browser. Missing secret: one startup warning without the value, no header.
  Checked with a fake upstream on a spare port (secret matched, client IP passed, no header in the browser reply,
  value not in the log); site restarted (`scripts/stop.sh site && scripts/start_site.sh`), `/health` 200 and
  `POST /app-api/analyze` (demo spider-mite photo) 200 `answered`.
- **Bug A4: regional risk row.** It said "Not connected yet" for pests the weather service answers without a level
  (loopers: `risk_status: no_rule`). New `riskLine()` in `result_screen.dart`: rated → level + "Weather-based" /
  "Seasonal (calendar)" (from `basis`) + reason; `no_rule` → "No weather rule for this pest" + reason; `no_data` →
  "No weather data" + reason; `status: unavailable` → "Unavailable"; no `risk` or `not_connected` → "Not
  connected"; an `ok` answer without a level in an unknown shape → "Not rated" (decision: honest, no guess).
  `Risk` parses `risk_status` and `basis`; `InfoRow` got `trailingNote` (basis under the level) and `status` (a
  long label on its own line). Fixtures: real `GET :8050/risk?county=Ventura&pest_group=…` answers for
  spider_mites (weather), armyworms (seasonal), loopers (no_rule) in `test/fixtures/risk/`; no_data is hand-written
  in `wx/rules.py`'s shape (no pest/county lacked data tonight). 8 widget tests.
- **Share tests.** `emailShareUri` / `whatsAppShareUri` (moved out of the share sheet, same URLs): tests for exact
  round trips with `& # + % " < ; = ? ° Ünïcode 🍓`, newlines and tabs, no raw spaces or `+` in the links, and a
  >15 000-character advice shared whole in IPM order; a widget test that Copy puts the exact share text on the
  clipboard. Real-phone checks stay with the owner.
- **First load.** Measured cold in headless Chrome (fresh profile, 390×844): public URL 3.54 MB → 3.40 MB; local
  9.44 MB → 3.41 MB. Changes: `site.py` gzips JS/wasm/fonts/JSON (stdlib, cached per file version; the Cloudflare
  tunnel already gzipped, so this only matters without it); Archivo cut to a Latin subset (254 → 110 KB gzipped,
  both axes kept; screens pixel-identical before/after; the original is in `assets/fonts/source/`, see
  `DEPENDENCIES.md`). Not done: pinning Archivo to weight 800 (65 KB more, but sub-pixel edge shifts in titles);
  Brotli (≈0.75 MB less, needs a build tool and an untested tunnel pass-through); `--wasm`/skwasm (renderer change).
  Icons were already tree-shaken (11 KB), and only the Atkinson weights in use are bundled.
- **Tests:** 16 → 28 (`flutter analyze` clean). Rebuilt with `scripts/build_web.sh`. Headless QA
  (`.overnight/qa/app/qa_app.py`: all 11 sample photos, risk row rated + loopers, Share links, History, Back):
  25/25 on the local site and 25/25 on the public URL.
- Lesson: local tools share the API's 127.0.0.1 rate-limit bucket (10 photos a minute); the first headless run hit
  429. The QA script now paces itself and retries after a minute.
