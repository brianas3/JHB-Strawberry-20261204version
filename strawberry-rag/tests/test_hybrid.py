import kb.hybrid
from kb.hybrid import BM25, _matches, rerank, tokens


def doc(cid, text, group):
    return {"chunk_id": cid, "text": text, "metadata": {"pest_group": group, "category": "damage"}}


DOCS = [doc("a", "Spittlebug nymphs surround themselves with frothy white excrement on stems.", "spittlebugs"),
        doc("b", "Aphids excrete sticky honeydew on leaves.", "aphids"),
        doc("c", "Spider mites cause stippling on leaves.", "spider_mites")]


def test_tokens_drop_stopwords_and_light_stem():
    assert tokens("How do the mites damage leaves?") == ["mite", "damage", "leave"]
    assert tokens("mite") == tokens("mites") and tokens("feeding") == ["feed"]


def test_bm25_finds_exact_grower_words():
    idx = BM25(DOCS)
    assert idx.top("frothy foam on stems", 2)[0][0] == 0
    assert idx.top("sticky honeydew", 1)[0][0] == 1
    assert idx.top("honeydew", 3, keep=lambda m: m["pest_group"] != "aphids") == []


def test_where_filter_semantics_match_chroma():
    meta = {"pest_group": "aphids", "category": "damage"}
    assert _matches(meta, None) and _matches(meta, {"pest_group": "aphids"})
    assert _matches(meta, {"$and": [{"pest_group": "aphids"}, {"category": "damage"}]})
    assert not _matches(meta, {"$and": [{"pest_group": "aphids"}, {"category": "monitoring"}]})


class FakeCrossEncoder:
    def predict(self, pairs):
        return [float("mite" in text) for _, text in pairs]


def test_rerank_reorders_and_keeps_dense_score(monkeypatch):
    class Cfg:
        data = {"advisor": {"reranker": "fake"}}
    monkeypatch.delenv("KB_RERANKER", raising=False)
    monkeypatch.setattr(kb.hybrid, "_cross_encoder", lambda name: FakeCrossEncoder())
    hits = [{"id": "b", "text": "Aphids excrete honeydew", "score": 0.7},
            {"id": "c", "text": "Spider mites stipple leaves", "score": 0.6}]
    out = rerank(Cfg(), "mites", hits)
    assert [h["id"] for h in out] == ["c", "b"] and out[0]["score"] == 0.6 and out[0]["rerank"] == 1.0
    monkeypatch.setenv("KB_RERANKER", "none")
    assert rerank(Cfg(), "mites", hits) == hits


def test_named_pest_routing_uses_page_titles_only(real_kb):
    from kb.hybrid import named_pest_groups
    cfg = real_kb
    assert named_pest_groups(cfg, "How do I control wireworms in strawberries?") == ["wireworms"]
    assert named_pest_groups(cfg, "spider mites and western flower thrips") == ["spider_mites", "thrips"]
    assert named_pest_groups(cfg, "Corn earworm in the fruit") == ["corn_earworm"]
    assert named_pest_groups(cfg, "tiny mites on new leaves") == []          # "mite" alone is generic
    assert named_pest_groups(cfg, "How do I treat gray mold?") == []


def test_routed_search_puts_the_named_pest_first(monkeypatch, real_kb):
    from kb import hybrid
    cfg = real_kb

    def fake(cfg, query, k=5, where=None, embedder=None):
        if where:
            return [{"id": f"{where['pest_group']}-{i}", "metadata": {"pest_group": where["pest_group"]}}
                    for i in range(k)]
        return [{"id": f"other-{i}", "metadata": {"pest_group": "cutworms"}} for i in range(k)]

    monkeypatch.setattr(hybrid, "hybrid_search", fake)
    monkeypatch.setenv("KB_ROUTE_NAMED_PESTS", "0")
    assert [h["id"] for h in hybrid.routed_search(cfg, "control wireworms", k=3)] == ["other-0", "other-1", "other-2"]
    monkeypatch.setenv("KB_ROUTE_NAMED_PESTS", "1")
    out = hybrid.routed_search(cfg, "control wireworms", k=6)
    assert [h["id"] for h in out] == ["wireworms-0", "wireworms-1", "wireworms-2", "wireworms-3", "other-0", "other-1"]
    assert [h["rank"] for h in out] == [1, 2, 3, 4, 5, 6]
