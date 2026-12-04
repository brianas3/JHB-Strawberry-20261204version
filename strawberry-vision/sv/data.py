"""Images and labels for training/evaluation, read from data/manifest.csv.

Images are resized once (short side CACHE_SIDE) into data/cache/ so each epoch decodes
small JPEGs instead of full-size photos.

/dev/shm on this server is only 64 MB, and PyTorch moves tensors from DataLoader workers
through shared memory. So workers return uint8 numpy batches (sent through a pipe), and
`to_device` converts and normalises them on the GPU.

A run's *recipe* (config.json / model_card.json, defaults = the original pipeline) decides:
- `image_size`;
- `resize`: "crop" = resize the short side and centre-crop at evaluation; "pad" = pad to a square with the mean
  colour, keeping the whole photo, then resize;
- `crop_scale_min`: the smallest RandomResizedCrop area in training;
- `photo_size`: "large" reads data/raw/inat_large/<id>.jpg (1024 px) when it exists, else the collected photo;
- `test_size`: input size at evaluation and inference (None = image_size). A larger test size than the training
  crops often helps ("FixRes"); a derived run (`sv derive RUN --test-size N`) evaluates it as its own candidate.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps
from torchvision import transforms

from .common import DATA, ROOT

CACHE_SIDE = 288
CACHE = DATA / "cache" / f"s{CACHE_SIDE}"
MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
DEFAULT_RECIPE = {"resize": "crop", "crop_scale_min": 0.35, "photo_size": "medium", "test_size": None}


def recipe_of(conf: dict) -> dict:
    """The data recipe of a run/model card; runs from before 2026-10-24 get the original defaults."""
    r = DEFAULT_RECIPE | {k: conf[k] for k in DEFAULT_RECIPE if k in conf} | {"image_size": conf["image_size"]}
    return r | {"test_size": r["test_size"] or r["image_size"]}


def source_path(row: dict, photo_size: str = "medium") -> Path:
    if photo_size != "medium" and row.get("source") == "inaturalist":
        alt = DATA / "raw" / f"inat_{photo_size}" / Path(row["path"]).name
        if alt.exists() and alt.stat().st_size > 0:
            return alt
    return ROOT / row["path"]


def load_rgb(path: Path, side: int = CACHE_SIDE) -> Image.Image:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        s = side / min(w, h)
        if s < 1:
            im = im.resize((max(side, round(w * s)), max(side, round(h * s))), Image.Resampling.BICUBIC)
        return im.copy()


def cached(row: dict, side: int = CACHE_SIDE, photo_size: str = "medium") -> Image.Image:
    cache = CACHE if (side, photo_size) == (CACHE_SIDE, "medium") else DATA / "cache" / f"s{side}_{photo_size}"
    dest = cache / f"{row['image_id']}.jpg"
    if dest.exists():
        try:
            with Image.open(dest) as im:
                return im.convert("RGB")
        except OSError:
            pass
    im = load_rgb(source_path(row, photo_size), side)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(f".{os.getpid()}.tmp")
    im.save(tmp, "JPEG", quality=92)
    tmp.replace(dest)
    return im


def pad_square(im: Image.Image) -> Image.Image:
    w, h = im.size
    if w == h:
        return im
    s = max(w, h)
    out = Image.new("RGB", (s, s), tuple(round(255 * m) for m in MEAN))
    out.paste(im, ((s - w) // 2, (s - h) // 2))
    return out


def train_transform(size: int, resize: str = "crop", crop_scale_min: float = 0.35):
    """PIL → PIL augmentation; conversion and normalisation happen in `to_device`."""
    pre = [transforms.Lambda(pad_square)] if resize == "pad" else []
    return transforms.Compose(pre + [
        transforms.RandomResizedCrop(size, scale=(crop_scale_min, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.TrivialAugmentWide(),
    ])


def eval_transform(size: int, resize: str = "crop"):
    if resize == "pad":
        return transforms.Compose([transforms.Lambda(pad_square), transforms.Resize((size, size))])
    return transforms.Compose([transforms.Resize(size), transforms.CenterCrop(size)])


def collate_numpy(batch):
    images, labels = zip(*batch)
    return np.stack(images), np.asarray(labels, dtype=np.int64)


def to_device(images: np.ndarray, device: torch.device, norm=None) -> torch.Tensor:
    """uint8 NHWC numpy batch → normalised float NCHW tensor on the device (channels_last).
    norm = (mean, std) of the model's pretraining (model.norm); ImageNet by default."""
    mean_, std_ = norm or (MEAN, STD)
    x = torch.from_numpy(images).to(device, non_blocking=True).permute(0, 3, 1, 2).float().div_(255)
    mean = torch.tensor(mean_, device=device).view(1, 3, 1, 1)
    std = torch.tensor(std_, device=device).view(1, 3, 1, 1)
    return ((x - mean) / std).contiguous(memory_format=torch.channels_last)


class ManifestDataset(torch.utils.data.Dataset):
    """`from_original=True` decodes the original file exactly as inference does (sv.predict). Evaluation uses
    it: the cache's JPEG re-encoding flipped a few borderline predictions (10 of 200 checked, 2026-10-24).
    Training keeps the faster cache; its random augmentation dwarfs that difference."""

    def __init__(self, rows: list[dict], classes: list[str], transform, from_original: bool = False,
                 side: int = CACHE_SIDE, photo_size: str = "medium", aux: dict | None = None):
        """aux = {name: (row → index)} adds auxiliary targets; the label is then [main, aux1, …] (-100 = unknown)."""
        self.rows = rows
        self.index = {c: i for i, c in enumerate(classes)}
        self.transform = transform
        self.from_original = from_original
        self.side, self.photo_size, self.aux = side, photo_size, aux or {}

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        r = self.rows[i]
        img = (load_rgb(source_path(r, self.photo_size), self.side) if self.from_original
               else cached(r, self.side, self.photo_size))
        y = self.index[r["label"]]
        if self.aux:
            y = np.array([y] + [f(r) for f in self.aux.values()], dtype=np.int64)
        return np.asarray(self.transform(img), dtype=np.uint8), y
