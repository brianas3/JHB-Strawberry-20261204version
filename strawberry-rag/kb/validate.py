"""End-to-end checks behind `python -m kb verify`; writes reports/validation.json."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from collections import Counter

from .chunk import in_scope, load_chunks
from .clean import load_clean_docs
from .config import Config
from .crawl import RawStore, canonical_url, now_iso, section_links
from .store import get_collection, sync


def verify(cfg: Config) -> dict:
    checks: list[dict] = []

    def check(name: str, ok: bool, detail=None):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    # 1. Discovery: every link in the in-scope seed sections was fetched.
    store = RawStore(cfg.path("raw_dir"))
    expected, missing = 0, []
    for seed in cfg.crawl["seeds"]:
        url = canonical_url(seed["url"])
        if url not in store.manifest:
            missing.append(url)
            continue
        links = section_links(store.read_html(url), url, seed["sections"])
        expected += len(links)
        missing += [u for u, _ in links if store.manifest.get(u, {}).get("status") != "ok"]
    check("seed-section links all fetched", not missing, {"expected": expected, "missing": missing})

    # 2. Raw and clean data exist for every fetched document.
    docs_ok = [e for e in store.manifest.values() if e.get("role") == "document" and e.get("status") == "ok"]
    no_raw = [e["doc_id"] for e in docs_ok if not store.html_path(e["doc_id"]).exists()]
    check("raw HTML saved", not no_raw, {"documents": len(docs_ok), "missing": no_raw})
    docs = load_clean_docs(cfg)
    no_clean = sorted({e["doc_id"] for e in docs_ok} - {d["doc_id"] for d in docs})
    check("cleaned JSON saved", not no_clean, {"documents": len(docs), "missing": no_clean})
    empty = [d["doc_id"] for d in docs if not d["sections"]]
    check("no empty cleaned documents", not empty, empty)

    # 3. Chunks carry useful text and traceable metadata.
    chunks = load_chunks(cfg)
    known_urls = set(store.manifest)
    required = ["doc_id", "source_url", "source_title", "source_name", "pest_name", "pest_group",
                "category", "crop", "content_hash", "fetched_at"]
    bad_meta = [c["chunk_id"] for c in chunks if any(c["metadata"].get(f) in (None, "") for f in required)]
    check("chunks have required metadata", not bad_meta, {"chunks": len(chunks), "bad": bad_meta[:10]})
    untraceable = [c["chunk_id"] for c in chunks
                   if c["metadata"]["source_url"] not in known_urls
                   or any(u not in known_urls for u in c["metadata"]["also_found_in"].split())]
    check("chunk source URLs trace to fetched pages", not untraceable, untraceable[:10])
    limit = cfg.chunking["max_words"] + cfg.chunking["min_words"]
    oversized = [c["chunk_id"] for c in chunks if c["metadata"]["n_words"] > limit]
    check(f"chunk bodies ≤ {limit} words", not oversized, oversized[:10])
    dup_bodies = [h for h, n in Counter(c["metadata"]["content_hash"] for c in chunks).items() if n > 1]
    check("no duplicate chunk bodies", not dup_bodies, dup_bodies[:10])
    pests_in_chunks = {c["metadata"]["doc_id"] for c in chunks}
    excluded = set(in_scope(cfg, docs)[1]["excluded_docs"])        # out of scope on purpose (config scope)
    no_chunks = sorted({d["doc_id"] for d in docs if not d.get("duplicate_of")} - pests_in_chunks - excluded)
    check("every in-scope document produced chunks", not no_chunks, no_chunks)
    leaked = sorted(pests_in_chunks & excluded)
    check("no chunks from excluded pest groups", not leaked, leaked)

    # 4. Vector store matches the chunk file exactly.
    col = get_collection(cfg, create=False)
    stored = col.get(include=["metadatas", "embeddings"])
    ids = set(stored["ids"])
    check("collection ids == chunk ids", ids == {c["chunk_id"] for c in chunks},
          {"collection": len(ids), "chunks": len(chunks)})
    dims = {len(e) for e in stored["embeddings"]}
    norms = [math.sqrt(sum(x * x for x in e)) for e in stored["embeddings"][:50]]
    check("embeddings present and normalised", len(dims) == 1 and all(abs(n - 1) < 1e-3 for n in norms),
          {"dims": sorted(dims), "sample_norm_range": [round(min(norms), 4), round(max(norms), 4)]})

    # 5. Re-ingestion is a no-op (no duplicates, nothing re-embedded).
    plan = sync(cfg, chunks, dry_run=True)
    check("re-ingest plan is a no-op",
          plan["embed_new_or_changed"] == 0 and plan["delete_stale"] == 0 and plan["metadata_updates"] == 0, plan)

    # 6. Persistence: a fresh process opens the on-disk store and sees the same data.
    code = ("import chromadb,sys; c=chromadb.PersistentClient(path=sys.argv[1]); "
            "col=c.get_collection(sys.argv[2]); print(col.count())")
    out = subprocess.run([sys.executable, "-c", code, str(cfg.path("vectordb_dir")), col.name],
                         capture_output=True, text=True, timeout=120)
    count = int(out.stdout.strip().splitlines()[-1]) if out.returncode == 0 else None
    check("persisted collection readable from a new process", count == len(chunks),
          {"count": count, "stderr": out.stderr[-300:] if out.returncode else ""})

    report = {"verified_at": now_iso(), "all_ok": all(c["ok"] for c in checks),
              "passed": sum(c["ok"] for c in checks), "total": len(checks), "checks": checks}
    out_dir = cfg.path("reports_dir")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "validation.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return {k: report[k] for k in ("verified_at", "all_ok", "passed", "total")} | {
        "failed": [c for c in checks if not c["ok"]]}
