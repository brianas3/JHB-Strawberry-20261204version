"""QR code for the app URL of the day (booth sign / slide).

    <venv>/bin/python scripts/booth_qr.py [URL] [--out demo_video/app_qr.svg]

URL defaults to run/public_url (the quick tunnel's address changes on every tunnel restart, so make the code on
the day). Writes an SVG (prints sharp at any size) and shows the code in the terminal. Needs the `qrcode` package
from a throwaway venv, not the app's dependencies:
    python3 -m venv /tmp/qr && /tmp/qr/bin/pip install qrcode && /tmp/qr/bin/python scripts/booth_qr.py
"""
from __future__ import annotations

import argparse
from pathlib import Path

import qrcode
import qrcode.image.svg

APP = Path(__file__).resolve().parent.parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?")
    ap.add_argument("--out", default=str(APP / "demo_video" / "app_qr.svg"))
    a = ap.parse_args()
    url = a.url or (APP / "run" / "public_url").read_text().strip()
    if not url.startswith("https://"):
        raise SystemExit(f"{url!r} is not an https URL (phones open the camera only over https)")
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(str(out))
    qr.print_ascii(invert=True)
    print(f"{url}\n→ {out}")


if __name__ == "__main__":
    main()
