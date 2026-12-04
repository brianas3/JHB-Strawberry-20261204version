"""Hermetic test fixtures: a throwaway project root (config copy, tiny knowledge base built with a fake
embedder, empty logs and cache, no .env) and a scripted fake LLM. Nothing here reads the real .env, the
real vector database or writes to data/ or logs/; labels.yaml, jh_products.yaml and contracts/ are only read."""
from __future__ import annotations

import copy
import hashlib
import importlib
import json
import sys
from pathlib import Path

import pytest
import yaml

from kb import store
from kb.chunk import build_chunks
from kb.config import Config, load_config
from kb.llm import LLMUnavailable

ROOT = Path(__file__).resolve().parents[1]


class FakeEmbedder:
    """Deterministic 16-d vectors: no model download."""

    def __init__(self, cfg=None):
        pass

    def _vec(self, text):
        v = [b - 128.0 for b in hashlib.sha256(text.encode()).digest()[:16]]
        n = sum(x * x for x in v) ** 0.5
        return [x / n for x in v]

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, q):
        return self._vec(q)


class ScriptedRouter:
    """Fake LLM router. Replies are used in order: a str is the model's text, a dict/list is sent as JSON,
    an exception is raised. When the script is used up the router behaves as if every provider were down."""

    def __init__(self, replies=(), name="fake", model="fake-model"):
        self.replies, self.calls = list(replies), []
        self.providers = [{"name": name, "model": model}]

    def chat(self, messages, json_mode=True):
        self.calls.append(messages)
        if not self.replies:
            raise LLMUnavailable([{"provider": self.providers[0]["name"], "result": "unreachable"}])
        r = self.replies.pop(0)
        if isinstance(r, BaseException):
            raise r
        text = r if isinstance(r, str) else json.dumps(r)
        return {"text": text, "provider": self.providers[0]["name"], "model": self.providers[0]["model"],
                "latency_s": 0.0, "attempts": [{"provider": self.providers[0]["name"], "result": "ok"}]}

    def status(self):
        return [{"name": p["name"], "model": p["model"], "configured": True, "cooldown_remaining_s": 0,
                 "cooldown_reason": "", "quota": None} for p in self.providers]


def _doc(doc_id: str, group: str, title: str, sections: list[tuple[str, str, str]]) -> dict:
    return {"doc_id": doc_id, "url": f"https://ipm.ucanr.edu/test/{doc_id}/", "title": title, "pest_name": title,
            "pest_group": group, "scientific_name": None, "source_name": "UC IPM Pest Management Guidelines",
            "source_tier": "supplementary", "source_domain": "ipm.ucanr.edu", "publisher": "UC IPM",
            "publication": None, "crop": "strawberry", "strawberry_specific": True,
            "dates": {"updated": "2018-07"}, "fetched_at": "2026-01-01T00:00:00+00:00", "content_sha256": doc_id,
            "sections": [{"heading_path": [heading], "category": cat, "blocks": [{"type": "paragraph", "text": text}]}
                         for heading, cat, text in sections]}


ABAMECTIN = ("Treatment option A: ABAMECTIN\n- Example trade name: Agri-Mek SC; Amount per acre: 3.5 fl oz; "
             "REI‡ (hours): 12; PHI‡ (days): 3\nMode-of-action group: 6")
KB_DOCS = [
    _doc("pmg__spider-mites", "spider_mites", "Twospotted Spider Mite", [
        ("Identification", "identification", "Twospotted spider mites have two dark spots on the body and live on "
                                             "the undersides of leaves."),
        ("Damage", "damage", "Feeding causes stippling and bronzing of leaves and reduces yield."),
        ("Monitoring", "monitoring", "Sample 60 midtier leaflets per field each week and treat when 5 mites per "
                                     "leaflet are found."),
        ("Cultural Control", "cultural_control", "Reduce dust on roads near fields because dusty plants favor "
                                                 "mites."),
        ("Biological Control", "biological_control", "Release 10,000 to 20,000 predatory mites per acre when "
                                                     "mites first appear."),
        ("Organic Control", "organic_control", "Spray a narrow range oil at 1 gallon per 100 gallons of water."),
        ("Treatment", "chemical_control", ABAMECTIN),
    ]),
    _doc("pmg__lygus-bug", "lygus_bugs", "Lygus Bug", [
        ("Monitoring", "monitoring", "Apply sprays when one lygus nymph is found in 20 plants sampled with a "
                                     "beat sheet."),
        ("Damage", "damage", "Lygus bugs feed on developing fruit and cause catfaced berries."),
    ]),
    # A page without a date (like the real spittlebug pages): sources[].updated must be "" (never null).
    dict(_doc("pestnotes__spittlebugs", "spittlebugs", "Spittlebugs", [
        ("Identification", "identification", "Spittlebug nymphs live inside a mass of white foam on stems."),
        ("Management", "cultural_control", "Wash the foam off plants with a strong stream of water."),
    ]), dates={}),
]


def make_kb_root(base: Path) -> Path:
    """Write a hermetic project root under ``base`` and index KB_DOCS into it with FakeEmbedder."""
    data = copy.deepcopy(load_config(ROOT / "config.yaml").data)
    for key in ("raw_dir", "clean_dir", "export_dir", "reports_dir"):
        data["paths"][key] = str(base / "data" / key)
    data["paths"]["chunks_file"] = str(base / "data" / "chunks.jsonl")
    data["paths"]["vectordb_dir"] = str(base / "vectordb")
    a = data["advisor"]
    a["labels_file"] = str(ROOT / a["labels_file"])            # read-only inputs
    a["products_file"] = str(ROOT / a["products_file"])
    a["cache_dir"] = str(base / "data" / "cache")
    a["log_file"] = str(base / "data" / "logs" / "requests.jsonl")
    a["reranker"] = "none"
    a["min_score"] = -1.0           # fake vectors have no meaningful similarity
    data["integration"] = {"vision_url": None, "risk_url": None, "timeout_seconds": 1,
                           "diagnosis_log": str(base / "data" / "logs" / "diagnoses.jsonl")}
    data["llm"]["token_log"] = str(base / "data" / "logs" / "llm_tokens.json")
    base.mkdir(parents=True, exist_ok=True)
    (base / "config.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    (base / "contracts").symlink_to(ROOT / "contracts")         # schemas (read-only)
    cfg = load_config(base / "config.yaml")
    chunks = build_chunks(cfg, copy.deepcopy(KB_DOCS))
    path = cfg.path("chunks_file")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(c) + "\n" for c in chunks), encoding="utf-8")
    real = store.Embedder
    store.Embedder = FakeEmbedder
    try:
        store.sync(cfg, chunks)
    finally:
        store.Embedder = real
    return base


@pytest.fixture(scope="session")
def kb_root(tmp_path_factory) -> Path:
    return make_kb_root(tmp_path_factory.mktemp("kb_root"))


@pytest.fixture
def real_kb() -> Config:
    """Read-only checks of the real built knowledge base (data/chunks); skipped where it is not built."""
    cfg = load_config(ROOT / "config.yaml")
    if not cfg.path("chunks_file").exists():
        pytest.skip("real knowledge base not built (data/chunks/chunks.jsonl)")
    return cfg


@pytest.fixture
def kb_cfg(kb_root, tmp_path) -> Config:
    """The hermetic config with this test's own cache and log files."""
    cfg = load_config(kb_root / "config.yaml")
    cfg.data["advisor"]["cache_dir"] = str(tmp_path / "cache")
    cfg.data["advisor"]["log_file"] = str(tmp_path / "requests.jsonl")
    cfg.data["integration"]["diagnosis_log"] = str(tmp_path / "diagnoses.jsonl")
    cfg.data["llm"]["token_log"] = str(tmp_path / "llm_tokens.json")
    return cfg


@pytest.fixture
def make_advisor(kb_cfg):
    """Real Advisor on the tiny KB with scripted writer and judge: make_advisor(writer=[...], judge=[...])."""
    from kb.advisor import Advisor

    def make(writer=(), judge=()):
        adv = Advisor(kb_cfg, router=ScriptedRouter(writer), judge_router=ScriptedRouter(judge, model="judge"),
                      embedder=FakeEmbedder())
        adv.via = "test"
        return adv
    return make


API_ENV = {"KB_API_KEY": "test-key", "KB_PROXY_SECRET": "proxy-secret", "KB_RATE_LIMIT": "1000",
           "KB_APP_PUBLIC": "1"}


@pytest.fixture(scope="session")
def api_module(kb_root):
    """kb.api imported against the hermetic root (no .env there), with a scripted LLM. The environment is
    patched only while the module is imported, so later tests see the normal environment."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("KB_CONFIG", str(kb_root / "config.yaml"))
        for k, v in API_ENV.items():
            mp.setenv(k, v)
        for k in ("KB_VISION_URL", "KB_RISK_URL", "KB_LLM_PROVIDERS", "KB_PROMPT_VARIANT", "KB_CORS_ORIGINS"):
            mp.delenv(k, raising=False)
        mp.setattr("kb.advisor.Embedder", FakeEmbedder)
        module = importlib.reload(sys.modules["kb.api"]) if "kb.api" in sys.modules else importlib.import_module(
            "kb.api")
    module.advisor.router = ScriptedRouter()
    module.advisor.judge_router = ScriptedRouter(model="judge")
    return module
