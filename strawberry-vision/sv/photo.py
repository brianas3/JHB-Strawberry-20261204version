"""Photo decoding limits and the photo gate, shared by the live service (sv.predict), evaluation (sv.evaluate) and
the crop experiments, so the three can no longer drift apart.

Decoding (`decode`): photos reach the service from the public internet, so
* any decoding failure (not an image, truncated file, Pillow's DecompressionBombError, which is not an OSError)
  becomes PhotoError(UNREADABLE) or PhotoError(TOO_LARGE), never an unhandled exception;
* a JPEG above SHRINK_ABOVE pixels is decoded at a reduced scale (`draft`, 1/2…1/8, no full-size copy), then
  anything still above SHRINK_ABOVE is shrunk (`thumbnail`) before the RGB copies;
* a photo still above MAX_PIXELS after the draft (e.g. a huge PNG) is refused before its pixels are decoded.
Photos up to SHRINK_ABOVE pixels (every phone photo up to 16 MP, every training photo) decode exactly as before.

Gate (`gate_from_stats` / `photo_gate`): too small or very blurry → rejected; "soft" (between the hard blur limit and
the training-based blur threshold) → kept only if the model is confident and the photo is familiar (`outcome`).
"""
from __future__ import annotations

import io
import math

import numpy as np
from PIL import Image, ImageOps

MIN_SIDE = 128
MAX_PIXELS = 40_000_000          # decoded pixels; above → TOO_LARGE
SHRINK_ABOVE = 16_000_000        # above → decode/shrink to about DRAFT_SIDE on the long side
DRAFT_SIDE = 2048

UNREADABLE = "The file is not a readable image. Please send a JPEG or PNG photo."
TOO_LARGE = ("The photo is too large{size}. Please send a normal phone photo (at most 40 megapixels), "
             "or retake it at a lower resolution.")
BLURRY = "The photo looks blurry. Please take a new photo in good light, holding the camera steady."
TOO_SMALL = "The photo is too small ({w}×{h} px). Please take a closer, sharper photo."


class PhotoError(ValueError):
    """The bytes are not a usable photo; str(error) is the grower-facing reason."""


def decode(data: bytes) -> Image.Image:
    """Bytes → RGB image (EXIF orientation applied), within the pixel limits. Raises PhotoError."""
    size = ""
    try:
        im = Image.open(io.BytesIO(data))
        w, h = im.size
        size = f" ({w}×{h} px)"
        if w * h > SHRINK_ABOVE and im.format == "JPEG":
            k = DRAFT_SIDE / max(w, h)
            im.draft("RGB", (math.ceil(w * k), math.ceil(h * k)))     # largest DCT scale-down still ≥ the request
        if im.size[0] * im.size[1] > MAX_PIXELS:
            raise PhotoError(TOO_LARGE.format(size=size))
        im.load()
        if im.size[0] * im.size[1] > SHRINK_ABOVE:
            im.thumbnail((DRAFT_SIDE, DRAFT_SIDE), Image.Resampling.BICUBIC)
        return ImageOps.exif_transpose(im).convert("RGB")
    except PhotoError:
        raise
    except Image.DecompressionBombError as e:      # Pillow refuses it while reading the header
        raise PhotoError(TOO_LARGE.format(size=size)) from e
    except Exception as e:              # noqa: BLE001 — every other decoder failure means "not a readable image"
        raise PhotoError(UNREADABLE) from e


def blur_score(img: Image.Image, tiles: int = 3) -> float:
    """Sharpness: the highest variance of the Laplacian over a tiles×tiles grid of the grayscale image (max side 512).
    Lower = blurrier. The maximum, not the whole-image value: a macro photo of a small insect is sharp only where the
    insect is, and the whole-image score rejected 5.6% of valid spotted-wing drosophila photos (2026-10-24)."""
    gray = img.convert("L")
    s = 512 / max(gray.size)
    if s < 1:
        gray = gray.resize((round(gray.size[0] * s), round(gray.size[1] * s)), Image.Resampling.BILINEAR)
    g = np.asarray(gray, dtype=np.float32)
    lap = g[1:-1, :-2] + g[1:-1, 2:] + g[:-2, 1:-1] + g[2:, 1:-1] - 4 * g[1:-1, 1:-1]
    h, w = lap.shape
    return float(max(lap[i * h // tiles:(i + 1) * h // tiles, j * w // tiles:(j + 1) * w // tiles].var()
                     for i in range(tiles) for j in range(tiles)))


def gate_from_stats(size: tuple[int, int], blur: float | None, card: dict) -> tuple[str | None, bool]:
    """(rejection reason, soft) from the photo's size and blur score; `blur` is not needed for a too-small photo."""
    if min(size) < card["min_side"]:
        return TOO_SMALL.format(w=size[0], h=size[1]), False
    if blur < card.get("blur_hard_threshold", card["blur_threshold"]):
        return BLURRY, False
    return None, blur < card["blur_threshold"]


def photo_gate(img: Image.Image, card: dict) -> tuple[str | None, bool]:
    if min(img.size) < card["min_side"]:
        return gate_from_stats(img.size, None, card)
    return gate_from_stats(img.size, blur_score(img), card)


def outcome(reason: str | None, soft: bool, confidence: float, threshold: float, familiarity: float | None,
            knn_threshold: float | None) -> str:
    """What the live service answers: "rejected" (image_ok false), "abstained" (→ expert) or "accepted".
    abstain = confidence < τ or unfamiliar; a soft photo that would abstain is rejected as blurry."""
    if reason:
        return "rejected"
    abstain = confidence < threshold or (familiarity is not None and knn_threshold is not None
                                         and familiarity < knn_threshold)
    if abstain:
        return "rejected" if soft else "abstained"
    return "accepted"


def load_rgb_from(img: Image.Image, side: int = 288) -> Image.Image:
    """Same downscale as the training cache (data.load_rgb), applied to an in-memory image."""
    w, h = img.size
    s = side / min(w, h)
    if s < 1:
        img = img.resize((max(side, round(w * s)), max(side, round(h * s))), Image.Resampling.BICUBIC)
    return img


def model_input(img: Image.Image, side: int, tf) -> np.ndarray:
    """uint8 H×W×3 model input of an RGB photo: downscale to `side` on the short side, then the eval transform."""
    return np.array(tf(load_rgb_from(img, side)), dtype=np.uint8)
