"""Contact sheets for visual review: a numbered grid of images per label.

    python -m sv contact-sheet strawberry_aphids --context

Writes data/review/<label>[_context]_<page>.jpg and a matching .csv (index → image_id). A
reviewer marks bad images (wrong pest, no pest visible, not a photo, duplicate…) in
data/review/exclusions.csv (`image_id,reason,reviewer`); `python -m sv manifest` then drops them.
"""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageOps

from .common import DATA, MANIFEST, ROOT, read_csv, write_csv

TILE = 200
COLS = 8


def contact_sheet(label: str, n: int = 48, context: bool = False, offset: int = 0) -> dict:
    rows = [r for r in read_csv(MANIFEST) if r["label"] == label
            and (not context or r["taxon_tier"] == "context")]
    rows = sorted(rows, key=lambda r: r["image_id"])[offset:offset + n]
    out_dir = DATA / "review"
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"{label}{'_context' if context else ''}_{offset // max(n, 1)}"
    sheet = Image.new("RGB", (COLS * TILE, ((len(rows) + COLS - 1) // COLS) * TILE), "white")
    draw = ImageDraw.Draw(sheet)
    for i, r in enumerate(rows):
        with Image.open(ROOT / r["path"]) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((TILE - 4, TILE - 18))
        x, y = (i % COLS) * TILE, (i // COLS) * TILE
        sheet.paste(im, (x + 2, y + 16))
        draw.rectangle([x, y, x + 34, y + 14], fill="black")
        draw.text((x + 3, y + 1), str(i), fill="yellow")
    sheet.save(out_dir / f"{name}.jpg", quality=85)
    write_csv(out_dir / f"{name}.csv", [{"index": i, "image_id": r["image_id"], "taxon": r["taxon"],
                                          "url": r["url"]} for i, r in enumerate(rows)],
              ["index", "image_id", "taxon", "url"])
    return {"sheet": str((out_dir / f"{name}.jpg").relative_to(ROOT)), "images": len(rows)}
