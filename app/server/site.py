"""End-product site: serves the Flutter web build at / and forwards only the API paths the app uses.

    python3 -I server/site.py [--port 8040] [--api http://127.0.0.1:8010] [--web build/web]

Python standard library only. Forwarded: GET /health, GET /demo/*, POST /app-api/analyze. Everything else is a
static file of the build, or index.html for unknown paths (the app's own routes). The test page, /ask, /docs, /mcp
and the other API endpoints are not reachable through this site. The client IP (Cloudflare's cf-connecting-ip, or
the socket address) is passed on, so the API's per-IP rate limit still applies per phone. Every forwarded request
also carries X-Proxy-Secret (KB_PROXY_SECRET, parsed from app/.env; the same value is in strawberry-rag/.env), so
the API can tell requests that came through this site; it is never logged or sent back to the browser.

Every build is served under its own path, /b/<build id>/, by rewriting index.html's <base href>: Flutter's asset
files keep the same names across builds (the tree-shaken icon font, FontManifest.json), so a browser that cached
them would mix an old icon font into a new app (blank icons). Under a per-build path they can be cached forever.

Static files that compress well (JavaScript, wasm, fonts, JSON) are sent gzipped when the browser accepts it
(compressed once per file version, kept in memory): a cold load is 3.4 MB instead of 9.4 MB when no proxy
compresses (the Cloudflare tunnel already gzips, so the public URL does not change).
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import mimetypes
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAX_BODY = 11_000_000  # the API refuses photos over 10 MB; leave room for the multipart envelope
FORWARD_HEADERS = ("content-type", "accept", "accept-language", "user-agent")  # never x-api-key
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("text/javascript", ".mjs")
COMPRESSIBLE = {".js", ".mjs", ".wasm", ".json", ".ttf", ".otf", ".css", ".svg", ".txt"}
_gz_cache: dict[Path, tuple[int, int, bytes]] = {}  # file → (mtime_ns, size, gzipped bytes)
_gz_lock = threading.Lock()


def gzipped(f: Path) -> bytes:
    """The file gzipped, compressed once per version of the file (a new build replaces the entry)."""
    st = f.stat()
    with _gz_lock:
        hit = _gz_cache.get(f)
    if hit and hit[:2] == (st.st_mtime_ns, st.st_size):
        return hit[2]
    data = gzip.compress(f.read_bytes(), 6, mtime=0)
    with _gz_lock:
        _gz_cache[f] = (st.st_mtime_ns, st.st_size, data)
    return data


def read_env_value(path: Path, key: str) -> str:
    """KEY=value lines of a .env file (comments and blanks skipped; optional quotes). Never logs the value."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip().removeprefix("export ").strip() == key:
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            return v
    return ""


class Site(BaseHTTPRequestHandler):
    api: str = "http://127.0.0.1:8010"
    proxy_secret: str = ""  # KB_PROXY_SECRET from app/.env: sent to the API only, never to the browser
    web: Path = Path("build/web")
    server_version = "strawberry-app"
    sys_version = ""

    def log_message(self, fmt, *args):  # one line per request, no query strings
        print(f'{self.client_ip()} "{self.command} {self.path.split("?")[0]}" {args[1] if len(args) > 1 else ""}', flush=True)

    def client_ip(self) -> str:
        return self.headers.get("cf-connecting-ip") or self.client_address[0]

    # --- forwarding
    def forward(self, body: bytes | None = None) -> None:
        headers = {k: v for k in FORWARD_HEADERS if (v := self.headers.get(k))}
        headers["cf-connecting-ip"] = self.client_ip()
        if self.proxy_secret:
            headers["X-Proxy-Secret"] = self.proxy_secret
        req = urllib.request.Request(self.api + self.path, data=body, headers=headers, method=self.command)
        try:
            with urllib.request.urlopen(req, timeout=150) as r:
                self.reply(r.status, r.read(), r.headers.get("content-type", "application/json"))
        except urllib.error.HTTPError as e:
            self.reply(e.code, e.read(), e.headers.get("content-type", "application/json"))
        except (urllib.error.URLError, TimeoutError):
            self.reply(502, b'{"detail": "The advisor service is not reachable. Try again in a minute."}', "application/json")

    def reply(self, status: int, data: bytes, ctype: str, cache: str = "no-store", gz: bool | None = None) -> None:
        """gz: None = not compressible; False/True = compressible, sent plain/gzipped (adds Vary for caches)."""
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        if gz is not None:
            self.send_header("Vary", "Accept-Encoding")
        if gz:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    # --- static files
    def build_id(self) -> str:
        st = (self.web / "main.dart.js").stat()
        return hashlib.sha1(f"{st.st_mtime_ns}-{st.st_size}".encode()).hexdigest()[:10]

    def static(self) -> None:
        path = self.path.split("?")[0].split("#")[0]
        current = self.build_id()
        versioned = False
        if path.startswith("/b/"):  # /b/<build id>/<file>
            _, _, bid, *rest = path.split("/", 3)
            versioned = bid == current
            path = "/" + (rest[0] if rest else "")
        rel = path.lstrip("/") or "index.html"
        f = (self.web / rel).resolve()
        if not f.is_relative_to(self.web) or not f.is_file():
            # Unknown path: the app shell (but a missing asset stays a 404).
            if "." in rel.rsplit("/", 1)[-1]:
                return self.reply(404, b"Not found", "text/plain")
            f = self.web / "index.html"
        if f.name == "index.html":
            html = f.read_text(encoding="utf-8").replace('<base href="/">', f'<base href="/b/{current}/">', 1)
            return self.reply(200, html.encode(), "text/html; charset=utf-8", "no-cache")
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        cache = "public, max-age=31536000, immutable" if versioned else "no-cache"
        if f.suffix not in COMPRESSIBLE:
            return self.reply(200, f.read_bytes(), ctype, cache)
        gz = "gzip" in self.headers.get("accept-encoding", "")
        self.reply(200, gzipped(f) if gz else f.read_bytes(), ctype, cache, gz)

    # --- routes
    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/health" or path.startswith("/demo/"):
            return self.forward()
        self.static()

    do_HEAD = do_GET

    def do_POST(self):
        if self.path.split("?")[0] != "/app-api/analyze":
            return self.reply(404, b'{"detail": "Not found"}', "application/json")
        n = int(self.headers.get("content-length") or 0)
        if n > MAX_BODY:
            return self.reply(413, b'{"detail": "Photo is larger than 10 MB."}', "application/json")
        self.forward(self.rfile.read(n))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8040)
    ap.add_argument("--api", default="http://127.0.0.1:8010")
    ap.add_argument("--web", default=str(Path(__file__).resolve().parent.parent / "build" / "web"))
    a = ap.parse_args()
    Site.api = a.api.rstrip("/")
    Site.web = Path(a.web).resolve()
    if not (Site.web / "index.html").is_file():
        raise SystemExit(f"{Site.web} has no index.html: run scripts/build_web.sh first")
    Site.proxy_secret = read_env_value(ENV_FILE, "KB_PROXY_SECRET")
    if not Site.proxy_secret:
        print(f"warning: KB_PROXY_SECRET not set in {ENV_FILE}; forwarding without X-Proxy-Secret", flush=True)
    print(f"app site on http://127.0.0.1:{a.port} (web {Site.web}, api {Site.api}, proxy secret "
          f"{'set' if Site.proxy_secret else 'missing'})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.port), Site).serve_forever()


if __name__ == "__main__":
    main()
