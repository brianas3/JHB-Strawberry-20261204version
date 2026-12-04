"""Command-line entry point.

    python -m kb run            # crawl → clean → chunk → index (incremental)
    python -m kb crawl [--refresh]
    python -m kb clean | chunk | index
    python -m kb query "how do I monitor lygus bugs?" [-k 5] [--pest-group lygus_bugs] [--category monitoring]
    python -m kb ask "how do I monitor spider mites?"     # LLM answer with citations
    python -m kb advise strawberry_spider_mite --confidence 0.9
    python -m kb usage [--days 7]                          # demo usage summary
    python -m kb contracts                                 # write contracts/openapi.json
    python -m kb stats | export | verify | eval
    python -m kb check-products                            # validate jh_products.yaml (exit 1 on problems)
    python -m kb e2e [--only E1,E10]                       # acceptance scenarios → reports/e2e_<date>.md
    python -m kb photo-eval --api URL --sets CSV,… --tag T  # photos through /analyze, outcome per photo
"""
from __future__ import annotations

import argparse
import json
import logging
import sys

from .config import load_config


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_crawl(cfg, args):
    from .crawl import crawl
    return crawl(cfg, refresh=args.refresh)


def cmd_clean(cfg, args):
    from .clean import clean
    return clean(cfg)


def cmd_chunk(cfg, args):
    from .chunk import chunk
    from .clean import load_clean_docs
    return chunk(cfg, load_clean_docs(cfg))


def cmd_index(cfg, args):
    from .chunk import load_chunks
    from .store import sync
    return sync(cfg, load_chunks(cfg), dry_run=args.dry_run)


def cmd_run(cfg, args):
    out = {}
    for name, fn in (("crawl", cmd_crawl), ("clean", cmd_clean), ("chunk", cmd_chunk), ("index", cmd_index)):
        logging.info("== %s ==", name)
        out[name] = fn(cfg, args)
    return out


def build_where(args) -> dict | None:
    clauses = []
    for field, value in (("pest_group", args.pest_group), ("category", args.category),
                         ("source_tier", args.tier)):
        if value:
            clauses.append({field: value})
    if args.strawberry_only:
        clauses.append({"strawberry_specific": True})
    if not clauses:
        return None
    return clauses[0] if len(clauses) == 1 else {"$and": clauses}


def cmd_query(cfg, args):
    from .store import search
    results = search(cfg, args.text, k=args.k, where=build_where(args))
    if args.json:
        return results
    for r in results:
        m = r["metadata"]
        print(f"#{r['rank']}  score={r['score']:.3f}  [{m['category']}]  {m['pest_name']}  ({m['source_name']})")
        print(f"    {m['source_url']}")
        if m.get("also_found_in"):
            print(f"    also in: {m['also_found_in']}")
        body = r["text"].split("\n\n", 1)[-1].replace("\n", " ")
        print(f"    {body[:args.chars]}{'…' if len(body) > args.chars else ''}\n")
    return None


def cmd_stats(cfg, args):
    from collections import Counter

    from .store import get_collection
    col = get_collection(cfg, create=False)
    metas = col.get(include=["metadatas"])["metadatas"]
    return {"collection": col.name, "collection_metadata": col.metadata, "chunks": len(metas),
            "documents": len({m["doc_id"] for m in metas}),
            "by_tier": Counter(m["source_tier"] for m in metas),
            "by_category": Counter(m["category"] for m in metas).most_common(),
            "by_pest_group": Counter(m["pest_group"] for m in metas).most_common()}


def cmd_export(cfg, args):
    from .store import export
    return export(cfg)


def cmd_verify(cfg, args):
    from .validate import verify
    return verify(cfg)


def cmd_check_products(cfg, args):
    from .products import load_products
    products, supporting, problems = load_products(cfg)
    out = {"products": {g: len(v) for g, v in products.items()}, "supporting": {g: len(v) for g, v in supporting.items()},
           "problems": problems}
    if problems:
        print(json.dumps(out, indent=2))
        sys.exit(1)
    return out


def cmd_e2e(cfg, args):
    from .e2e import run_e2e
    return run_e2e(cfg, scenarios=args.scenarios, only=args.only.split(",") if args.only else None)


def cmd_photo_eval(cfg, args):
    from .photo_eval import run_photo_eval
    return run_photo_eval(cfg, args.api, args.sets.split(","), args.tag)


def cmd_eval(cfg, args):
    from .evaluate import evaluate
    return evaluate(cfg, k=args.k, mode=args.mode, queries=args.queries, tag=args.tag)


def _load_env(cfg) -> None:
    """Load KEY=value lines from .env (API keys for cloud LLM fallbacks)."""
    import os
    env = cfg.root / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


def cmd_ask(cfg, args):
    from .advisor import Advisor
    _load_env(cfg)
    return Advisor(cfg).ask(args.text, pest_group=args.pest_group)


def cmd_eval_answers(cfg, args):
    from .answer_eval import evaluate_answers
    _load_env(cfg)
    return evaluate_answers(cfg, [p.strip() for p in args.providers.split(",")], pace=args.pace,
                            queries=args.queries, tag=args.tag, force=args.force)


def cmd_judge_answers(cfg, args):
    from .answer_eval import judge_answers
    _load_env(cfg)
    return judge_answers(cfg, args.judge, tag=args.tag)


def cmd_repair_answers(cfg, args):
    from .answer_eval import repair_answers
    _load_env(cfg)
    return repair_answers(cfg, args.base_tag, args.tag, args.mode, writer=args.writer)


def cmd_review_advice(cfg, args):
    from .answer_eval import review_advice
    _load_env(cfg)
    return review_advice(cfg, provider=args.provider, refresh=args.refresh, pace=args.pace, judge=args.judge)


def cmd_usage(cfg, args):
    from .llm import LLMRouter
    from .usage import summarize
    _load_env(cfg)
    router = LLMRouter(cfg)
    for p in router.providers:          # read OpenRouter's free daily quota (costs no quota)
        if p.get("quota_check") == "openrouter" and router._configured(p):
            router._openrouter_quota(p)
    return summarize(cfg, days=args.days, providers=router.status())


def cmd_contracts(cfg, args):
    """Write the API's OpenAPI schema next to the hand-written partner contracts."""
    from .api import app
    path = cfg.root / "contracts" / "openapi.json"
    path.write_text(json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"written": str(path.relative_to(cfg.root)), "paths": sorted(app.openapi()["paths"])}


def cmd_answer_variance(cfg, args):
    from .answer_eval import answer_variance
    return answer_variance(cfg, args.tags.split(","), args.name)


def cmd_advise(cfg, args):
    from .advisor import Advisor
    _load_env(cfg)
    return Advisor(cfg).advise(args.label, args.confidence, use_cache=not args.no_cache)


def main(argv=None):
    p = argparse.ArgumentParser(prog="kb", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="path to config.yaml (default: project config.yaml or $KB_CONFIG)")
    p.add_argument("-v", "--verbose", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)

    for name in ("run", "crawl"):
        s = sub.add_parser(name)
        s.add_argument("--refresh", action="store_true", help="re-request pages even if the raw copy is fresh")
        if name == "run":
            s.add_argument("--dry-run", action="store_true", help="plan the index sync without writing")
    sub.add_parser("clean")
    sub.add_parser("chunk")
    s = sub.add_parser("index")
    s.add_argument("--dry-run", action="store_true", help="show what would be embedded/deleted")
    s = sub.add_parser("query")
    s.add_argument("text")
    s.add_argument("-k", type=int, default=5)
    s.add_argument("--pest-group")
    s.add_argument("--category")
    s.add_argument("--tier", choices=["primary", "supplementary"])
    s.add_argument("--strawberry-only", action="store_true", help="only strawberry-specific sources")
    s.add_argument("--chars", type=int, default=300, help="characters of each hit to print")
    s.add_argument("--json", action="store_true")
    sub.add_parser("stats")
    sub.add_parser("check-products", help="validate jh_products.yaml (exit 1 on problems)")
    s = sub.add_parser("photo-eval", help="photos (CSV: image_id,path,label) through /analyze → reports/photo_eval_*")
    s.add_argument("--api", default="http://127.0.0.1:8010")
    s.add_argument("--sets", required=True, help="comma-separated CSVs, e.g. eval/photo_sets/test_context.csv")
    s.add_argument("--tag", required=True)
    s = sub.add_parser("e2e", help="end-to-end acceptance scenarios against the running API → reports/e2e_<date>")
    s.add_argument("--scenarios", default="eval/e2e_scenarios.yaml")
    s.add_argument("--only", help="comma-separated scenario IDs, e.g. E1,E10")
    sub.add_parser("export")
    sub.add_parser("verify")
    s = sub.add_parser("ask", help="answer a question with the LLM, citing sources")
    s.add_argument("text")
    s.add_argument("--pest-group")
    s = sub.add_parser("advise", help="advice for a vision-model diagnosis label")
    s.add_argument("label", help="label from labels.yaml, e.g. strawberry_spider_mite")
    s.add_argument("--confidence", type=float, default=1.0)
    s.add_argument("--no-cache", action="store_true")
    s = sub.add_parser("usage", help="requests per day, providers used, quota left (evals excluded)")
    s.add_argument("--days", type=int, default=7)
    sub.add_parser("contracts", help="write contracts/openapi.json from the API")
    s = sub.add_parser("answer-variance", help="mean and range over repeated eval-answers runs")
    s.add_argument("--tags", required=True, help="comma-separated eval-answers tags, e.g. run1_dev,run2_dev")
    s.add_argument("--name", required=True, help="report name: reports/answer_eval_variance_<name>.md")
    s = sub.add_parser("repair-answers", help="PLAN #9 experiment: one repair pass over a judged answer-eval report")
    s.add_argument("--base-tag", required=True, help="judged answer_eval report to repair, e.g. p5q7_r1_dev")
    s.add_argument("--tag", required=True, help="new report name suffix (never overwrites)")
    s.add_argument("--mode", required=True, choices=["rewrite", "selfcheck"], help="a: rewrite partial steps; "
                   "b: self-check of partial and unsupported steps with the judge's reasons")
    s.add_argument("--writer", default="local-ollama@qwen2.5:7b", help="provider[@model] that rewrites")
    s = sub.add_parser("eval-answers", help="evaluate the answer layer per LLM provider")
    s.add_argument("--providers", default="local-ollama", help="comma-separated provider names from config.yaml")
    s.add_argument("--pace", type=float, default=2.0, help="seconds between requests (free-tier limits)")
    s.add_argument("--queries", default="eval/answer_queries.yaml")
    s.add_argument("--tag", default="", help="report name suffix, e.g. heldout")
    s.add_argument("--force", action="store_true", help="run even if the estimated tokens exceed today's budget")
    s = sub.add_parser("judge-answers", help="claim-check every answer in reports/answer_eval.json")
    s.add_argument("--tag", default="", help="which answer_eval report (suffix)")
    s.add_argument("--judge", default="local-ollama@qwen2.5:14b", help="provider[@model] used as judge")
    s = sub.add_parser("review-advice", help="advice for every label → reports/advice_review.csv")
    s.add_argument("--provider", help="use only this provider (default: normal fallback order)")
    s.add_argument("--refresh", action="store_true", help="regenerate instead of using cached advice")
    s.add_argument("--pace", type=float, default=20.0, help="seconds between new generations (free-tier TPM)")
    s.add_argument("--judge", help="provider[@model] for the claim check (default: advisor.judge_providers)")
    s = sub.add_parser("eval")
    s.add_argument("-k", type=int, default=5)
    s.add_argument("--mode", choices=["dense", "hybrid"], default="dense")
    s.add_argument("--queries", default="eval/queries.yaml")
    s.add_argument("--tag", default="", help="report name suffix, e.g. heldout")

    args = p.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s", datefmt="%H:%M:%S")
    for noisy in ("urllib3", "httpx", "httpx2", "chromadb", "sentence_transformers", "filelock", "huggingface_hub"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    cfg = load_config(args.config)
    result = globals()[f"cmd_{args.cmd.replace('-', '_')}"](cfg, args)
    if result is not None:
        _print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
