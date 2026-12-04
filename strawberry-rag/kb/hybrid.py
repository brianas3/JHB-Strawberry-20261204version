"""Hybrid retrieval: BM25 keyword search fused with dense search (reciprocal rank fusion).

Dense embeddings miss exact grower wording ("frothy", "honeydew"); BM25 catches it.
The BM25 index is built in memory from data/chunks/chunks.jsonl (a few hundred
chunks, so this takes milliseconds) and respects the same metadata filters.

The fused top ``rerank_pool`` hits are then re-ordered by a cross-encoder
(``advisor.reranker``), which reads query and chunk together. Chosen on the dev
queries and confirmed once on the held-out queries (2026-10-24): held-out hit@1
0.625 → 0.667, MRR 0.726 → 0.769, hit@5 unchanged. ``KB_RERANKER=none`` turns it off.
"""
from __future__ import annotations

import math
import os
import re
from collections import Counter
from functools import lru_cache

from .config import Config
from .store import Embedder, search

TOKEN = re.compile(r"[a-z0-9]+")
STOP = set("""a an and are as at be by can do does for from has have how i if in is it its my of on or
should so that the their them then there these they this to was what when where which who why will with
you your""".split())


def tokens(text: str) -> list[str]:
    out = []
    for t in TOKEN.findall(text.lower()):
        if t in STOP or len(t) < 2:
            continue
        # light stemming so "mites"/"mite" and "feeding"/"feed" meet
        if len(t) > 5 and t.endswith("ing"):
            t = t[:-3]
        elif len(t) > 3 and t.endswith("s") and not t.endswith("ss"):
            t = t[:-1]
        out.append(t)
    return out


class BM25:
    def __init__(self, docs: list[dict], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.k1, self.b = k1, b
        self.tf = [Counter(tokens(d["text"])) for d in docs]
        self.len = [sum(tf.values()) for tf in self.tf]
        self.avg = sum(self.len) / max(len(self.len), 1)
        df = Counter(t for tf in self.tf for t in tf)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def top(self, query: str, k: int, keep=lambda meta: True) -> list[tuple[int, float]]:
        q = tokens(query)
        scored = []
        for i, tf in enumerate(self.tf):
            if not keep(self.docs[i]["metadata"]):
                continue
            s = 0.0
            for t in q:
                if t in tf:
                    f = tf[t]
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
            if s > 0:
                scored.append((i, s))
        return sorted(scored, key=lambda x: -x[1])[:k]


@lru_cache(maxsize=4)
def _index(chunks_path: str, mtime: float) -> BM25:
    import json
    from pathlib import Path
    docs = [json.loads(l) for l in Path(chunks_path).read_text(encoding="utf-8").splitlines() if l.strip()]
    return BM25(docs)


def get_index(cfg: Config) -> BM25:
    p = cfg.path("chunks_file")
    return _index(str(p), p.stat().st_mtime)


def _matches(meta: dict, where: dict | None) -> bool:
    if not where:
        return True
    if "$and" in where:
        return all(_matches(meta, w) for w in where["$and"])
    return all(meta.get(k) == v for k, v in where.items())


@lru_cache(maxsize=2)
def _cross_encoder(name: str):
    from sentence_transformers import CrossEncoder
    return CrossEncoder(name, device="cpu")


def reranker_name(cfg: Config) -> str | None:
    name = os.environ.get("KB_RERANKER", (cfg.data.get("advisor") or {}).get("reranker") or "")
    return None if name.lower() in ("", "none", "off") else name


def rerank(cfg: Config, query: str, hits: list[dict]) -> list[dict]:
    """Re-order hits by cross-encoder relevance; adds ``rerank`` (the raw model score)."""
    name = reranker_name(cfg)
    if not name or len(hits) < 2:
        return hits
    scores = _cross_encoder(name).predict([(query, h["text"]) for h in hits])
    scored = [{**h, "rerank": round(float(s), 4)} for h, s in zip(hits, scores)]
    return sorted(scored, key=lambda h: -h["rerank"])


def hybrid_search(cfg: Config, query: str, k: int = 5, where: dict | None = None,
                  embedder: Embedder | None = None, pool: int = 30, rrf_k: int = 60,
                  sparse_weight: float | None = None) -> list[dict]:
    """Same result shape as store.search. ``score`` stays the dense cosine similarity
    (None for keyword-only hits) so callers' similarity gates keep their meaning."""
    if sparse_weight is None:
        sparse_weight = float((cfg.data.get("advisor") or {}).get("bm25_weight", 1.0))
    dense = search(cfg, query, k=pool, where=where, embedder=embedder)
    idx = get_index(cfg)
    sparse = idx.top(query, pool, keep=lambda m: _matches(m, where))
    fused: dict[str, dict] = {}
    for rank, h in enumerate(dense):
        fused[h["id"]] = {**h, "rrf": 1 / (rrf_k + rank + 1)}
    for rank, (i, s) in enumerate(sparse):
        d = idx.docs[i]
        entry = fused.setdefault(d["chunk_id"], {"id": d["chunk_id"], "score": None, "text": d["text"],
                                                 "metadata": d["metadata"], "rrf": 0.0})
        entry["rrf"] += sparse_weight / (rrf_k + rank + 1)
        entry["bm25"] = round(s, 3)
    ranked = sorted(fused.values(), key=lambda h: -h["rrf"])
    pool_size = int((cfg.data.get("advisor") or {}).get("rerank_pool", 20))
    ranked = rerank(cfg, query, ranked[:max(k, pool_size)])[:k]
    return [{**h, "rank": r + 1} for r, h in enumerate(ranked)]


# ------------------------------------------------------------------ named-pest routing
# A question that names a pest exactly as a UC IPM page title does ("wireworms", "corn earworm") always gets
# that pest's passages in its context. Found 2026-10-24 (e2e E7): the reranker put cutworm and corn-earworm
# passages above the wireworm page for "How do I control wireworms in strawberries?", so the LLM saw no
# wireworm text. Names come only from the page titles in the index, never from eval queries.
GENERIC = {"mite", "bug", "beetle", "moth", "worm", "fly", "insect", "pest", "plant", "garden"}


@lru_cache(maxsize=4)
def _lexicon(chunks_path: str, mtime: float) -> tuple[tuple[frozenset, str], ...]:
    import json
    from pathlib import Path
    names = set()
    for line in Path(chunks_path).read_text(encoding="utf-8").splitlines():
        m = json.loads(line)["metadata"] if line.strip() else None
        if m and m["pest_group"] not in ("general", "multiple"):
            names.add((m["pest_group"], m["pest_name"]))
    phrases, heads = set(), {}
    for group, name in names:
        for part in re.split(r"\band\b|\bor\b|[()]", name.lower()):
            toks = [t for t in tokens(part) if t != "strawberry"]
            if toks:
                phrases.add((frozenset(toks), group))
                heads.setdefault(toks[-1], set()).add(group)
    # a phrase's last word alone ("symphylans", "drosophila") when it names exactly one group and isn't generic
    phrases |= {(frozenset([h]), next(iter(g))) for h, g in heads.items() if len(g) == 1 and h not in GENERIC}
    return tuple(sorted(phrases, key=lambda p: (p[1], sorted(p[0]))))


def named_pest_groups(cfg: Config, text: str) -> list[str]:
    """Pest groups whose page-title name appears in the text (all words of the name, any order)."""
    p = cfg.path("chunks_file")
    words = set(tokens(text))
    return sorted({g for toks, g in _lexicon(str(p), p.stat().st_mtime) if toks <= words})


def route_enabled(cfg: Config) -> bool:
    env = os.environ.get("KB_ROUTE_NAMED_PESTS")
    if env is not None:
        return env.lower() in ("1", "true", "yes", "on")
    return bool((cfg.data.get("advisor") or {}).get("route_named_pests", False))


def routed_search(cfg: Config, query: str, k: int = 5, where: dict | None = None,
                  embedder: Embedder | None = None) -> list[dict]:
    """hybrid_search, but when routing is on and the query names pests, their best passages come first
    (up to 4 in total, split between the named pests), followed by the unfiltered results."""
    pool = hybrid_search(cfg, query, k=k, where=where, embedder=embedder)
    groups = named_pest_groups(cfg, query) if not where and route_enabled(cfg) else []
    if not groups:
        return pool
    per_group = max(1, 4 // len(groups))
    first = [h for g in groups for h in hybrid_search(cfg, query, k=per_group, where={"pest_group": g},
                                                      embedder=embedder)]
    seen, out = set(), []
    for h in first + pool:
        if h["id"] not in seen:
            seen.add(h["id"])
            out.append(h)
    return [{**h, "rank": r + 1} for r, h in enumerate(out[:k])]
