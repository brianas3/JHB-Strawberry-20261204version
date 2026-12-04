"""Embedding + ChromaDB storage with incremental sync.

Chunk IDs are derived from (doc_id, section, body hash), so re-running the
pipeline on unchanged sources produces the same IDs: nothing is re-embedded,
stale chunks from changed pages are deleted, and new chunks are added.
"""
from __future__ import annotations

import json
import logging
from functools import cached_property

import chromadb

from .chunk import sha
from .config import Config
from .crawl import now_iso

log = logging.getLogger(__name__)


class Embedder:
    def __init__(self, cfg: Config):
        e = cfg.embedding
        self.model_name = e["model"]
        self.query_instruction = e.get("query_instruction") or ""
        self.batch_size = int(e.get("batch_size", 32))
        self.device = e.get("device")

    @cached_property
    def model(self):
        from sentence_transformers import SentenceTransformer

        log.info("loading embedding model %s", self.model_name)
        return SentenceTransformer(self.model_name, device=self.device)

    @property
    def dim(self) -> int:
        return self.model.get_sentence_embedding_dimension()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vecs = self.model.encode(texts, batch_size=self.batch_size, normalize_embeddings=True,
                                 show_progress_bar=len(texts) > 64)
        return vecs.tolist()

    def embed_query(self, query: str) -> list[float]:
        return self.model.encode([self.query_instruction + query], normalize_embeddings=True)[0].tolist()


def get_client(cfg: Config) -> chromadb.ClientAPI:
    path = cfg.path("vectordb_dir")
    path.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(path))


def get_collection(cfg: Config, create: bool = True):
    client = get_client(cfg)
    name = cfg.collection_name
    if not create:
        return client.get_collection(name, embedding_function=None)
    return client.get_or_create_collection(
        name,
        embedding_function=None,  # we always pass our own vectors
        configuration={"hnsw": {"space": "cosine"}},
        metadata={"embedding_model": cfg.embedding["model"],
                  "query_instruction": cfg.embedding.get("query_instruction") or "",
                  "crop": "strawberry", "domain": "invertebrate pests",
                  "created_at": now_iso()},
    )


def _chroma_meta(chunk: dict, text_hash: str, ingested_at: str, model: str) -> dict:
    meta = {k: v for k, v in chunk["metadata"].items() if v is not None}
    return meta | {"chunk_id": chunk["chunk_id"], "text_hash": text_hash,
                   "ingested_at": ingested_at, "embedding_model": model}


def sync(cfg: Config, chunks: list[dict], dry_run: bool = False) -> dict:
    """Make the collection match ``chunks`` exactly, embedding only what changed."""
    col = get_collection(cfg)
    model = cfg.embedding["model"]
    existing = col.get(include=["metadatas"])
    have = {i: m for i, m in zip(existing["ids"], existing["metadatas"])}
    want = {c["chunk_id"]: c for c in chunks}

    to_embed, meta_only = [], []
    for cid, c in want.items():
        text_hash = sha(c["text"], 32)
        old = have.get(cid)
        if old is None or old.get("text_hash") != text_hash:
            to_embed.append((c, text_hash, (old or {}).get("ingested_at")))
            continue
        new_meta = _chroma_meta(c, text_hash, old.get("ingested_at", ""), model)
        if any(old.get(k) != v for k, v in new_meta.items()):
            meta_only.append((cid, new_meta))
    stale = [i for i in have if i not in want]

    plan = {"collection": col.name, "existing": len(have), "target": len(want),
            "embed_new_or_changed": len(to_embed), "metadata_updates": len(meta_only),
            "delete_stale": len(stale), "unchanged": len(want) - len(to_embed) - len(meta_only)}
    if dry_run:
        return plan

    if stale:
        col.delete(ids=stale)
    if to_embed:
        now = now_iso()
        embedder = Embedder(cfg)
        batch = 128
        for i in range(0, len(to_embed), batch):
            part = to_embed[i:i + batch]
            vecs = embedder.embed_documents([c["text"] for c, _, _ in part])
            col.upsert(ids=[c["chunk_id"] for c, _, _ in part],
                       embeddings=vecs,
                       documents=[c["text"] for c, _, _ in part],
                       metadatas=[_chroma_meta(c, h, ing or now, model) for c, h, ing in part])
    for i in range(0, len(meta_only), 256):
        part = meta_only[i:i + 256]
        col.update(ids=[cid for cid, _ in part], metadatas=[m for _, m in part])
    plan["count_after"] = col.count()
    return plan


def search(cfg: Config, query: str, k: int = 5, where: dict | None = None,
           embedder: Embedder | None = None) -> list[dict]:
    col = get_collection(cfg, create=False)
    embedder = embedder or Embedder(cfg)
    res = col.query(query_embeddings=[embedder.embed_query(query)], n_results=k, where=where or None,
                    include=["documents", "metadatas", "distances"])
    return [{"rank": r + 1, "id": i, "score": round(1 - d, 4), "text": doc, "metadata": m}
            for r, (i, doc, m, d) in enumerate(zip(res["ids"][0], res["documents"][0],
                                                   res["metadatas"][0], res["distances"][0]))]


def export(cfg: Config) -> dict:
    """Dump the collection (text, metadata, vectors) to portable files."""
    import numpy as np

    col = get_collection(cfg, create=False)
    data = col.get(include=["documents", "metadatas", "embeddings"])
    out = cfg.path("export_dir") / col.name
    out.mkdir(parents=True, exist_ok=True)
    order = sorted(range(len(data["ids"])), key=lambda i: data["ids"][i])
    with open(out / "chunks.jsonl", "w", encoding="utf-8") as f:
        for row, i in enumerate(order):
            f.write(json.dumps({"row": row, "id": data["ids"][i], "text": data["documents"][i],
                                "metadata": data["metadatas"][i]}, ensure_ascii=False) + "\n")
    vecs = np.asarray([data["embeddings"][i] for i in order], dtype="float32")
    np.save(out / "embeddings.npy", vecs)
    info = {"collection": col.name, "collection_metadata": col.metadata, "count": len(order),
            "dim": int(vecs.shape[1]) if len(order) else 0, "exported_at": now_iso(),
            "files": {"chunks": "chunks.jsonl", "embeddings": "embeddings.npy (row i ↔ chunks.jsonl row i)"}}
    (out / "export_info.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    return info | {"path": str(out)}
