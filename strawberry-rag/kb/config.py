"""Load config.yaml and resolve project paths."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = PROJECT_ROOT / "config.yaml"


@dataclass
class Config:
    data: dict
    root: Path

    def path(self, key: str) -> Path:
        return (self.root / self.data["paths"][key]).resolve()

    @property
    def crawl(self) -> dict:
        return self.data["crawl"]

    @property
    def chunking(self) -> dict:
        return self.data["chunking"]

    @property
    def embedding(self) -> dict:
        return self.data["embedding"]

    @property
    def pest_groups(self) -> dict:
        return self.data.get("pest_groups") or {}

    @property
    def scope(self) -> dict:
        """The 21-pest scope (config.yaml → scope); empty dict = no scope filtering."""
        return self.data.get("scope") or {}

    @property
    def collection_name(self) -> str:
        """One collection per embedding model so vectors never mix."""
        slug = re.sub(r"[^a-z0-9]+", "-", self.embedding["model"].lower()).strip("-")
        name = f"{self.data['vectordb']['collection_prefix']}__{slug}"
        return name[:63]


def load_config(path: str | os.PathLike | None = None) -> Config:
    path = Path(path or os.environ.get("KB_CONFIG", DEFAULT_CONFIG)).resolve()
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    # Allow swapping the embedding model without editing the file.
    if os.environ.get("KB_EMBEDDING_MODEL"):
        data["embedding"]["model"] = os.environ["KB_EMBEDDING_MODEL"]
    return Config(data=data, root=path.parent)
