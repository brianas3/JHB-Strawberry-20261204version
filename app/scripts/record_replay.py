"""Record the offline booth demo: the sample photos and their real /app-api/analyze answers, from the live site.

    python3 scripts/record_replay.py [--site http://127.0.0.1:8040] [--county Ventura] [--out replay_data]

Standard library only. Writes replay_data/demo/demo.json + the photos (as served by /demo), one answer per sample
in replay_data/responses/<slug>.json (the response body exactly as the API sent it) and manifest.json (when, which
county, which site, each sample's status). scripts/build_replay.sh copies them next to the replay build.
The API allows 10 photos a minute per IP, so the script waits 7 s between photos and retries a 429 after 65 s.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path


def get(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()


def analyze(site: str, photo: bytes, filename: str, county: str) -> dict:
    boundary = uuid.uuid4().hex
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="county"\r\n\r\n{county}\r\n'
            f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="{filename}"\r\n'
            f'Content-Type: image/jpeg\r\n\r\n').encode() + photo + f'\r\n--{boundary}--\r\n'.encode()
    req = urllib.request.Request(f"{site}/app-api/analyze", data=body, method="POST",
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    for _ in range(4):
        try:
            with urllib.request.urlopen(req, timeout=150) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            print("  429 (rate limit), waiting 65 s", flush=True)
            time.sleep(65)
    raise SystemExit("still rate-limited after 4 tries")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="http://127.0.0.1:8040")
    ap.add_argument("--county", default="Ventura")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "replay_data"))
    a = ap.parse_args()
    site, out = a.site.rstrip("/"), Path(a.out)
    (out / "demo").mkdir(parents=True, exist_ok=True)
    (out / "responses").mkdir(parents=True, exist_ok=True)
    demo_raw = get(f"{site}/demo/demo.json")
    demo = json.loads(demo_raw)
    (out / "demo" / "demo.json").write_bytes(demo_raw)
    rows = []
    for i, s in enumerate(demo["photos"]):
        if i:
            time.sleep(7)
        photo = get(f"{site}/{s['file']}")
        (out / s["file"]).parent.mkdir(parents=True, exist_ok=True)
        (out / s["file"]).write_bytes(photo)
        r = analyze(site, photo, f"{s['slug']}.jpg", a.county)
        (out / "responses" / f"{s['slug']}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
        rows.append({"slug": s["slug"], "expect": s.get("expect"), "status": r.get("status"),
                     "request_id": r.get("request_id"), "received_at": r.get("received_at"),
                     "risk_status": (r.get("risk") or {}).get("risk_status") or (r.get("risk") or {}).get("status")})
        print(f"{s['slug']:16} {r.get('status')}", flush=True)
    manifest = {"recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "county": a.county,
                "site": site, "samples": rows}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"recorded {len(rows)} samples into {out}")


if __name__ == "__main__":
    main()
