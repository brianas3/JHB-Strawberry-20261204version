"""The live path: Predictor output contract, photo decoding limits, HTTP endpoint.

Offline (no network, no real data unless a test says so): `.venv/bin/python -m unittest discover -s tests -v`.
Generated images are for interface checks only, never training evidence.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, SCHEMA, noise_image
from PIL import Image


class InferenceContractTests(unittest.TestCase):
    """A randomly initialised baseline CNN in a temporary run dir: checks the output format only."""

    @classmethod
    def setUpClass(cls):
        import torch

        from sv import predict
        from sv.models import build
        cls.tmp = tempfile.TemporaryDirectory()
        run = Path(cls.tmp.name) / "dummy"
        run.mkdir()
        classes = ["strawberry_spider_mite", "strawberry_healthy", "strawberry_not_invertebrate"]
        torch.save(build("baseline", 3).state_dict(), run / "model.pt")
        (run / "model_card.json").write_text(json.dumps({
            "run": "dummy", "model": "baseline", "classes": classes, "image_size": 224, "temperature": 1.0,
            "threshold": 0.5, "blur_threshold": 5.0, "min_side": 128}))
        cls.old = predict.RUNS
        predict.RUNS = Path(cls.tmp.name)
        cls.p = predict.Predictor("dummy", device="cpu")
        cls.classes = classes

    @classmethod
    def tearDownClass(cls):
        from sv import predict
        predict.RUNS = cls.old
        cls.tmp.cleanup()

    def _check_contract(self, out):
        schema = json.loads(SCHEMA.read_text())
        for key in schema["required"]:
            self.assertIn(key, out)
        self.assertTrue(out["label"] is None or isinstance(out["label"], str))
        self.assertTrue(0.0 <= out["confidence"] <= 1.0)
        self.assertIsInstance(out["image_ok"], bool)

    def test_sharp_image_gets_a_label(self):
        out = self.p.predict_image(noise_image(3))
        self._check_contract(out)
        self.assertTrue(out["image_ok"])
        self.assertIn(out["label"], self.classes)
        self.assertEqual(len(out["top3"]), 3)

    def test_abstain_follows_threshold(self):
        old = self.p.card["threshold"]
        try:
            self.p.card["threshold"] = 1.01
            self.assertTrue(self.p.predict_image(noise_image(6))["abstain"])
            self.p.card["threshold"] = 0.0
            out = self.p.predict_image(noise_image(6))
            self.assertFalse(out["abstain"])
            self.assertEqual(out["target_type"], {"strawberry_healthy": "healthy_unverified",
                                                  "strawberry_not_invertebrate": "non_target"}.get(out["label"],
                                                                                                   "pest_observed"))
        finally:
            self.p.card["threshold"] = old

    def test_soft_photo_kept_only_when_confident(self):
        card = dict(self.p.card)
        try:
            self.p.card.update(blur_hard_threshold=0.0, blur_threshold=1e12)     # every photo counts as "soft"
            self.p.card["threshold"] = 0.0
            kept = self.p.predict_image(noise_image(7))
            self.assertTrue(kept["image_ok"])
            self.assertIn("quality_warning", kept)
            self.p.card["threshold"] = 1.01
            rejected = self.p.predict_image(noise_image(7))
            self.assertFalse(rejected["image_ok"])
            self.assertIsNone(rejected["label"])
        finally:
            self.p.card.clear()
            self.p.card.update(card)

    def test_blurry_small_and_unreadable_inputs_are_rejected(self):
        blurry = Image.new("RGB", (400, 300), (90, 140, 60))
        small = noise_image(4, (100, 80))
        for out in (self.p.predict_image(blurry), self.p.predict_image(small), self.p.predict_bytes(b"not an image")):
            self._check_contract(out)
            self.assertFalse(out["image_ok"])
            self.assertIsNone(out["label"])
            self.assertTrue(out["reason"])

    def test_http_endpoint_multipart(self):
        import io
        import threading
        import urllib.request
        from http.server import ThreadingHTTPServer

        from sv.serve import make_handler
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.p))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            buf = io.BytesIO()
            noise_image(5).save(buf, "JPEG")
            boundary = "testboundary"
            body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"a.jpg\"\r\n"
                    f"Content-Type: image/jpeg\r\n\r\n").encode() + buf.getvalue() + f"\r\n--{boundary}--\r\n".encode()
            req = urllib.request.Request(f"http://127.0.0.1:{server.server_port}/vision", data=body,
                                         headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
            out = json.loads(urllib.request.urlopen(req, timeout=30).read())
            self._check_contract(out)
            self.assertTrue(out["image_ok"])
        finally:
            server.shutdown()


class PhotoLimitTests(unittest.TestCase):
    """sv.photo.decode: every decoding failure becomes a grower-facing reason; big photos are shrunk while decoding."""

    def _bytes(self, img, fmt, **kw):
        import io
        buf = io.BytesIO()
        img.save(buf, fmt, **kw)
        return buf.getvalue()

    def test_truncated_bomb_and_oversized_files_raise_photo_errors(self):
        from sv import photo
        jpeg = self._bytes(noise_image(1, (640, 480)), "JPEG")
        bomb = self._bytes(Image.new("1", (20000, 10000)), "PNG")          # ~25 KB file, 200 MP image
        big_png = self._bytes(Image.new("1", (8000, 6000)), "PNG")          # 48 MP, not a JPEG: no draft
        self.assertLess(len(bomb), 100_000)
        cases = {"truncated": (jpeg[: len(jpeg) // 2], photo.UNREADABLE), "garbage": (b"\xff\xd8\xff" + b"0" * 50, photo.UNREADABLE),
                 "empty": (b"", photo.UNREADABLE), "bomb": (bomb, "too large"), "48 MP PNG": (big_png, "too large")}
        for name, (data, reason) in cases.items():
            with self.subTest(name):
                with self.assertRaises(photo.PhotoError) as cm:
                    photo.decode(data)
                self.assertIn(reason, str(cm.exception))

    def test_normal_photos_decode_exactly_as_before_and_large_jpegs_are_drafted(self):
        import io

        import numpy as np
        from PIL import ImageOps

        from sv import photo
        data = self._bytes(noise_image(2, (1600, 1200)), "JPEG", quality=90)
        with Image.open(io.BytesIO(data)) as im:
            before = ImageOps.exif_transpose(im).convert("RGB")
        self.assertTrue(np.array_equal(np.asarray(photo.decode(data)), np.asarray(before)))
        big = self._bytes(Image.new("RGB", (6000, 4000), (90, 140, 60)), "JPEG")          # 24 MP
        self.assertEqual(photo.decode(big).size, (3000, 2000))                               # DCT scale 1/2

    def test_predictor_answers_retake_for_unusable_files(self):
        from sv.predict import Predictor
        p = Predictor.__new__(Predictor)
        p.version, p.card = "x:y", {"threshold": 0.5}
        out = p.predict_bytes(self._bytes(Image.new("1", (20000, 10000)), "PNG"))
        self.assertFalse(out["image_ok"])
        self.assertIsNone(out["label"])
        self.assertIn("too large", out["reason"])
        for key in json.loads(SCHEMA.read_text())["required"]:
            self.assertIn(key, out)

    def test_live_service_does_not_import_experiment_code(self):
        import subprocess
        import sys
        code = ("import sys, sv.serve, sv.predict; "
                "print(sorted(m for m in sys.modules if m.startswith(('sv.experiments', 'sv.train'))))")
        out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(out.stdout.strip(), "[]")


class HttpErrorTests(unittest.TestCase):
    """sv.serve: every bad request gets a JSON 4xx/5xx answer; the service keeps serving."""

    class Stub:
        version, classes, card = "stub:0", ["a"], {"threshold": 0.5}

        def __init__(self, fail=False, delay=0.0):
            self.fail, self.delay = fail, delay

        def predict_bytes(self, data):
            import time
            time.sleep(self.delay)
            if self.fail:
                raise RuntimeError("model broke")
            return {"label": "a", "confidence": 0.9, "image_ok": True}

    def _server(self, predictor, **kw):
        import threading
        from http.server import ThreadingHTTPServer

        from sv.serve import make_handler
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(predictor, **kw))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server.server_port

    def _post(self, port, body=b"", headers=None):
        import http.client
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        c.putrequest("POST", "/vision")
        for k, v in (headers or {}).items():
            c.putheader(k, v)
        c.endheaders()
        if body:
            c.send(body)
        r = c.getresponse()
        out = r.status, json.loads(r.read() or b"{}")
        c.close()
        return out

    @staticmethod
    def _multipart(field="photo", data=b"jpegbytes"):
        body = (f"--b\r\nContent-Disposition: form-data; name=\"{field}\"; filename=\"a.jpg\"\r\n"
                f"Content-Type: image/jpeg\r\n\r\n").encode() + data + b"\r\n--b--\r\n"
        return body, {"Content-Type": "multipart/form-data; boundary=b", "Content-Length": str(len(body))}

    def test_bad_requests_get_4xx_json(self):
        port = self._server(self.Stub())
        body, h = self._multipart()
        self.assertEqual(self._post(port, body, h)[0], 200)
        cases = {
            "length not a number": (b"", {"Content-Length": "abc", "Content-Type": h["Content-Type"]}, 400),
            "no length": (b"", {"Content-Type": h["Content-Type"]}, 411),
            "over 15 MB": (b"", {"Content-Length": str(16 * 1024 * 1024), "Content-Type": h["Content-Type"]}, 413),
            "negative": (b"", {"Content-Length": "-5", "Content-Type": h["Content-Type"]}, 400),
            "not multipart": (b"x" * 10, {"Content-Length": "10", "Content-Type": "image/jpeg"}, 400),
            "no photo field": (*self._multipart(field="file"), 400),
        }
        for name, (b, hdr, code) in cases.items():
            with self.subTest(name):
                status, out = self._post(port, b, hdr)
                self.assertEqual(status, code)
                self.assertIn("error", out)
        self.assertEqual(self._post(port, body, h)[0], 200)                 # still serving

    def test_model_failure_is_500_and_overload_is_503(self):
        body, h = self._multipart()
        with self.assertLogs("sv", "ERROR"):
            status, out = self._post(self._server(self.Stub(fail=True)), body, h)
        self.assertEqual((status, out["error"]), (500, "the photo could not be analysed"))
        import threading
        port = self._server(self.Stub(delay=1.0), max_concurrent=1, busy_wait=0.1)
        first = threading.Thread(target=self._post, args=(port, body, h))
        first.start()
        import time
        time.sleep(0.3)
        self.assertEqual(self._post(port, body, h)[0], 503)
        first.join()


if __name__ == "__main__":
    os.chdir(ROOT)
    unittest.main()
