"""Clean stage: raw HTML → data/clean/docs/<doc_id>.json (+ .md for reading).

Adds provenance (URL, source, tier, retrieval time, raw hash) to each parsed
page, computes a content hash over the cleaned text, and flags documents whose
cleaned content is identical to another document's (kept once, with aliases).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from .config import Config
from .crawl import RawStore, now_iso
from .parse import parse_page

PUBLISHER = "University of California Statewide Integrated Pest Management Program (UC IPM)"
CROP = "strawberry"


def content_hash(doc: dict) -> str:
    """Hash of the knowledge text only (not timestamps or page chrome)."""
    payload = [[s["heading_path"], [b["text"] for b in s["blocks"]]] for s in doc["sections"]]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False).encode()).hexdigest()


def to_markdown(doc: dict) -> str:
    lines = [f"# {doc['title']}", ""]
    for key in ("source_name", "url", "pest_group", "scientific_name", "publication", "fetched_at"):
        if doc.get(key):
            lines.append(f"- **{key}**: {doc[key]}")
    if doc["dates"]:
        lines.append(f"- **dates**: {json.dumps(doc['dates'])}")
    if doc["authors"]:
        lines.append(f"- **authors**: {'; '.join(doc['authors'])}")
    lines.append("")
    for sec in doc["sections"]:
        depth = max(len(sec["heading_path"]), 1)
        title = sec["heading_path"][-1] if sec["heading_path"] else "(untitled)"
        lines += [f"{'#' * (depth + 1)} {title}  `[{sec['category']}]`", ""]
        for b in sec["blocks"]:
            lines += [b["text"], ""]
    if doc["references"]:
        lines += ["## References (not embedded)", ""] + [f"- {r}" for r in doc["references"]] + [""]
    return "\n".join(lines)


def clean(cfg: Config) -> dict:
    store = RawStore(cfg.path("raw_dir"))
    out_dir = cfg.path("clean_dir")
    docs_dir = out_dir / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    docs: list[dict] = []
    for url, entry in sorted(store.manifest.items(), key=lambda kv: kv[1]["doc_id"]):
        if entry.get("role") != "document" or entry.get("status") != "ok":
            continue
        html = store.html_path(entry["doc_id"]).read_text(encoding="utf-8")
        parsed = parse_page(html, entry.get("final_url") or url)
        doc_id = entry["doc_id"]
        doc = {
            "doc_id": doc_id,
            "url": url,
            "final_url": entry.get("final_url", url),
            "source_domain": urlsplit(url).netloc,
            "source_name": entry["source_name"],
            "source_tier": entry["tier"],
            "publisher": PUBLISHER,
            "seed": entry["seed"],
            "discovered_from": entry.get("discovered_from"),
            "link_text": entry.get("link_text"),
            "currently_linked": entry.get("currently_linked", True),
            "crop": CROP,
            "pest_name": parsed["title"] or entry.get("link_text"),
            "pest_group": entry.get("pest_group") or cfg.pest_groups.get(doc_id)
                          or doc_id.split("__", 1)[1].replace("-", "_"),
            # PMG pages are written for strawberry growers; Pest Notes cover many
            # host plants unless the page itself is about a strawberry pest.
            "strawberry_specific": entry["seed"] == "pmg" or "strawberry" in parsed["title"].lower(),
            "fetched_at": entry.get("fetched_at"),
            "raw_path": f"{cfg.data['paths']['raw_dir']}/{entry.get('raw_path', '')}",
            "raw_sha256": entry.get("sha256"),
            **parsed,
        }
        doc["content_sha256"] = content_hash(doc)
        docs.append(doc)

    # Document-level dedup: identical cleaned content under different URLs.
    first_by_hash: dict[str, dict] = {}
    for doc in docs:
        first = first_by_hash.setdefault(doc["content_sha256"], doc)
        doc["duplicate_of"] = first["doc_id"] if first is not doc else None
        if first is not doc:
            first.setdefault("alias_urls", []).append(doc["url"])

    changed, unchanged = [], []
    for doc in docs:
        path = docs_dir / f"{doc['doc_id']}.json"
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
        if old and old.get("content_sha256") == doc["content_sha256"]:
            doc["cleaned_at"] = old.get("cleaned_at")
            unchanged.append(doc["doc_id"])
        else:
            doc["cleaned_at"] = now_iso()
            if old:
                doc["previous_content_sha256"] = old.get("content_sha256")
            changed.append(doc["doc_id"])
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
        (docs_dir / f"{doc['doc_id']}.md").write_text(to_markdown(doc), encoding="utf-8")

    # Remove cleaned files for documents no longer in the raw manifest.
    live = {d["doc_id"] for d in docs}
    removed = []
    for p in docs_dir.glob("*.json"):
        if p.stem not in live:
            removed.append(p.stem)
            p.unlink()
            p.with_suffix(".md").unlink(missing_ok=True)

    catalog = [{k: d.get(k) for k in ("doc_id", "url", "title", "pest_name", "pest_group", "source_name",
                                       "source_tier", "strawberry_specific", "scientific_name", "dates",
                                       "publication", "fetched_at", "content_sha256", "duplicate_of")}
               | {"n_sections": len(d["sections"]), "n_treatments": len(d["treatments"]),
                  "n_words": sum(len(b["text"].split()) for s in d["sections"] for b in s["blocks"])}
               for d in docs]
    (out_dir / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")

    # Links found inside documents but not crawled (depth limit) — for manual review.
    discovered: dict[str, dict] = {}
    for d in docs:
        for link in d["outbound_links"]:
            rec = discovered.setdefault(link["url"], {"url": link["url"], "text": link["text"], "found_in": []})
            rec["found_in"].append(d["doc_id"])
    (out_dir / "discovered_links.json").write_text(
        json.dumps(sorted(discovered.values(), key=lambda r: -len(r["found_in"])), indent=2, ensure_ascii=False),
        encoding="utf-8")

    return {"documents": len(docs), "changed": len(changed), "unchanged": len(unchanged),
            "removed": removed, "duplicates": [d["doc_id"] for d in docs if d["duplicate_of"]],
            "discovered_links_not_followed": len(discovered)}


def load_clean_docs(cfg: Config) -> list[dict]:
    docs_dir: Path = cfg.path("clean_dir") / "docs"
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(docs_dir.glob("*.json"))]
