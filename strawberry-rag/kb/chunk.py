"""Chunk stage: cleaned documents → retrieval-friendly chunks (data/chunks/chunks.jsonl).

Strategy
* Never cross a section boundary: every chunk belongs to one heading path and
  one information category (identification, damage, monitoring, ...).
* Pack whole blocks (paragraphs, lists, treatment entries, table rows) up to
  ``target_words``; split oversized blocks at sentence/line boundaries, never
  exceeding ``max_words``. Prose splits carry a short sentence overlap.
* Each chunk's embedded text starts with a context header (pest, source,
  section) so a chunk is understandable on its own.
* Identical chunk bodies found in several documents (e.g. the shared pesticide
  footnotes on every PMG page) are stored once and list all source URLs.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import OrderedDict

from .config import Config
from .crawl import now_iso

SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\"“])")
PROSE = {"paragraph", "sentence"}
# Treatment-table intros/footnotes repeat verbatim across PMG pages; keeping them
# in chunks of their own lets cross-document dedup store them once. Each pesticide
# treatment entry is also its own chunk, so a citation always points at exactly one
# product and its rate/timing can't be mixed up with a neighbouring entry's.
STANDALONE = {"table_note", "treatment"}


def words(text: str) -> int:
    return len(text.split())


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def sha(text: str, n: int | None = None) -> str:
    h = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return h[:n] if n else h


def block_units(block: dict, max_words: int) -> list[tuple[str, str]]:
    """Break a block into (kind, text) units no larger than max_words where possible."""
    kind, text = block["type"], block["text"]
    if kind == "table":
        return [("row", r) for r in block.get("rows", [])] or [("row", text)]
    if words(text) <= max_words:
        return [(kind, text)]
    if kind == "paragraph":
        parts = [("sentence", s) for s in SENTENCE_SPLIT.split(text)]
    else:  # lists, treatments, notes: split by line
        parts = [(kind, line) for line in text.split("\n") if line.strip()]
    out = []
    for k, t in parts:  # last resort: hard-split runaway sentences by words
        ws = t.split()
        for i in range(0, len(ws), max_words):
            out.append((k, " ".join(ws[i:i + max_words])))
    return out


def tail_overlap(text: str, overlap_words: int) -> str:
    sents = SENTENCE_SPLIT.split(text)
    picked: list[str] = []
    for s in reversed(sents):
        if words(" ".join(picked + [s])) > overlap_words:
            break
        picked.insert(0, s)
    return " ".join(picked)


def split_section(blocks: list[dict], cfg: dict) -> list[str]:
    target, max_w = cfg["target_words"], cfg["max_words"]
    min_w, overlap = cfg["min_words"], cfg["overlap_words"]
    chunks: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    cur_w = 0
    for block in blocks:
        if block["type"] in STANDALONE:
            if cur:
                chunks.append(cur)
            chunks.extend([[(block["type"], t)] for _, t in block_units(block, max_w)])
            cur, cur_w = [], 0
            continue
        caption = block.get("caption", "") if block["type"] == "table" else ""
        units = block_units(block, max_w - words(caption) - overlap)
        if caption:
            # Keep the table caption with the first rows; repeat it if rows spill over.
            units[0] = (units[0][0], f"{caption}\n{units[0][1]}")
        for i, (kind, text) in enumerate(units):
            w = words(text)
            fits = cur_w + w <= target or (cur_w + w <= max_w and cur_w < target * 0.6)
            if cur and not fits:
                chunks.append(cur)
                # Trailing prose of the finished chunk (consecutive sentence/paragraph units).
                tail_units = []
                for k, t in reversed(cur):
                    if k not in PROSE:
                        break
                    tail_units.insert(0, t)
                prose_tail = " ".join(tail_units)
                cur, cur_w = [], 0
                if overlap and kind in PROSE and prose_tail:
                    ov = tail_overlap(prose_tail, overlap)
                    if ov and ov != prose_tail:  # never repeat a whole chunk
                        cur, cur_w = [("overlap", ov)], words(ov)
                if caption and i > 0:
                    text = f"{caption} (continued)\n{text}"
                    w = words(text)
            cur.append((kind, text))
            cur_w += w
    if cur:
        chunks.append(cur)

    bodies = [join_units(c) for c in chunks]
    # Fold a tiny trailing piece into its predecessor (standalone notes stay alone).
    standalone = [all(k in STANDALONE for k, _ in c) for c in chunks]
    if (len(bodies) > 1 and not standalone[-1] and not standalone[-2] and words(bodies[-1]) < min_w
            and words(bodies[-2]) + words(bodies[-1]) <= max_w + min_w):
        tail = bodies.pop()
        bodies[-1] += "\n\n" + tail
    return bodies


def join_units(units: list[tuple[str, str]]) -> str:
    out = ""
    prev = None
    for kind, text in units:
        if not out:
            out = text
        elif kind in ("sentence", "row") and prev in ("sentence", "overlap", "row"):
            out += (" " if kind == "sentence" else "\n") + text
        else:
            out += "\n\n" + text
        prev = kind
    return out


def header(doc: dict, path: list[str]) -> str:
    name = doc["pest_name"]
    if doc.get("scientific_name"):
        name += f" ({doc['scientific_name']})"
    return f"{name} — {doc['source_name']}\nSection: {' > '.join(path) or 'Summary'}"


def in_scope(cfg: Config, docs: list[dict]) -> tuple[list[dict], dict]:
    """Drop documents of excluded pest groups and excluded sections (config.yaml → scope).

    Returns the kept documents (sections filtered, input untouched) and what was left out."""
    scope = cfg.scope
    excluded_groups = set(scope.get("exclude_pest_groups") or [])
    section_rules = {k: [p.lower() for p in v] for k, v in (scope.get("exclude_sections") or {}).items()}
    kept, dropped_docs, dropped_sections = [], [], {}
    for doc in docs:
        if doc["pest_group"] in excluded_groups:
            dropped_docs.append(doc["doc_id"])
            continue
        rules = section_rules.get(doc["doc_id"])
        if rules:
            secs = [s for s in doc["sections"]
                    if not any(p in " > ".join(s["heading_path"]).lower() for p in rules)]
            dropped_sections[doc["doc_id"]] = len(doc["sections"]) - len(secs)
            doc = {**doc, "sections": secs}
        kept.append(doc)
    return kept, {"excluded_docs": sorted(dropped_docs), "excluded_sections": dropped_sections}


def build_chunks(cfg: Config, docs: list[dict]) -> list[dict]:
    ccfg = cfg.chunking
    docs, _ = in_scope(cfg, docs)
    # Primary-tier documents first so shared text is attributed to them.
    docs = sorted((d for d in docs if not d.get("duplicate_of")),
                  key=lambda d: (d["source_tier"] != "primary", d["doc_id"]))
    by_body: "OrderedDict[str, dict]" = OrderedDict()
    for doc in docs:
        for sec_i, sec in enumerate(doc["sections"]):
            path = sec["heading_path"]
            for part_i, body in enumerate(split_section(sec["blocks"], ccfg)):
                key = sha(norm(body))
                if body.startswith("Treatment option"):
                    # The same product entry for two pests is two recommendations: keep one per pest
                    # so pest_group filters still find it.
                    key = sha(f"{doc['pest_group']}|{norm(body)}")
                if key in by_body:
                    by_body[key]["also"].append((doc, path))
                    continue
                by_body[key] = {"doc": doc, "path": path, "category": sec["category"], "body": body,
                                "section_index": sec_i, "part": part_i, "body_hash": key, "also": []}

    chunks = []
    for item in by_body.values():
        doc, path, body = item["doc"], item["path"], item["body"]
        others = [o for o, _ in item["also"] if o["doc_id"] != doc["doc_id"]]
        groups = sorted({doc["pest_group"], *(o["pest_group"] for o in others)})
        shared = len(groups) > 1
        if shared:
            titles = sorted({doc["pest_name"], *(o["pest_name"] for o in others)})
            head = (f"Shared text from {len(titles)} UC IPM pages ({', '.join(titles)}) — {doc['source_name']}\n"
                    f"Section: {' > '.join(path) or 'Summary'}")
        else:
            head = header(doc, path)
        section_path = " > ".join(path)
        chunk_id = sha(f"{doc['doc_id']}|{section_path}|{item['body_hash']}", 24)
        also_urls = list(dict.fromkeys(o["url"] for o in others))
        meta = {
            "doc_id": doc["doc_id"],
            "source_url": doc["url"],
            "source_title": doc["title"],
            "source_name": doc["source_name"],
            "source_tier": doc["source_tier"],
            "source_domain": doc["source_domain"],
            "publisher": doc["publisher"],
            "publication": doc.get("publication") or "",
            "crop": doc["crop"],
            "pest_name": "Multiple pests" if shared else doc["pest_name"],
            "pest_group": "multiple" if shared else doc["pest_group"],
            "pest_groups": ",".join(groups),
            "scientific_name": "" if shared else (doc.get("scientific_name") or ""),
            "strawberry_specific": bool(doc["strawberry_specific"]),
            "mentions_strawberry": "strawberr" in body.lower(),
            "category": item["category"],
            "section_path": section_path,
            "section_index": item["section_index"],
            "chunk_index": item["part"],
            "n_words": words(body),
            "updated": (doc.get("dates") or {}).get("updated") or "",
            "fetched_at": doc.get("fetched_at") or "",
            "content_hash": item["body_hash"],
            "doc_content_hash": doc["content_sha256"],
            "also_found_in": " ".join(also_urls),
            "n_sources": 1 + len(also_urls),
        }
        chunks.append({"chunk_id": chunk_id, "text": f"{head}\n\n{body}", "body": body, "metadata": meta})
    return chunks


def chunk(cfg: Config, docs: list[dict]) -> dict:
    chunks = build_chunks(cfg, docs)
    path = cfg.path("chunks_file")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    sizes = sorted(c["metadata"]["n_words"] for c in chunks)
    by_cat: dict[str, int] = {}
    for c in chunks:
        by_cat[c["metadata"]["category"]] = by_cat.get(c["metadata"]["category"], 0) + 1
    stats = {
        "chunks": len(chunks),
        "documents": len({c["metadata"]["doc_id"] for c in chunks}),
        "shared_chunks": sum(1 for c in chunks if c["metadata"]["n_sources"] > 1),
        "words_min_median_max": [sizes[0], sizes[len(sizes) // 2], sizes[-1]] if sizes else [],
        "by_category": dict(sorted(by_cat.items(), key=lambda kv: -kv[1])),
        **in_scope(cfg, docs)[1],
        "written_at": now_iso(),
    }
    (path.parent / "chunk_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return stats


def load_chunks(cfg: Config) -> list[dict]:
    with open(cfg.path("chunks_file"), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
