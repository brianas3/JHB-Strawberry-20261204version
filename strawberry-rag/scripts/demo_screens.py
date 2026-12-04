"""Screenshot backup of every demo step: the test page in headless Chrome, one click per sample photo/question.

    CHROME=/path/to/chrome-headless-shell [LD_LIBRARY_PATH=…] .venv/bin/python scripts/demo_screens.py \
        [--url http://127.0.0.1:8010/] [--only spider-mite,lygus] [--width 1440]

Drives Chrome over the DevTools protocol (websocket-client, already in the venv). The API key is read from .env
(KEY=value lines, never printed) and put in the page's localStorage, as a user would under Settings.
Writes reports/demo_screens_<date>/NN_<slug>.png plus index.md with the status each step ended in.
The API allows 10 guarded requests per minute, so steps are spaced 7 s apart.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import websocket

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = [("q-wireworms", "How do I control wireworms in strawberries?"),
             ("q-gray-mold", "How do I treat gray mold?")]


def api_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("KB_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    return ""


class Page:
    def __init__(self, ws_url: str):
        self.ws = websocket.create_connection(ws_url, timeout=120)
        self.n = 0

    def call(self, method: str, **params):
        self.n += 1
        self.ws.send(json.dumps({"id": self.n, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def js(self, expr: str):
        r = self.call("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        return r.get("result", {}).get("value")

    def wait(self, expr: str, timeout: float = 150) -> bool:
        end = time.time() + timeout
        while time.time() < end:
            if self.js(expr):
                return True
            time.sleep(0.5)
        return False

    def shot(self, path: Path, width: int) -> None:
        h = int(self.js("document.documentElement.scrollHeight") or 1000)
        self.call("Emulation.setDeviceMetricsOverride", width=width, height=h, deviceScaleFactor=1, mobile=width < 600)
        time.sleep(0.4)
        data = self.call("Page.captureScreenshot", format="png")["data"]
        path.write_bytes(base64.b64decode(data))
        self.call("Emulation.setDeviceMetricsOverride", width=width, height=1000, deviceScaleFactor=1, mobile=width < 600)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8010/")
    ap.add_argument("--only", help="comma-separated slugs (sample photos or q-…)")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--out", help="default reports/demo_screens_<date>")
    args = ap.parse_args()
    chrome = os.environ.get("CHROME")
    if not chrome:
        raise SystemExit("set CHROME to a chrome or chrome-headless-shell binary")
    out = Path(args.out) if args.out else ROOT / "reports" / f"demo_screens_{datetime.now():%Y-%m-%d}"
    if out.exists() and not args.out:
        out = ROOT / "reports" / f"demo_screens_{datetime.now():%Y-%m-%d_%H%M%S}"
    out.mkdir(parents=True)

    with socket.socket() as s:  # a free port, not a fixed one another Chrome may hold
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    profile = tempfile.mkdtemp(prefix="demo_screens_")
    proc = subprocess.Popen([chrome, "--headless", "--no-sandbox", "--disable-gpu", f"--remote-debugging-port={port}",
                             f"--user-data-dir={profile}", "--hide-scrollbars", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list"))
                if tabs:
                    break
            except OSError:
                pass
            time.sleep(0.2)
        page = Page(next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"])
        page.call("Page.enable")
        page.call("Runtime.enable")
        page.call("Emulation.setDeviceMetricsOverride", width=args.width, height=1000, deviceScaleFactor=1,
                  mobile=args.width < 600)
        page.call("Page.navigate", url=args.url)
        page.wait("document.readyState === 'complete'", 30)
        page.js(f"localStorage.setItem('kb_key', {json.dumps(api_key())}); true")
        page.call("Page.navigate", url=args.url)
        page.wait("document.readyState === 'complete' && document.querySelectorAll('.sample').length > 0", 30)
        page.wait("document.fonts.status === 'loaded'", 10)
        page.shot(out / "00_start.png", args.width)

        samples = [s for s in page.js("[...document.querySelectorAll('.sample')].map(b => b.dataset.slug)")]
        steps = [("photo", s, None) for s in samples] + [("ask", slug, q) for slug, q in QUESTIONS]
        if args.only:
            keep = set(args.only.split(","))
            steps = [s for s in steps if s[1] in keep]
        rows = []
        for i, (mode, slug, question) in enumerate(steps, 1):
            if i > 1:
                time.sleep(7)
            page.js("document.getElementById('out').dataset.done = ''; true")
            page.js("new MutationObserver((m, o) => { document.getElementById('out').dataset.done = '1'; o.disconnect(); })"
                    ".observe(document.getElementById('out'), {childList: true}); true")
            if mode == "photo":
                page.js("document.getElementById('t-photo').click(); "
                        f"document.querySelector('.sample[data-slug={json.dumps(slug)}]').click(); true")
            else:
                page.js("document.getElementById('t-ask').click(); "
                        f"document.getElementById('q').value = {json.dumps(question)}; document.getElementById('go').click(); true")
            ok = page.wait("document.getElementById('out').dataset.done === '1' && !document.getElementById('go').disabled")
            time.sleep(1.2)  # path animation
            page.js("window.scrollTo(0, 0); true")
            verdict = page.js("(document.querySelector('#out .verdict, #out .empty b') || {}).textContent || ''")
            name = f"{i:02d}_{slug}.png"
            page.shot(out / name, args.width)
            rows.append((name, mode, slug, verdict if ok else "TIMEOUT"))
            print(f"{name}: {rows[-1][3]}", flush=True)
        (out / "index.md").write_text(
            "# Demo screenshots\n\n" + f"Taken {datetime.now():%Y-%m-%d %H:%M} from `{args.url}` at {args.width} px.\n\n"
            "| File | Input | Sample | Shown verdict |\n|---|---|---|---|\n"
            + "".join(f"| {n} | {m} | {s} | {v} |\n" for n, m, s, v in rows), encoding="utf-8")
        print(f"→ {out}")
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        shutil.rmtree(profile, ignore_errors=True)  # the profile's localStorage holds the API key
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
