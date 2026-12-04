"""MCP server exposing the knowledge base and advisor as tools (workflow Phase C).

    .venv/bin/python -m kb.mcp_server          # stdio transport (local agents)
    POST <api>/mcp/  with header X-API-Key     # streamable HTTP, mounted by kb/api.py

Any MCP client (an agent, Claude Desktop, the team's integration module) can
then search the knowledge base, get cited advice, and run the diagnosis flow.
"""
from __future__ import annotations

import logging

from mcp.server.mcpserver import MCPServer

from .advisor import CATEGORIES, Advisor
from .config import Config
from .hybrid import routed_search
from .integration import Integrator, InvalidInput

INSTRUCTIONS = (
    "Knowledge base of UC IPM guidance on invertebrate pests of strawberry (insects, mites, slugs, "
    "nematodes...). Answers always cite UC IPM source URLs. It does not cover plant diseases, other "
    "crops or weather forecasts. When a result says talk_to_expert.recommended=true, pass that on to "
    "the grower instead of improvising advice.")


def _text(name: str, value: str, low: int = 3, high: int = 500) -> str:
    """Same length rule as the API's /ask (3-500 characters); an error result otherwise."""
    if not isinstance(value, str) or not low <= len(value.strip()) <= high:
        raise InvalidInput(f"{name} must be {low}-{high} characters")
    return value


def build_server(cfg: Config, advisor: Advisor, integrator: Integrator) -> MCPServer:
    server = MCPServer(name="strawberry-pest-advisor", instructions=INSTRUCTIONS)

    def check_filters(pest_group: str | None, category: str | None = None) -> None:
        if pest_group is not None and pest_group not in advisor.pest_groups:
            raise InvalidInput(f"unknown pest_group {pest_group!r}; see list_labels for the pest groups")
        if category is not None and category not in CATEGORIES:
            raise InvalidInput(f"unknown category {category!r}; use one of: {', '.join(CATEGORIES)}")

    @server.tool()
    def search_knowledge(query: str, pest_group: str | None = None, category: str | None = None,
                         k: int = 5) -> dict:
        """Hybrid (keyword + semantic) search over the knowledge base, no LLM. Returns passages with URLs.

        category is one of: identification, damage, life_cycle, monitoring, cultural_control,
        biological_control, organic_control, chemical_control, management, overview.
        """
        _text("query", query, low=1)
        check_filters(pest_group, category)
        clauses = [{f: v} for f, v in (("pest_group", pest_group), ("category", category)) if v]
        where = clauses[0] if len(clauses) == 1 else ({"$and": clauses} if clauses else None)
        hits = routed_search(cfg, query, k=max(1, min(k, 10)), where=where, embedder=advisor.embedder)
        return {"results": [{"score": h.get("score"), "pest_group": h["metadata"]["pest_group"],
                             "category": h["metadata"]["category"], "title": h["metadata"]["source_title"],
                             "section": h["metadata"]["section_path"], "url": h["metadata"]["source_url"],
                             "text": h["text"].split("\n\n", 1)[-1]} for h in hits]}

    @server.tool()
    def ask_advisor(question: str) -> dict:
        """Answer a grower's question (English) with cited steps, or say it is out of scope."""
        return advisor.ask(_text("question", question), via="mcp")

    @server.tool()
    def diagnose(label: str, confidence: float, county: str | None = None) -> dict:
        """Full flow for a vision-model result: advice for the diagnosed pest plus regional risk.

        label must be a key from list_labels (e.g. strawberry_spider_mite); confidence is 0-1.
        """
        return integrator.analyze(county=county, label=label, confidence=confidence, via="mcp")

    @server.tool()
    def list_labels() -> dict:
        """Vision-model labels this system understands, with their pest groups."""
        return {"labels": advisor.labels}

    @server.tool()
    def recent_diagnoses(limit: int = 20, county: str | None = None) -> dict:
        """Most recent diagnoses (newest first), optionally for one county."""
        return {"diagnoses": integrator.history(limit=max(0, min(limit, 200)), county=county)}

    return server


if __name__ == "__main__":
    from .cli import _load_env
    from .config import load_config

    for noisy in ("httpx", "httpx2", "huggingface_hub", "sentence_transformers", "chromadb", "urllib3"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    _cfg = load_config()
    _load_env(_cfg)
    _advisor = Advisor(_cfg)
    _advisor.via = "mcp"
    build_server(_cfg, _advisor, Integrator(_cfg, _advisor)).run("stdio")
