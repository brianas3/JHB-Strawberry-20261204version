"""Retrieval smoke test: run eval/queries.yaml and report hit@1, hit@k and MRR.

The expected answers are coarse (pest group / category), so this checks that
retrieval lands on the right pest and topic — not that answers are complete.
"""
from __future__ import annotations

import json

import yaml

from .config import Config
from .crawl import now_iso
from .hybrid import reranker_name, route_enabled
from .store import Embedder, search


def _pest_match(meta: dict, expected: list[str]) -> bool:
    groups = set((meta.get("pest_groups") or meta["pest_group"]).split(","))
    return bool(groups & set(expected))


def _metrics(ranks: list, k: int) -> dict:
    n = len(ranks) or 1
    return {"queries": len(ranks), "pest_hit@1": round(sum(r == 1 for r in ranks) / n, 3),
            f"pest_hit@{k}": round(sum(r is not None for r in ranks) / n, 3),
            "pest_mrr": round(sum(1 / r for r in ranks if r) / n, 3)}


def evaluate(cfg: Config, k: int = 5, mode: str = "dense", queries: str = "eval/queries.yaml",
             tag: str = "") -> dict:
    """``tag`` names the report (e.g. "heldout" → reports/retrieval_eval_heldout_hybrid.md)."""
    spec = yaml.safe_load((cfg.root / queries).read_text(encoding="utf-8"))
    embedder = Embedder(cfg)
    in_scope = set(cfg.scope.get("pest_groups") or []) | set(cfg.scope.get("general_groups") or [])
    rows = []
    for item in spec["queries"]:
        if mode == "hybrid":
            from .hybrid import routed_search
            hits = routed_search(cfg, item["q"], k=k, embedder=embedder)   # = hybrid unless routing is on
        else:
            hits = search(cfg, item["q"], k=k, embedder=embedder)
        pest = item.get("expect_pest_groups")
        cat = item.get("expect_category")
        first_pest = next((h["rank"] for h in hits if pest and _pest_match(h["metadata"], pest)), None)
        first_cat = next((h["rank"] for h in hits if cat and h["metadata"]["category"] == cat), None)
        # The same query judged against the 21-pest scope only (off-list groups no longer count as a hit),
        # so runs before and after the scope change compare on the same footing.
        scoped = [g for g in pest or [] if g in in_scope]
        first_scoped = next((h["rank"] for h in hits if scoped and _pest_match(h["metadata"], scoped)), None)
        rows.append({
            "query": item["q"], "expect_pest_groups": pest, "expect_category": cat,
            "pest_rank": first_pest, "category_rank": first_cat,
            "expect_in_scope": scoped, "in_scope_rank": first_scoped,
            "top": [{"rank": h["rank"], "score": h.get("score"), "pest_group": h["metadata"]["pest_group"],
                     "category": h["metadata"]["category"], "url": h["metadata"]["source_url"],
                     "section": h["metadata"]["section_path"]} for h in hits],
        })

    pest_rows = [r for r in rows if r["expect_pest_groups"]]
    cat_rows = [r for r in rows if r["expect_category"]]
    summary = {
        "evaluated_at": now_iso(), "model": cfg.embedding["model"], "mode": mode, "query_file": queries,
        "reranker": reranker_name(cfg) if mode == "hybrid" else None,
        "route_named_pests": route_enabled(cfg) if mode == "hybrid" else None,
        "k": k, "queries": len(rows),
        "pest_hit@1": round(sum(r["pest_rank"] == 1 for r in pest_rows) / len(pest_rows), 3),
        f"pest_hit@{k}": round(sum(r["pest_rank"] is not None for r in pest_rows) / len(pest_rows), 3),
        "pest_mrr": round(sum(1 / r["pest_rank"] for r in pest_rows if r["pest_rank"]) / len(pest_rows), 3),
        f"category_hit@{k}": round(sum(r["category_rank"] is not None for r in cat_rows) / len(cat_rows), 3)
        if cat_rows else None,
        "in_scope": _metrics([r["in_scope_rank"] for r in rows if r["expect_in_scope"]], k) if in_scope else None,
        "off_list_queries": [r["query"] for r in pest_rows if not r["expect_in_scope"]] if in_scope else [],
        "misses": [r["query"] for r in rows
                   if (r["expect_pest_groups"] and r["pest_rank"] is None)
                   or (r["expect_category"] and r["category_rank"] is None)],
    }
    out_dir = cfg.path("reports_dir")
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = (f"_{tag}" if tag else "") + ("" if mode == "dense" else f"_{mode}")
    (out_dir / f"retrieval_eval{suffix}.json").write_text(json.dumps({"summary": summary, "results": rows}, indent=2),
                                                 encoding="utf-8")
    (out_dir / f"retrieval_eval{suffix}.md").write_text(_markdown(summary, rows), encoding="utf-8")
    return summary


def _markdown(summary: dict, rows: list[dict]) -> str:
    k = summary["k"]
    lines = ["# Retrieval evaluation", "",
             f"Model `{summary['model']}`, mode `{summary['mode']}`"
             + (f" + reranker `{summary['reranker']}`" if summary.get("reranker") else "")
             + f", queries `{summary['query_file']}` ({summary['queries']}), evaluated {summary['evaluated_at']}.", "",
             "| metric | value |", "|---|---|"]
    for key in ("pest_hit@1", f"pest_hit@{k}", "pest_mrr", f"category_hit@{k}"):
        lines.append(f"| {key} | {summary[key]} |")
    if summary.get("in_scope"):
        s = summary["in_scope"]
        lines += ["", f"21-pest scope view ({s['queries']} queries with an in-scope pest; off-list groups don't count): "
                  f"hit@1 {s['pest_hit@1']}, hit@{k} {s[f'pest_hit@{k}']}, MRR {s['pest_mrr']}. "
                  f"Off-list queries: {len(summary['off_list_queries'])}."]
    lines += ["", "## Per query", ""]
    for r in rows:
        ok = (r["pest_rank"] is not None or not r["expect_pest_groups"]) and \
             (r["category_rank"] is not None or not r["expect_category"])
        lines.append(f"### {'✅' if ok else '❌'} {r['query']}")
        lines.append(f"expected pest: {r['expect_pest_groups']} (rank {r['pest_rank']}), "
                     f"category: {r['expect_category']} (rank {r['category_rank']})")
        lines.append("")
        for h in r["top"][:3]:
            lines.append(f"{h['rank']}. `{h['score']}` **{h['pest_group']}** / {h['category']} — "
                         f"{h['section']} — {h['url']}")
        lines.append("")
    return "\n".join(lines)
