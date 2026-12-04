# Booth runbook (demo day 14 Dec, TODO E8)

The hall Wi-Fi and the quick-tunnel URLs are unreliable, and the lab server can restart without warning (it did on
5 Nov). There are three ways to show the app. Use them in this order and switch as soon as one fails:

| # | What | Needs | Shows |
|---|---|---|---|
| 1 | **Live app**: the public URL on a phone (QR code on the table) | the lab server up, internet on the phone | everything, including the visitor's own photo |
| 2 | **Offline replay** on the laptop (`scripts/serve_replay.sh`) | the laptop only, no network | the 11 sample photos with real recorded answers; History. Not the camera or uploads |
| 3 | **Backup video** `demo_video/booth_demo.mp4` (≈50 s, loop it) | any video player | Scan → spider-mite example → IPM steps, sources, risk row → Share → History |

## The day before

1. **Is everything up?** On the server, from the repo root: `scripts/status.sh` (one table: weather, vision,
   RAG, app; local `/health`, pids, watchdogs, public URLs). Something down: `scripts/ensure_all.sh` (restarts
   only what is down). After a server reboot: `scripts/start_all.sh`.
2. **The URL of the day** is in `app/run/public_url` (the API's own test URL is in `strawberry-rag/run/public_url`;
   the booth uses only the app's). A quick-tunnel URL changes whenever its tunnel restarts, so read it again on the
   morning of the demo.
3. **Open it on a phone over mobile data**, not over Wi-Fi: scan the spider-mite example, then take one photo with
   the camera. This proves the tunnel, the API and the camera (HTTPS) all work.
4. **QR code** for that URL (SVG, prints sharp at any size):
   ```bash
   python3 -m venv /tmp/qr && /tmp/qr/bin/pip install qrcode        # throwaway, not an app dependency
   /tmp/qr/bin/python app/scripts/booth_qr.py                       # reads app/run/public_url → app/demo_video/app_qr.svg
   ```
   Make it again whenever the URL changes. A printed QR code from the day before can be stale.
5. **Refresh the offline replay** if the answers changed since it was recorded. The date and county are on its
   home screen and in `replay_data/manifest.json`:
   ```bash
   cd app && python3 scripts/record_replay.py      # 11 photos via the live site, ~1.5 min (rate limit: 7 s apart)
   scripts/build_replay.sh                         # tests the replay paths, builds build/web_replay
   ```
6. **Copy to the booth laptop** (it needs only Python 3 and Chrome): `app/build/web_replay/` (≈42 MB) and
   `app/scripts/serve_replay.sh`, or just the folder plus the one-liner in fallback 2; also
   `app/demo_video/booth_demo.mp4`, `booth_demo_poster.png` and the QR SVG. Put the video on a phone too.
7. **Phone hotspot**: test that the booth laptop and a second phone open the live URL through the presenter's
   phone hotspot. The hall Wi-Fi is plan B for the network, not plan A.
8. Charge the laptop and phones; bring a power strip and a USB cable for the hotspot phone.

## On the day

### 1. Live URL (first choice)

Visitors scan the QR code, or the presenter's phone shows it. If the page does not load:
- **Phone network:** switch to the hotspot / mobile data and try again.
- **Server or tunnel:** someone with SSH access runs `scripts/status.sh`, then `scripts/ensure_all.sh` on the
  server. **A restarted tunnel has a new URL**: read `app/run/public_url` again and make a new QR code
  (`booth_qr.py`). Until then, go to fallback 2.

### 2. Offline replay on the laptop (no network at all)

```bash
app/scripts/serve_replay.sh                 # http://127.0.0.1:8045/ (next free port if taken); Ctrl+C stops it
# or, with only the copied folder:  python3 -m http.server 8045 --bind 127.0.0.1 --directory web_replay
```

- Open the URL in Chrome. Wide screens show the same 480 px phone column; for a phone look, use DevTools → device
  toolbar. Do not open `index.html` as a file: it must be served.
- The home screen says *"Offline demo: sample photos only"* and when and where the answers were recorded. Use
  **Try an example / See all 11**. A photo from the camera or an upload shows "Offline demo: sample photos only".
  It sends nothing anywhere (checked: zero `/app-api` requests, no request outside the laptop).
- History works as usual (in the browser's storage). Clear it between visitors if you like.
- To show it on a phone with no internet: put the phone on the laptop's own hotspot, run
  `app/scripts/serve_replay.sh 8045 0.0.0.0`, and open `http://<laptop IP>:8045/`. It is plain HTTP, which is fine
  here because the replay does not use the camera.

### 3. Video (last resort)

`app/demo_video/booth_demo.mp4`: H.264, 25 fps, phone-shaped (390×844), about 50 s. Play it full-screen on a loop;
`booth_demo_poster.png` is its still image. Re-record it from the live site with
`.overnight/qa/app-booth/record_video.py`, or any screen recorder, if the screens change.

## Say these out loud (honest limits)

- **It is an AI photo guess, not a diagnosis.** The app says "AI photo guess, not confirmed" and "Check in the
  field first". When it is not sure, it refuses ("Ask an expert", "Take a new photo") instead of guessing. It
  knows 21 strawberry invertebrate pests only; "no supported pest found" never means the plant is healthy.
- **Talk to a PCA before you spray.** Every step cites its UC IPM source. Chemical control comes last ("Last
  resort"), and dose details come from UC IPM tables that may be dated: always follow the product label.
- **JH Biotech products are pending JH's review.** The app shows "Pending JH review" and recommends no product yet.
- **Weather risk = how suitable the weather is for the pest, not whether the pest is in your field.** It is a
  team draft of rules from UC IPM pages, pending agronomist review. Some pests have no weather rule (loopers say
  "No weather rule for this pest").
- **The offline replay shows answers recorded earlier**, not live ones. It says so on its home screen.
- A student capstone prototype (NCCU × JH Biotech), English only, history only on the phone.

## Files

| Path | What |
|---|---|
| `scripts/record_replay.py` | records the 11 samples' real `/app-api/analyze` answers from the live site → `replay_data/` |
| `replay_data/` | recorded answers (`responses/<slug>.json`), sample photos and `demo.json`, `manifest.json` (date, county, site) |
| `scripts/build_replay.sh` | `flutter test --dart-define=REPLAY=true test_replay` + replay build → `build/web_replay` (the live `build/web` is untouched) |
| `scripts/serve_replay.sh` | serves the replay build (127.0.0.1:8045 by default) |
| `scripts/booth_qr.py` | QR code of the URL of the day (needs `qrcode` from a throwaway venv) |
| `demo_video/` | backup video + poster (git-ignored; regenerate per event) |
