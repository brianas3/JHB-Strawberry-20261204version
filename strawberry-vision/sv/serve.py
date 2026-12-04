"""Minimal HTTP endpoint for the RAG block's `integration.vision_url` (standard library only).

    python -m sv serve --port 8030
    POST /vision   multipart/form-data, field "photo"  → vision_response JSON
    GET  /health                                       → model version, classes, threshold

It binds to 127.0.0.1 by default: the RAG API on the same server calls it (photos come from the public internet
through it). It runs on CPU unless SV_DEVICE says otherwise: the production BioCLIP 2 model takes about 0.5 s per
photo there, so it doesn't need to hold memory on the shared GPUs.

Answers:
* 200 + vision_response for every photo, including unusable ones (unreadable, truncated, decompression bomb, too
  many pixels, too small, blurry: `image_ok` false and a "retake" `reason`; limits in sv.photo);
* 400 bad request (bad Content-Length, not multipart, no "photo" field), 411 no length, 413 body over MAX_BYTES;
* 503 when MAX_CONCURRENT photos are already being analysed for longer than BUSY_WAIT seconds;
* 500 with a JSON error if the model itself fails (the handler never dies without an answer).
Each connection has a TIMEOUT-second socket timeout, so a client that stops sending cannot hold a thread.
"""
from __future__ import annotations

import json
import os
import threading
from email.parser import BytesParser
from email.policy import default as default_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .common import log
from .predict import Predictor

MAX_BYTES = 15 * 1024 * 1024
MAX_CONCURRENT = 2          # photos decoded + analysed at the same time (memory: a 16 MP photo ≈ 50 MB per copy)
BUSY_WAIT = 30.0            # seconds a request waits for a free slot before 503
TIMEOUT = 30                # socket timeout per connection, seconds


def parse_multipart(content_type: str, body: bytes) -> dict[str, bytes]:
    msg = BytesParser(policy=default_policy).parsebytes(
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode() + body)
    out = {}
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if name:
            out[name] = part.get_payload(decode=True) or b""
    return out


def make_handler(predictor: Predictor, max_concurrent: int = MAX_CONCURRENT, busy_wait: float = BUSY_WAIT):
    slots = threading.BoundedSemaphore(max_concurrent)

    class Handler(BaseHTTPRequestHandler):
        timeout = TIMEOUT

        def _json(self, code: int, obj: dict):
            data = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path.rstrip("/") == "/health":
                return self._json(200, {"ok": True, "model_version": predictor.version,
                                        "classes": predictor.classes, "threshold": predictor.card["threshold"]})
            self._json(404, {"error": "not found"})

        def do_POST(self):
            if self.path.rstrip("/") != "/vision":
                return self._json(404, {"error": "not found"})
            raw = self.headers.get("Content-Length")
            if raw is None:
                return self._json(411, {"error": "Content-Length is required; send one photo up to 15 MB"})
            try:
                length = int(raw)
            except ValueError:
                return self._json(400, {"error": "Content-Length is not a number"})
            if length <= 0 or length > MAX_BYTES:
                return self._json(413 if length > MAX_BYTES else 400, {"error": "send one photo up to 15 MB"})
            ctype = self.headers.get("Content-Type", "")
            if not ctype.lower().startswith("multipart/form-data"):
                return self._json(400, {"error": "send multipart/form-data with the field 'photo'"})
            body = self.rfile.read(length)
            if len(body) < length:
                return self._json(400, {"error": "the request body is shorter than its Content-Length"})
            try:
                parts = parse_multipart(ctype, body)
            except Exception:                                       # noqa: BLE001 — any malformed multipart
                return self._json(400, {"error": "malformed multipart body"})
            if "photo" not in parts:
                return self._json(400, {"error": "multipart field 'photo' is required"})
            if not slots.acquire(timeout=busy_wait):
                return self._json(503, {"error": "busy, please try again in a moment"})
            try:
                out = predictor.predict_bytes(parts["photo"])
            except Exception:                                       # noqa: BLE001 — answer, log, keep serving
                log.exception("prediction failed")
                return self._json(500, {"error": "the photo could not be analysed"})
            finally:
                slots.release()
            self._json(200, out)

        def log_message(self, fmt, *args):
            log.info("%s %s", self.address_string(), fmt % args)

    return Handler


def serve(host: str = "127.0.0.1", port: int = 8030, run: str | None = None) -> None:
    """run=None serves runs/production; another run name serves that run (e.g. for an end-to-end comparison)."""
    predictor = Predictor(run, device=os.environ.get("SV_DEVICE", "cpu"))
    log.info("serving %s on http://%s:%d/vision", predictor.version, host, port)
    server = ThreadingHTTPServer((host, port), make_handler(predictor))
    server.daemon_threads = True
    server.serve_forever()
