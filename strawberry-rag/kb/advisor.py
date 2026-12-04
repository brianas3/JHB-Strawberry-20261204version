"""Answer layer: retrieval → LLM → validation, with human-first fallbacks.

Two entry points:
* ``ask(question)`` — free-text question from a grower.
* ``advise(label, confidence, risk=None)`` — a diagnosis from the vision model.

The LLM only *writes*: what is retrieved, whether guidance exists, which JH
products are shown and the weather risk are decided by code and data. Every
step must cite a retrieved source and every number must appear in the cited
source; steps that fail are dropped. If no LLM is reachable (or nothing
survives validation) the response still carries the source excerpts and a
pointer to a human expert — the system never leaves the grower empty-handed.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
from datetime import datetime, timezone

import yaml

from .config import Config
from .hybrid import named_pest_groups, routed_search, tokens
from .llm import LLMRouter, LLMUnavailable, parse_json
from .products import load_products
from .store import Embedder, get_collection, search

# .5: 21-pest scope (off-list pests, diseases and weeds left out); .4: diagnosis framed as an unconfirmed photo
# prediction. A ".6" wording ("same-pest garden pages count") was tried 2026-10-24 and rejected: 7B supported
# steps fell 76.2% → 72.3% on dev (3 runs each) and its wrong declines stayed.
PROMPT_VERSION = "2026-10-24.5"
CATEGORIES = ["identification", "damage", "life_cycle", "monitoring", "cultural_control", "biological_control",
              "organic_control", "chemical_control", "management", "overview"]
# What to look for in each category when building advice for a diagnosis.
DIAGNOSIS_CATEGORIES = {
    "identification": "how to identify {name} and confirm the diagnosis",
    "damage": "damage and symptoms caused by {name} on strawberry",
    "monitoring": "how to monitor {name} and treatment thresholds",
    "cultural_control": "cultural control and prevention of {name}",
    "biological_control": "biological control and natural enemies of {name}",
    "organic_control": "organically acceptable methods for {name}",
    "chemical_control": "insecticides or miticides for {name} and when to apply them",
}

SYSTEM_PROMPT = """You are a strawberry pest advisor writing for a California strawberry grower.
Write plain, friendly English. You are a helper, not the final authority.

Rules:
1. Use ONLY the numbered sources provided. Do not use outside knowledge.
2. Every step must cite at least one source id, e.g. ["S2"].
3. Copy every number (rates, intervals, thresholds, temperatures, degree-days, counts)
   exactly as written in the cited source. Never invent products, rates or timings.
   Say only what the cited text says: don't add your own frequencies, conditions, reasons
   or general advice, and keep each product's rate and comments with that product.
4. Follow integrated pest management: confirming and monitoring first, then cultural and
   biological options, chemical options last and only if a source gives them.
5. Write one action or fact per step, and cover every category the sources address
   (identification, monitoring, cultural, biological, organic, chemical): usually 4-8 steps.
6. First decide if the sources really answer the question. Sources about a different pest,
   disease or topic do not count. If they do not, set "answerable" to false, explain briefly
   in "summary" and return no steps.
7. Advise only on invertebrate pests. If a source also mentions plant diseases or weeds, leave
   that part out.

Return only a JSON object:
{"answerable": true,
 "summary": "<2-3 sentences that directly answer the grower, restating only what the steps say>",
 "steps": [{"category": "<one of: %s>", "text": "<one action or fact>", "citations": ["S1"]}],
 "confirm_in_field": "<how the grower can double-check before acting, cited in text as (S#)>"}
""" % ", ".join(CATEGORIES)

# Prompt experiment ".6" (2026-10-24, rejected for 7B; retested with Groq 2026-10-25): rule 6 also accepts same-pest
# pages written for home gardens. Selected only by KB_PROMPT_VARIANT=.6 in an eval process; the API never sets it.
# The advice cache is keyed by PROMPT_VERSION, so the variants never share cached answers.
RULE6_V5 = """6. First decide if the sources really answer the question. Sources about a different pest,
   disease or topic do not count."""
RULE6_V6 = """6. First decide if the sources really answer the question. Sources about the same pest count even
   when they are written for home gardens or do not mention strawberry. Sources about a different
   pest, disease or topic do not count."""
if os.environ.get("KB_PROMPT_VARIANT") == ".6":
    assert RULE6_V5 in SYSTEM_PROMPT
    SYSTEM_PROMPT = SYSTEM_PROMPT.replace(RULE6_V5, RULE6_V6)
    PROMPT_VERSION = "2026-10-24.6"

# Prompt experiment ".7" (2026-11-10, PLAN #9 option d; dev only, not promoted): rule 3 also forbids the judge's
# most common "partial" reasons in the 7B baseline (added rankings/judgements and added descriptive details).
# Selected only by KB_PROMPT_VARIANT=.7 in an eval process; the API never sets it.
RULE3_V5 = """   Say only what the cited text says: don't add your own frequencies, conditions, reasons
   or general advice, and keep each product's rate and comments with that product."""
RULE3_V7 = """   Say only what the cited text says: don't add your own frequencies, conditions, reasons
   or general advice, and keep each product's rate and comments with that product.
   Don't add rankings or judgements the text doesn't make ("most effective", "first sign",
   "not recommended", "can be distinguished"), nor sizes, colours, species names or
   "especially ..." details it doesn't give."""
if os.environ.get("KB_PROMPT_VARIANT") == ".7":
    assert RULE3_V5 in SYSTEM_PROMPT
    SYSTEM_PROMPT = SYSTEM_PROMPT.replace(RULE3_V5, RULE3_V7)
    PROMPT_VERSION = "2026-10-24.7"

JUDGE_PROMPT = """You verify claims written for a strawberry grower against the source text they cite.
For each claim decide:
- "supported": the cited text states it (paraphrase is fine);
- "partial": the main point is in the text but the claim adds a detail, condition or advice that is not;
- "unsupported": the text does not state it, or it is an inference or generalisation beyond the text.
Be strict: background knowledge does not count, only the cited text.
Each "Treatment option" in a text is a separate product: a claim that attaches one product's
rate, timing or comment to another product is "unsupported". Likewise each species described
(e.g. carmine vs twospotted spider mite) is separate: giving one species another's colour, size,
range or habit is "unsupported".
Return only JSON: {"verdicts": [{"id": "C1", "verdict": "supported|partial|unsupported", "reason": "<short>"}]}
"""

# PLAN #9 experiment (2026-11-10, dev only, not promoted): one repair pass after the claim judge.
# "rewrite" (option a): partial steps are restated from their cited text only; "selfcheck" (option b): the writer gets
# the judge's verdict and reason for partial and unsupported steps and fixes each once. Selected only by
# KB_STEP_REPAIR in an eval process; the API never sets it. The suffix keeps repaired advice out of the normal cache.
STEP_REPAIR = os.environ.get("KB_STEP_REPAIR", "").strip().lower()
if STEP_REPAIR not in ("", "rewrite", "selfcheck"):
    raise ValueError(f"KB_STEP_REPAIR must be rewrite or selfcheck, not {STEP_REPAIR!r}")
if STEP_REPAIR:
    PROMPT_VERSION += f"+{STEP_REPAIR}"

REWRITE_PROMPT = """You edit advice steps written for a strawberry grower.
Each step below comes with the source text it cites. Some steps say more than their source.
Rewrite each step so that it says ONLY what its cited text states: keep its main point, and remove
every detail, condition, reason, ranking, frequency or piece of advice that the text does not give.
Copy numbers exactly as written in the text. Do not add anything that is not in the step already.
If nothing in the step is stated by the text, return an empty "text" to drop the step.
Return only JSON: {"steps": [{"id": "P1", "text": "<rewritten step, or empty>"}]}
"""

SELFCHECK_PROMPT = """You wrote advice steps for a strawberry grower. A checker compared some of them with the source text
they cite and gave a verdict:
- "partial": the main point is in the text, but the step adds a detail, condition or advice that is not;
- "unsupported": the text does not state the step, or the step goes beyond it.
Fix each step once, using the checker's reason: rewrite it so the cited text fully supports it, using only that
text. Copy numbers exactly as written in the text. If the cited text does not support the step at all, return an
empty "text" to drop it.
Return only JSON: {"steps": [{"id": "F1", "text": "<fixed step, or empty>"}]}
"""

NUMBER = re.compile(r"(?<![A-Za-z])\d+(?:[.,]\d+)*")
# Questions that ask for products or doses may get many treatment entries in their context;
# other questions get at most MAX_TREATMENTS so product rows don't crowd out the rest.
PRODUCT_INTENT = re.compile(r"\b(insecticid|miticid|pesticid|chemical|spray|product|rates?\b|dos(e|age)|"
                            r"apply|application|bait|which .*(use|kill))", re.I)
MAX_TREATMENTS = 2
TREATMENT_HEAD = re.compile(r"^Treatment option[^:]*:\s*(.+?)(?:\s*\[.*\])?$", re.M)
TRADE_NAME = re.compile(r"Example trade name:\s*([^;\n]+)")


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


NUMBER_WORDS = {w: str(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen twenty".split())} | {"thirty": "30", "forty": "40", "fifty": "50"}
WORD = re.compile(r"\b(" + "|".join(NUMBER_WORDS) + r")\b", re.I)


def _numbers(text: str) -> set[str]:
    text = re.sub(r"\bS\d+\b", " ", text)  # citation ids are not facts
    return {n.replace(",", "") for n in NUMBER.findall(text)}


def _source_numbers(text: str) -> set[str]:
    """Numbers a source supports, counting spelled-out ones ("one nymph" supports "1")."""
    return _numbers(text) | {NUMBER_WORDS[w.lower()] for w in WORD.findall(text)}


def _as_object(parsed) -> dict:
    """Model output as a JSON object: a one-item list ``[{...}]`` is unwrapped; any other shape is invalid."""
    if isinstance(parsed, list) and len(parsed) == 1:
        parsed = parsed[0]
    if not isinstance(parsed, dict):
        raise ValueError(f"expected a JSON object, got {type(parsed).__name__}")
    return parsed


def _clip(text: str, limit: int = 240) -> str:
    """Shorten at a word boundary so a note never ends mid-word."""
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def _is_treatment(text: str) -> bool:
    return text.lstrip().startswith("Treatment option")


def _product_names(text: str) -> list[str]:
    """Active ingredients and example trade names of one PMG treatment entry (lowercase)."""
    names = []
    m = TREATMENT_HEAD.search(text)
    if m:
        for part in re.split(r"\s+(?:PLUS|OR)\s+", m.group(1)):
            name = re.sub(r"[*#§‡]", "", part).strip().lower()
            if len(name) > 3:
                names.append(name)
    for trade in TRADE_NAME.findall(text):
        for t in trade.split(","):
            first = t.strip().split(" ")[0].strip("()#*").lower()   # "Danitol 2.4 EC" → "danitol"
            if len(first) > 3:
                names.append(first)
    return list(dict.fromkeys(names))


def _attribution_ok(step: dict, by_id: dict) -> bool | None:
    """Deterministic check for dose steps that cite only treatment entries (one product per
    chunk): every number must be in the entry of the product named nearest before it.
    None = can't decide (non-treatment citation or no product named) → use the LLM judge."""
    cited = [by_id[c] for c in step["citations"] if c in by_id]
    if not cited or not all(_is_treatment(s["text"]) for s in cited):
        return None
    text = step["text"].lower()
    mentions = sorted((m.start(), s["id"]) for s in cited for n in _product_names(s["text"])
                      for m in re.finditer(re.escape(n), text))
    if not mentions:
        return None
    nums = {s["id"]: _source_numbers(s["text"]) for s in cited}
    for m in NUMBER.finditer(re.sub(r"\bs\d+\b", lambda x: " " * len(x.group(0)), text)):
        before = [sid for pos, sid in mentions if pos < m.start()]
        owner = before[-1] if before else mentions[0][1]
        if m.group(0).replace(",", "") not in nums[owner]:
            return False
    return True


class Advisor:
    def __init__(self, cfg: Config, router: LLMRouter | None = None, embedder: Embedder | None = None,
                 judge_router: LLMRouter | None = None):
        self.cfg = cfg
        self.a = cfg.data["advisor"]
        self.router = router or LLMRouter(cfg)
        # Claim checks run on their own provider list (local by default: a different model
        # family from the cloud generator, and no cloud quota spent twice per answer).
        self.judge_router = judge_router or (LLMRouter(cfg, only=self.a["judge_providers"])
                                             if self.a.get("judge_providers") else self.router)
        self.embedder = embedder or Embedder(cfg)
        self.labels = yaml.safe_load((cfg.root / self.a["labels_file"]).read_text(encoding="utf-8"))["labels"]
        # Only entries that pass contracts/jh_products.schema.json + the scope check; rejected ones are reported.
        self.products, self.supporting_products, self.product_problems = load_products(cfg)
        self.cache_dir = cfg.root / self.a["cache_dir"]
        self.log_path = cfg.root / self.a["log_file"]
        self._log_lock = threading.Lock()
        self.via = "cli"  # who is asking, for usage stats: api | cli | eval | mcp
        col = get_collection(cfg, create=False)
        ids = sorted(col.get(include=[])["ids"])
        self.kb_fingerprint = hashlib.sha256("|".join(ids).encode()).hexdigest()[:16]
        self.kb_size = len(ids)
        self.pest_groups = {m["pest_group"] for m in col.get(include=["metadatas"])["metadatas"]}

    # ----------------------------------------------------------------- public
    def ask(self, question: str, pest_group: str | None = None, via: str | None = None) -> dict:
        """``via`` tags the log line for usage stats (api | cli | eval | mcp); default ``self.via``."""
        return self._log(self._ask(question, pest_group), via)

    def advise(self, label: str, confidence: float, risk: dict | None = None, use_cache: bool = True,
               via: str | None = None) -> dict:
        return self._log(self._advise(label, confidence, risk, use_cache), via)

    def _ask(self, question: str, pest_group: str | None = None) -> dict:
        question = question.strip()
        if not pest_group and self._names_only_excluded_pest(question):
            base = {"type": "question", "question": question}
            return self._finish(base | self._not_found([], reason="The question is about a pest outside this "
                                                       "system's scope (UC IPM's 21 strawberry invertebrates)."))
        where = {"pest_group": pest_group} if pest_group else None
        k = int(self.a["ask_k"])
        if self.a.get("retrieval", "hybrid") == "hybrid":
            pool = routed_search(self.cfg, question, k=k * 3, where=where, embedder=self.embedder)
        else:
            pool = search(self.cfg, question, k=k * 3, where=where, embedder=self.embedder)
        hits = self._balance(pool, k, products_wanted=bool(PRODUCT_INTENT.search(question)))
        base = {"type": "question", "question": question}
        # Gate on dense similarity (keyword-only hits carry score=None).
        best = max((h["score"] for h in hits if h["score"] is not None), default=0.0)
        if not hits or best < float(self.a["min_score"]):
            return self._finish(base | self._not_found(hits))
        sources = self._sources(hits)
        off_list = ", ".join(g.replace("_", " ") for g in self.cfg.scope.get("exclude_pest_groups") or [])
        task = (f"Grower's question: {question}\n(This assistant covers only insects, mites, slugs, "
                "nematodes and other invertebrate pests of strawberry. If the question is not about such "
                "a pest or its damage — e.g. general harvesting, fertilizing, varieties or plant diseases — "
                "set answerable to false."
                + (f" These pests are outside this assistant's scope, so also set answerable to false for "
                   f"them: {off_list}." if off_list else "") + ")")
        out = self._generate(task, sources, verify=self.a.get("verify_claims") == "all")
        if out.get("status") == "answered" and self._only_supporting_cited(out):
            # A general page (e.g. the cultural tips) may support a pest answer but never answer on its own:
            # otherwise irrigation or runner questions got gardening advice (found 2026-10-25).
            out = self._not_found(hits, reason="The answer would rest only on general growing pages, not on pest "
                                               "guidance.", sources=out.get("sources"), llm=out.get("llm"))
        return self._finish(base | out)

    def _only_supporting_cited(self, answer: dict) -> bool:
        """True when every cited source is a supporting-only page (crawl.extra_urls entries with supporting_only)."""
        supporting = {e["url"] for e in self.cfg.crawl.get("extra_urls") or [] if e.get("supporting_only")}
        cited = {c for st in answer.get("steps") or [] for c in st.get("citations", [])}
        urls = {src["url"] for src in answer.get("sources") or [] if src["id"] in cited}
        return bool(urls) and urls <= supporting

    def _advise(self, label: str, confidence: float, risk: dict | None, use_cache: bool) -> dict:
        entry = self.labels.get(label)
        base = {"type": "diagnosis", "diagnosis": {"label": label, "confidence": confidence}}
        if entry is None:
            return self._finish(base | {
                "status": "unknown_label",
                "message": "This diagnosis is not in our knowledge base yet. Please ask an expert.",
                **self._handoff(True, "The photo result is outside what this system covers.")})
        if entry.get("out_of_scope"):
            return self._finish(base | {
                "status": "unknown_label",
                "message": entry.get("message") or (
                    "This looks like a plant disease or another problem, not an insect, mite, slug or "
                    "snail. This system covers invertebrate pests only. Please ask an expert."),
                **self._handoff(True, "The photo suggests a problem outside invertebrate pests.")})
        if entry.get("healthy"):
            return self._finish(base | {"status": "healthy", "message": "No supported pest was recognised in this "
                                        "photo. That does not confirm the plant is healthy: keep monitoring "
                                        "your plants regularly.",
                                        **self._handoff(False, "")})
        group = entry["pest_group"]
        name = entry.get("display_name", group.replace("_", " "))
        base["diagnosis"] |= {"pest_group": group, "display_name": name}
        if confidence < float(self.a["diagnosis_min_confidence"]):
            return self._finish(base | {
                "status": "low_confidence",
                "message": f"The photo might show {name.lower()}, but we are not sure enough to advise. "
                           "Please take another clear photo or have an expert look at the plant.",
                **self._handoff(True, f"Photo confidence {confidence:.0%} is below "
                                      f"{float(self.a['diagnosis_min_confidence']):.0%}.")})
        if group not in self.pest_groups:
            return self._finish(base | self._not_found([]))

        cache_file = self.cache_dir / f"{label}__{self.kb_fingerprint}__{PROMPT_VERSION}.json"
        body = self._read_cache(cache_file) if use_cache else None
        if body is not None:
            body["cached"] = True
        else:
            hits = self._diagnosis_hits(group, name)
            if not hits:
                return self._finish(base | self._not_found([]))
            body = self._generate(f"An AI photo model suggests the grower's plant may have {name.lower()}. This is "
                                  "an unconfirmed prediction: never write that the pest has been identified, "
                                  "found or confirmed; call it possible. Explain what it is, how to confirm it in "
                                  "the field, and how to manage it if confirmed.", self._sources(hits),
                                  verify=self.a.get("verify_claims", "diagnosis") in ("diagnosis", "all"))
            if body["status"] == "answered":
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(json.dumps(body, indent=2, ensure_ascii=False), encoding="utf-8")
            body["cached"] = False
        out = base | body | self._products(group)
        if body.get("status") == "answered":
            # Framing set by code, not left to the LLM: the photo result is a prediction, not a diagnosis.
            # Without an LLM summary (removed by the claim check) a plain sentence that adds no claims follows.
            rest = body.get("summary") or ("Below is what UC IPM guidance says about confirming it in the field "
                                           "and managing it.")
            out["message"] = (f"Possible {name.lower()}: an AI photo prediction, not a confirmed diagnosis. "
                              f"{rest}")
        if risk is not None:
            out["risk"] = risk  # produced by the weather/risk module; passed through unchanged
        return self._finish(out)

    def health(self) -> dict:
        return {"kb_chunks": self.kb_size, "kb_fingerprint": self.kb_fingerprint,
                "llm_providers": self.router.status(),
                "judge_providers": [p["name"] + "@" + p["model"] for p in self.judge_router.providers],
                "labels": len(self.labels), "diagnosis_min_confidence": float(self.a["diagnosis_min_confidence"]),
                "jh_products_configured": sum(len(v) for v in self.products.values()),
                "jh_products_rejected": len(self.product_problems)}

    # ---------------------------------------------------------------- helpers
    def _names_only_excluded_pest(self, question: str) -> bool:
        """True when the question names an off-list pest (scope.exclude_names) and no in-scope pest."""
        words = set(tokens(question))
        names = [set(tokens(n)) for n in self.cfg.scope.get("exclude_names") or []]
        return any(n and n <= words for n in names) and not named_pest_groups(self.cfg, question)

    @staticmethod
    def _balance(pool: list[dict], k: int, products_wanted: bool) -> list[dict]:
        """Top k hits, with at most MAX_TREATMENTS pesticide entries unless the question asks for
        products: one-product-per-chunk entries otherwise crowd out monitoring/cultural text."""
        if products_wanted:
            return pool[:k]
        picked, spare, treatments = [], [], 0
        for h in pool:
            if _is_treatment(h["text"].split("\n\n", 1)[-1]):
                if treatments >= MAX_TREATMENTS:
                    spare.append(h)
                    continue
                treatments += 1
            picked.append(h)
            if len(picked) == k:
                break
        return (picked + spare)[:k]

    def _diagnosis_hits(self, group: str, name: str) -> list[dict]:
        hits, seen = [], set()
        per = int(self.a["per_category"])
        for cat, template in DIAGNOSIS_CATEGORIES.items():
            where = {"$and": [{"pest_group": group}, {"category": cat}]}
            found = search(self.cfg, template.format(name=name), k=per * 3, where=where, embedder=self.embedder)
            # Use strawberry-specific guidance when it exists; general home-garden notes only as a fallback.
            specific = [h for h in found if h["metadata"]["strawberry_specific"]]
            found = specific or found
            for h in found[:per]:
                if h["id"] not in seen:
                    seen.add(h["id"])
                    hits.append(h)
        return hits[: int(self.a["max_sources"])]

    @staticmethod
    def _sources(hits: list[dict]) -> list[dict]:
        out = []
        for i, h in enumerate(hits, 1):
            m = h["metadata"]
            out.append({"id": f"S{i}", "url": m["source_url"], "title": m["source_title"],
                        "source_name": m["source_name"], "section": m["section_path"],
                        "category": m["category"], "pest_group": m["pest_group"], "tier": m["source_tier"],
                        # "" when the page shows no date (contracts: a string, never null)
                        "updated": m.get("updated") or "",
                        "score": h.get("score"), "text": h["text"].split("\n\n", 1)[-1]})
        return out

    def _generate(self, task: str, sources: list[dict], verify: bool = False) -> dict:
        context = "\n\n".join(f"[{s['id']}] {s['title']} — {s['section'] or 'Summary'} ({s['category']})\n{s['text']}"
                              for s in sources)
        messages = [{"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"{task}\n\nSOURCES:\n{context}"}]
        public_sources = [{k: v for k, v in s.items() if k != "text"} | {"excerpt": s["text"][:400]}
                          for s in sources]
        llm_info, issues = None, []
        for attempt in range(2):
            try:
                res = self.router.chat(messages)
            except LLMUnavailable as e:
                return self._sources_only(public_sources, "llm_unavailable", attempts=e.attempts)
            llm_info = {"provider": res["provider"], "model": res["model"], "latency_s": res["latency_s"]}
            try:
                draft = _as_object(parse_json(res["text"]))
            except (ValueError, json.JSONDecodeError):
                issues = ["answer was not valid JSON"]
                messages += [{"role": "assistant", "content": res["text"][:2000]},
                             {"role": "user", "content": "Return only the JSON object described."}]
                continue
            if draft.get("answerable") is False:
                return self._not_found([], reason=str(draft.get("summary") or "")[:300],
                                       sources=public_sources, llm=llm_info)
            answer, issues = self._validate(draft, sources)
            if answer["steps"] or not issues or attempt == 1:
                break
            messages += [{"role": "assistant", "content": res["text"][:4000]},
                         {"role": "user", "content": "Fix these problems and return the full JSON again: "
                                                     + "; ".join(issues[:8])}]
        else:
            return self._sources_only(public_sources, "invalid_llm_output", llm=llm_info, issues=issues)
        claims = None
        # Doses are where a wrong attribution hurts most: always check answers that give
        # chemical/organic steps with numbers, even when general verification is off.
        risky = any(st["category"] in ("chemical_control", "organic_control") and _numbers(st["text"])
                    for st in answer["steps"])
        if verify and answer["steps"]:
            answer, claims = self._check(answer, sources)
        elif risky and self.a.get("verify_claims", "diagnosis") != "off":
            # Live dose answers: a deterministic product/number check when every dose step cites
            # only treatment entries; the slower LLM judge only when that check can't decide.
            by_id = {s["id"]: s for s in sources}
            dose_steps = [st for st in answer["steps"]
                          if st["category"] in ("chemical_control", "organic_control") and _numbers(st["text"])]
            checks = [_attribution_ok(st, by_id) for st in dose_steps]
            if all(c is True for c in checks):
                claims = {"status": "attribution_checked", "steps_checked": len(checks)}
            else:
                answer, claims = self._check(answer, sources)
        if not answer["steps"]:
            # Every step was rejected (by _validate or the claim check): a surviving summary was never checked
            # against a cited step, so it is not shown as an answer (and sources_only is never cached).
            return self._sources_only(public_sources, "invalid_llm_output", llm=llm_info,
                                      issues=issues + ["no advice step survived the checks"],
                                      validation={"ok": False, "issues": issues, "claims": claims})

        cited = {c for s in answer["steps"] for c in s["citations"]}
        used = [s for s in public_sources if s["id"] in cited] or public_sources
        warnings = []
        if any(s["category"] == "chemical_control" for s in answer["steps"]):
            dates = sorted({s["updated"] for s in used if s["category"] == "chemical_control" and s["updated"]})
            warnings.append("Pesticide details come from UC IPM tables"
                            + (f" last updated {', '.join(dates)}" if dates else "")
                            + ". Always follow the current product label and local regulations.")
        needs_expert = any(s["category"] == "chemical_control" for s in answer["steps"])
        return {"status": "answered",
                "message": answer["summary"] or "Here is what the sources say.",
                "summary": answer["summary"], "steps": answer["steps"],
                "confirm_in_field": answer["confirm_in_field"], "warnings": warnings,
                "sources": used, "llm": llm_info,
                "validation": {"ok": not issues, "issues": issues, "claims": claims},
                **self._handoff(needs_expert, "Confirm with a licensed PCA before applying any pesticide."
                                if needs_expert else "")}

    def _check(self, answer: dict, sources: list[dict]) -> tuple[dict, dict]:
        """Claim check; with KB_STEP_REPAIR set (experiment only), one repair pass over the flagged steps and a
        second claim check of the repaired answer, so the usual drop/mark rules still decide what is shown."""
        judged, claims = self._judge(answer, sources)
        if not STEP_REPAIR or claims.get("status") != "checked":
            return judged, claims
        steps = self.verdict_steps(answer["steps"], judged["steps"], claims.get("dropped") or [])
        repaired, info = self.repair_steps(steps, sources, STEP_REPAIR)
        if info["status"] != "repaired":
            return judged, claims | {"repair": info}
        out, second = self._judge(dict(judged, steps=repaired), sources)
        return out, second | {"repair": info, "first_check": claims["verdicts"]}

    @staticmethod
    def verdict_steps(steps: list[dict], judged_steps: list[dict], dropped: list[dict]) -> list[dict]:
        """The original steps with the judge's ``support`` and ``support_note``. ``_judge`` keeps the
        supported/partial/unverified steps in order and lists the unsupported ones (text + reason) in ``dropped``."""
        kept, drops, out = list(judged_steps), list(dropped), []
        for st in steps:
            if kept and kept[0].get("text") == st["text"]:
                j = kept.pop(0)
                out.append(st | {"support": j.get("support") or "unverified", "support_note": j.get("support_note") or ""})
                continue
            d = next((d for d in drops if d.get("text") == st["text"]), None)
            if d is not None:
                drops.remove(d)
                out.append(st | {"support": "unsupported", "support_note": d.get("reason") or ""})
            else:
                out.append(st | {"support": "unverified", "support_note": ""})
        return out

    def repair_steps(self, steps: list[dict], sources: list[dict], mode: str) -> tuple[list[dict], dict]:
        """One writer call over the steps the judge flagged (PLAN #9 experiment): ``rewrite`` sends partial steps
        with their cited text only; ``selfcheck`` sends partial and unsupported steps with the judge's verdict and
        reason. A fixed step keeps its category and citations and must pass ``_validate``; an empty text drops it;
        a missing, malformed or invalid fix keeps the original. Returns the steps without verdict fields."""
        if mode not in ("rewrite", "selfcheck"):
            raise ValueError(f"unknown repair mode {mode!r}")
        flagged = ("partial",) if mode == "rewrite" else ("partial", "unsupported")
        by_id = {s["id"]: s for s in sources}
        clean = [{k: st[k] for k in ("category", "text", "citations")} for st in steps]
        todo = [i for i, st in enumerate(steps) if st.get("support") in flagged]
        info = {"mode": mode, "flagged": len(todo), "rewritten": 0, "same_text": 0, "dropped": 0, "kept_original": 0}
        if not todo:
            return clean, info | {"status": "nothing_to_repair"}
        prefix = "P" if mode == "rewrite" else "F"
        blocks = []
        for n, i in enumerate(todo, 1):
            st = steps[i]
            head = f"{prefix}{n}: {st['text']}"
            if mode == "selfcheck":
                head += f"\nVERDICT: {st['support']}. Reason: {st.get('support_note') or 'none given'}"
            src = "\n".join(f"[{c}] {by_id[c]['text']}" for c in st["citations"] if c in by_id)
            blocks.append(f"{head}\nCITED TEXT:\n{src}")
        try:
            res = self.router.chat([{"role": "system", "content": REWRITE_PROMPT if mode == "rewrite" else SELFCHECK_PROMPT},
                                    {"role": "user", "content": "\n\n---\n\n".join(blocks)}])
            raw = _as_object(parse_json(res["text"])).get("steps")
        except (LLMUnavailable, ValueError, json.JSONDecodeError):
            return clean, info | {"status": "unavailable", "kept_original": len(todo)}
        fixes = {v["id"]: v.get("text") for v in (raw if isinstance(raw, list) else [])
                 if isinstance(v, dict) and isinstance(v.get("id"), str)}
        drop = set()
        for n, i in enumerate(todo, 1):
            new = fixes.get(f"{prefix}{n}")
            if not isinstance(new, str):
                info["kept_original"] += 1
                continue
            new = new.strip()
            if not new:
                drop.add(i)
                info["dropped"] += 1
                continue
            fixed, _ = self._validate({"steps": [clean[i] | {"text": new}]}, sources)
            if not fixed["steps"]:
                info["kept_original"] += 1
            elif new == clean[i]["text"]:
                info["same_text"] += 1
            else:
                clean[i] = fixed["steps"][0]
                info["rewritten"] += 1
        return [st for i, st in enumerate(clean) if i not in drop], info | {"status": "repaired", "model": res["model"]}

    def _judge(self, answer: dict, sources: list[dict]) -> tuple[dict, dict]:
        """Second LLM pass: check each step (and the summary) against its cited source text.

        Unsupported steps are dropped; partial ones are kept and marked; a summary or
        confirm_in_field that is not fully supported is removed. If no LLM is available
        the answer is returned unchanged and marked unverified.
        """
        by_id = {s["id"]: s for s in sources}
        cited_all = sorted({c for st in answer["steps"] for c in st["citations"]}, key=lambda c: int(c[1:]))
        claims = [(f"C{i}", st["text"], st["citations"]) for i, st in enumerate(answer["steps"], 1)]
        # Same ID format for every claim: models drop verdicts for differently named IDs.
        summary_id = confirm_id = None
        if answer["summary"]:
            summary_id = f"C{len(claims) + 1}"
            claims.append((summary_id, answer["summary"], cited_all))
        if answer["confirm_in_field"]:
            confirm_id = f"C{len(claims) + 1}"
            refs = re.findall(r"\bS\d+\b", answer["confirm_in_field"])
            claims.append((confirm_id, answer["confirm_in_field"], [r for r in refs if r in by_id] or cited_all))
        blocks = []
        for cid, text, cites in claims:
            src = "\n".join(f"[{c}] {by_id[c]['text']}" for c in cites if c in by_id)
            blocks.append(f"{cid}: {text}\nCITED TEXT:\n{src}")
        try:
            res = self.judge_router.chat([{"role": "system", "content": JUDGE_PROMPT},
                                    {"role": "user", "content": "\n\n---\n\n".join(blocks)}])
            raw = _as_object(parse_json(res["text"])).get("verdicts")
        except (LLMUnavailable, ValueError, json.JSONDecodeError):
            return answer, {"status": "unverified"}
        # Malformed verdicts (no string "id", not an object) are skipped: those claims count as unverified.
        verdicts = {v["id"]: v for v in (raw if isinstance(raw, list) else [])
                    if isinstance(v, dict) and isinstance(v.get("id"), str)}

        def verdict(cid: str) -> str:
            v = str((verdicts.get(cid) or {}).get("verdict", "unverified")).strip().lower()
            return v if v in ("supported", "partial", "unsupported") else "unverified"

        steps, dropped = [], []
        for (cid, _, _), st in zip(claims, answer["steps"]):
            v = verdict(cid)
            if v == "unsupported":
                dropped.append({"text": st["text"], "reason": str((verdicts.get(cid) or {}).get("reason") or "")})
                continue
            note = str((verdicts.get(cid) or {}).get("reason") or "").strip()
            # The judge's reason tells the reader what the source does not cover.
            steps.append(st | {"support": v} | ({"support_note": _clip(note)} if v == "partial" and note else {}))
        out = dict(answer, steps=steps)
        # Like steps, unverified text is kept; only text the judge rejects is removed.
        if summary_id and verdict(summary_id) in ("partial", "unsupported"):
            out["summary"] = ""
        if confirm_id and verdict(confirm_id) == "unsupported":
            out["confirm_in_field"] = ""
        counts: dict[str, int] = {}
        for cid, _, _ in claims:
            counts[verdict(cid)] = counts.get(verdict(cid), 0) + 1
        return out, {"status": "checked", "judge_model": res["model"], "verdicts": counts, "dropped": dropped,
                     "summary_removed": bool(answer["summary"]) and not out["summary"]}

    def _validate(self, draft: dict, sources: list[dict]) -> tuple[dict, list[str]]:
        by_id = {s["id"]: s for s in sources}
        all_numbers = set().union(*(_source_numbers(s["text"]) for s in sources)) if sources else set()
        issues, steps = [], []
        raw_steps = draft.get("steps") or []
        if not isinstance(raw_steps, list):
            issues.append("steps is not a list")
            raw_steps = []
        for i, step in enumerate(raw_steps, 1):
            if not isinstance(step, dict):
                issues.append(f"step {i} is not an object")
                continue
            text = str(step.get("text", "")).strip()
            raw_cites = step.get("citations") or []
            cites = [raw_cites] if isinstance(raw_cites, str) else \
                [c for c in raw_cites if isinstance(c, str)] if isinstance(raw_cites, list) else []
            valid = [c for c in cites if c in by_id]
            if not text:
                continue
            if not valid:
                issues.append(f"step {i} has no valid citation")
                continue
            cited_numbers = set().union(*(_source_numbers(by_id[c]["text"]) for c in valid))
            missing = sorted(_numbers(text) - cited_numbers)
            if missing:
                issues.append(f"step {i} uses numbers not in its cited sources: {', '.join(missing)}")
                continue
            cat = step.get("category") if step.get("category") in CATEGORIES else "management"
            steps.append({"category": cat, "text": text, "citations": valid})
        summary = str(draft.get("summary") or "").strip()
        bad = sorted(_numbers(summary) - all_numbers)
        if bad:
            issues.append(f"summary uses numbers not in the sources: {', '.join(bad)}")
            summary = ""
        confirm = str(draft.get("confirm_in_field") or "").strip()
        if _numbers(confirm) - all_numbers:
            issues.append("confirm_in_field uses numbers not in the sources")
            confirm = ""
        return {"summary": summary, "steps": steps, "confirm_in_field": confirm}, issues

    def _sources_only(self, public_sources: list[dict], reason: str, **extra) -> dict:
        message = ("Our assistant is busy right now, so here are the most relevant expert sources instead. "
                   "Please try again in a few minutes, or talk to an expert."
                   if reason == "llm_unavailable" else
                   "We could not write a reliable summary, so here are the most relevant expert sources instead.")
        return {"status": "sources_only", "reason": reason, "message": message, "summary": "", "steps": [],
                "sources": public_sources, **extra, **self._handoff(True, message)}

    def _not_found(self, hits: list[dict], reason: str = "", sources: list[dict] | None = None,
                   llm: dict | None = None) -> dict:
        closest = sources[:3] if sources is not None else [
            {"url": h["metadata"]["source_url"], "title": h["metadata"]["source_title"], "score": h.get("score")}
            for h in hits[:3]]
        return {"status": "not_found",
                "message": "Our knowledge base does not cover this question well enough to answer. "
                           "Please ask an expert.",
                "reason": reason, "closest_sources": closest, "llm": llm,
                **self._handoff(True, "No matching guidance in the knowledge base.")}

    def _products(self, group: str) -> dict:
        items = self.products.get(group) or []
        return {"jh_products": items,
                "jh_products_note": "" if items else "JH Biotech product recommendations are pending JH review."}

    def _handoff(self, recommended: bool, reason: str) -> dict:
        return {"talk_to_expert": {"recommended": recommended, "reason": reason,
                                   "contact": " ".join(self.a["expert_contact"].split())}}

    def _finish(self, response: dict) -> dict:
        response["generated_at"] = now_iso()
        response.setdefault("talk_to_expert", self._handoff(False, "")["talk_to_expert"])
        return response

    def _read_cache(self, path) -> dict | None:
        """Cached diagnosis advice, or None when missing, unreadable or not a checked answer with steps."""
        try:
            body = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if not isinstance(body, dict) or body.get("status") != "answered" or not body.get("steps"):
            return None
        for s in body.get("sources") or []:        # advice cached before 2026-11-10 stored a missing date as null
            if isinstance(s, dict) and s.get("updated") is None:
                s["updated"] = ""
        return body

    def _log(self, response: dict, via: str | None = None) -> dict:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        line = {"at": response["generated_at"], "via": via or self.via, "type": response.get("type"),
                "status": response.get("status"),
                "question": response.get("question"), "diagnosis": response.get("diagnosis"),
                "llm": response.get("llm"), "cached": response.get("cached"),
                "sources": [s["url"] for s in response.get("sources", [])]}
        with self._log_lock, open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
        return response
