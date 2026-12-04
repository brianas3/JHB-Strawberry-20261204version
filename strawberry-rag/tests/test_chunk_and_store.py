import hashlib

import pytest

from kb import store
from kb.chunk import build_chunks, split_section
from kb.config import load_config

CHUNK_CFG = {"target_words": 50, "max_words": 80, "min_words": 10, "overlap_words": 12}


def para(n, word="lygus"):
    """n words in 10-word sentences, each starting with a capital letter."""
    ws = [f"{word.capitalize() if i % 10 == 0 else word}{i}{'.' if i % 10 == 9 else ''}" for i in range(n)]
    return {"type": "paragraph", "text": " ".join(ws)}


def doc(doc_id, group, sections, tier="supplementary"):
    return {"doc_id": doc_id, "url": f"https://ipm.ucanr.edu/{doc_id}/", "title": doc_id, "pest_name": doc_id,
            "pest_group": group, "scientific_name": None, "source_name": "UC IPM", "source_tier": tier,
            "source_domain": "ipm.ucanr.edu", "publisher": "UC IPM", "publication": None, "crop": "strawberry",
            "strawberry_specific": True, "dates": {"updated": "2018-07"}, "fetched_at": "2026-01-01T00:00:00+00:00",
            "content_sha256": doc_id, "sections": sections}


def test_split_respects_max_and_overlaps_prose():
    bodies = split_section([para(200)], CHUNK_CFG)
    assert len(bodies) > 2
    assert all(len(b.split()) <= CHUNK_CFG["max_words"] + CHUNK_CFG["min_words"] for b in bodies)
    # the start of chunk 2 repeats the tail of chunk 1
    assert bodies[1].split()[0] in bodies[0].split()


def test_table_note_is_its_own_chunk():
    blocks = [para(20), {"type": "table_note", "text": "Not all registered pesticides are listed."}, para(20, "x")]
    bodies = split_section(blocks, CHUNK_CFG)
    assert "Not all registered pesticides are listed." in bodies


def test_identical_text_across_docs_is_stored_once_with_provenance():
    cfg = load_config()
    cfg.data["chunking"] = CHUNK_CFG
    shared = {"type": "table_note", "text": "Not all registered pesticides are listed."}
    d1 = doc("pmg__a", "aphids", [{"heading_path": ["Management"], "category": "chemical_control",
                                   "blocks": [para(30), shared]}])
    d2 = doc("pmg__b", "thrips", [{"heading_path": ["Management"], "category": "chemical_control",
                                   "blocks": [para(30, "thrips"), shared]}])
    chunks = build_chunks(cfg, [d1, d2])
    notes = [c for c in chunks if c["body"] == shared["text"]]
    assert len(notes) == 1
    m = notes[0]["metadata"]
    assert m["n_sources"] == 2 and m["also_found_in"] == d2["url"]
    assert m["pest_group"] == "multiple" and m["pest_groups"] == "aphids,thrips"
    # IDs are deterministic
    assert [c["chunk_id"] for c in chunks] == [c["chunk_id"] for c in build_chunks(cfg, [d1, d2])]


def test_scope_drops_off_list_pests_and_excluded_sections():
    cfg = load_config()
    cfg.data["chunking"] = CHUNK_CFG
    cfg.data["scope"] = {"exclude_pest_groups": ["whiteflies"],
                         "exclude_sections": {"extra__tips": ["fertilizing"]}}
    wf = doc("pmg__whiteflies", "whiteflies", [{"heading_path": ["Management"], "category": "management",
                                               "blocks": [para(30, "whitefly")]}])
    tips = doc("extra__tips", "general", [
        {"heading_path": ["Site Selection"], "category": "overview", "blocks": [para(30, "slugs")]},
        {"heading_path": ["Fertilizing", "Fertilizing Tips"], "category": "overview", "blocks": [para(30, "npk")]}])
    chunks = build_chunks(cfg, [wf, tips])
    assert {c["metadata"]["doc_id"] for c in chunks} == {"extra__tips"}
    assert all("Fertilizing" not in c["metadata"]["section_path"] for c in chunks)
    assert len(tips["sections"]) == 2                                   # the input document is not modified


class FakeEmbedder:
    """Deterministic 16-d vectors so the store test needs no model download."""

    def __init__(self, cfg):
        self.calls = 0

    def _vec(self, text):
        h = hashlib.sha256(text.encode()).digest()
        v = [b - 128.0 for b in h[:16]]
        n = sum(x * x for x in v) ** 0.5
        return [x / n for x in v]

    def embed_documents(self, texts):
        FakeEmbedder.embedded = getattr(FakeEmbedder, "embedded", 0) + len(texts)
        return [self._vec(t) for t in texts]

    def embed_query(self, q):
        return self._vec(q)


@pytest.fixture
def tmp_cfg(tmp_path, monkeypatch):
    cfg = load_config()
    cfg.data["paths"]["vectordb_dir"] = str(tmp_path / "db")
    cfg.data["chunking"] = CHUNK_CFG
    monkeypatch.setattr(store, "Embedder", FakeEmbedder)
    FakeEmbedder.embedded = 0
    return cfg


def test_sync_is_incremental_and_persistent(tmp_cfg):
    d1 = doc("pmg__a", "aphids", [{"heading_path": ["Damage"], "category": "damage", "blocks": [para(30)]}])
    d2 = doc("pmg__b", "thrips", [{"heading_path": ["Damage"], "category": "damage", "blocks": [para(30, "t")]}])
    chunks = build_chunks(tmp_cfg, [d1, d2])
    first = store.sync(tmp_cfg, chunks)
    assert first["embed_new_or_changed"] == len(chunks) and first["count_after"] == len(chunks)

    again = store.sync(tmp_cfg, chunks)
    assert again["embed_new_or_changed"] == 0 and again["delete_stale"] == 0
    assert FakeEmbedder.embedded == len(chunks)

    # A changed page: old chunk deleted, new one embedded, the other untouched.
    d2["sections"][0]["blocks"] = [para(30, "changed")]
    changed = store.sync(tmp_cfg, build_chunks(tmp_cfg, [d1, d2]))
    assert changed["embed_new_or_changed"] == 1 and changed["delete_stale"] == 1
    assert changed["count_after"] == len(chunks)

    # Persistence: a brand-new client sees the same rows.
    col = store.get_client(tmp_cfg).get_collection(tmp_cfg.collection_name)
    assert col.count() == len(chunks)
    hits = store.search(tmp_cfg, "anything", k=1, where={"pest_group": "aphids"}, embedder=FakeEmbedder(tmp_cfg))
    assert hits[0]["metadata"]["source_url"] == d1["url"]
