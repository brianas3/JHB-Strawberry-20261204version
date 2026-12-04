# Design notes

How the knowledge base is built (§1–7), how questions are answered (§8–9), and why these tools (§10). Numbers are from 2026-10-24.

## 1. Data flow

```
config.yaml seeds
   │  crawl.py   robots.txt check · 3 s/host delay · conditional GET · raw HTML saved untouched
   ▼
data/raw/html/<doc_id>.html  + manifest.json (latest state per URL) + fetch_log.jsonl (append-only)
   │  clean.py + parse.py   template-aware extraction · provenance · content hash · doc-level dedup
   ▼
data/clean/docs/<doc_id>.json (+ .md)  + catalog.json + discovered_links.json
   │  chunk.py   section-aware packing · context header · cross-document dedup · deterministic IDs
   ▼
data/chunks/chunks.jsonl
   │  store.py   bge-base-en-v1.5 embeddings · sync (add new / delete stale / skip unchanged)
   ▼
vectordb/ (ChromaDB collection strawberry_invertebrates__baai-bge-base-en-v1-5)  →  data/export/
```

Each stage reads only the previous stage's files, so any stage can be re-run and inspected on its own.

## 2. Crawl boundaries

| Seed | Tier | Followed links |
|---|---|---|
| `ipm.ucanr.edu/home-and-landscape/strawberry/` | `primary` | only the anchors under the **Invertebrates** heading (21 Pest Notes pages) |
| `ipm.ucanr.edu/agriculture/strawberry/` (Pest Management Guidelines: Strawberry, UC ANR Pub. 3468) | `supplementary` | only anchors under **Invertebrates** (19 pests + "Relative Toxicities" table) and **Nematodes** (1) |

- Links are taken from a heading up to the next heading of the same or higher level. "Plant Diseases", "Weeds", cultural-practice pages and abiotic disorders are therefore never followed.
- Depth is 1: detail pages are fetched, but their own links are only recorded in `data/clean/discovered_links.json`.
- Only `ipm.ucanr.edu` is allowed, and robots.txt is enforced. `/PDF/` is disallowed there, so the PDF versions of Pest Notes are skipped; the same text is on the HTML pages.
- Manually approved additional pages go in `crawl.extra_urls`. They pass through the same robots.txt and domain checks, so add their domain to `allowed_domains`. Unknown layouts use the generic `<main>` extractor.
- Seeds are re-checked on every run so newly listed pests are discovered. Detail pages are reused for `refetch_after_days` (7) unless `--refresh` is passed, and then re-requested with `If-None-Match` / `If-Modified-Since`.
- Pages no longer linked from a seed keep their raw copy, but the manifest marks them `currently_linked: false`.

## 3. Cleaned document schema (`data/clean/docs/<doc_id>.json`)

The schema follows what the pages actually contain. Two templates were found, Pest Notes (`div.content-body`) and PMG (`div.col-md-12.col-lg-10`), plus a generic fallback for the toxicity table page. Missing fields are `null`/empty, never inferred.

| Field | Notes |
|---|---|
| `doc_id` | `<seed>__<url slug>`, e.g. `pmg__lygus-bug` |
| `url`, `final_url`, `source_domain` | canonical URL (lower-case host, no query/fragment, trailing slash) |
| `source_name`, `source_tier`, `publisher`, `seed`, `discovered_from`, `link_text`, `currently_linked` | provenance |
| `title`, `pest_name` | page `<h1>` |
| `pest_group` | cross-source key from `config.yaml → pest_groups` (e.g. `pmg__beet-armyworm` and `pestnotes__armyworms` → `armyworms`); otherwise the slug |
| `scientific_name` | only from the Pest Notes header box (5 pages) |
| `strawberry_specific` | `true` for PMG pages and Pest Notes titled "Strawberry …" |
| `dates` | `updated` (YYYY-MM) plus the raw strings; PMG also has `text_updated` and `treatment_table_updated` |
| `publication`, `authors`, `acknowledgements` | from the publication box / PMG `<aside>` |
| `sections[]` | `{heading_path: [h2, h3, …], category, blocks: [{type, text, …}]}` in page order |
| block `type` | `paragraph`, `list` (nested `- ` bullets), `table` (`caption`, `rows`), `treatment`, `table_note`, `note` |
| `treatments[]` | structured PMG treatment-table rows: `label`, `group` (e.g. "ORGANIC OPTIONS", "PREPLANT FUMIGATION"), `active_ingredient` (combinations joined with `PLUS`/`OR`), `products[]` (`trade_name`, amount, REI, PHI), `mode_of_action`, `comments` |
| `references[]` | Pest Notes "References" (kept, not embedded) |
| `notices[]` | page disclaimers (e.g. "pesticide information may become out of date") |
| `outbound_links[]` | links found in the content (not crawled) |
| `fetched_at`, `raw_path`, `raw_sha256`, `content_sha256`, `cleaned_at`, `previous_content_sha256`, `duplicate_of`, `alias_urls` | update tracking and dedup |

**Removed as page chrome:** navigation, "On this page" menus, share icons, breadcrumbs, images and photo-credit captions, the "Resources" link list, the publication box (moved into metadata), buttons, scripts, and the footer.

### Information categories

Assigned from the page's own headings, deepest heading first (`parse.CATEGORY_RULES`):

`identification` · `life_cycle` · `damage` · `monitoring` · `biological_control` · `cultural_control` · `organic_control` · `chemical_control` · `management` (general management text before a sub-heading, Pest Notes "Solutions") · `overview` ("Quick Tips"/"In Brief" summaries and introductions).

Every PMG treatment table and its notes is `chemical_control`, even when the page places it under "Monitoring and Treatment Decisions".

## 4. Chunking strategy

- **Section-bounded:** a chunk never spans two headings or two categories. The category metadata is therefore exact, and filters like `category=monitoring` are reliable.
- **Block packing:** whole paragraphs, lists, treatment entries and table rows are packed up to `target_words` (220). Oversized blocks are split at sentence (prose) or line (lists/treatments) boundaries. A chunk body never exceeds `max_words` (320 ≈ 450 tokens, under bge's 512-token limit). Prose splits repeat up to `overlap_words` (40) of trailing sentences. A tail under `min_words` (25) merges into the previous chunk.
- **Tables:** each row is rendered as `column label: value; …` text, so it survives embedding. The caption is repeated if rows spill into another chunk. Table keys and footnotes stay next to their table.
- **Context header:** the embedded text is `"<pest> (<scientific name>) — <source>\nSection: <h2 > h3>\n\n<body>"`, so a chunk retrieved alone still says which pest and which advice it is.
- **One product per chunk:** every PMG treatment entry (product, rate, REI/PHI, mode of action, comments) is its own chunk, so a citation points at exactly one product. Packing several entries together let a model attach one product's timing to another, and a claim check cannot catch that when both sit in the cited text.
- **Scope filter** (`config.yaml → scope`, `chunk.in_scope`): documents of `exclude_pest_groups` (whiteflies, saltmarsh caterpillar, vinegar fly: not on the 21-pest list) and the listed sections of in-scope pages (the cultural-tips page's weed, fertilizing, planting-date and harvest sections) are not chunked. Their raw and cleaned files stay for provenance. `verify` checks that no chunk comes from an excluded group.
- **Result:** 481 chunks from 40 documents, median 101 words (7–285).

## 5. Deduplication and update tracking

| Level | Rule |
|---|---|
| URL | canonicalised before fetching, so `/aphids` and `/aphids/` are the same page |
| Document | identical `content_sha256` across URLs → the later doc gets `duplicate_of` and is not chunked; the kept doc lists `alias_urls` (none occur in the current data) |
| Chunk | identical normalised body text across documents → stored **once**. `also_found_in` lists every other source URL and `n_sources` counts them. If the sources are different pests, `pest_group="multiple"` and `pest_groups="a,b,…"` |

Currently there are 5 shared chunks: the PMG "Not all registered pesticides are listed…" intro (18 pages) and four variants of the REI/PHI footnotes. Treatment entries are deduplicated only within the same pest, because the same product listed for two pests is two different recommendations, and a `pest_group` filter must still find it. Similar but non-identical text is never merged.

**Change handling:**
- `chunk_id = sha256(doc_id | section_path | body_hash)[:24]` is deterministic.
- The vector-store sync compares chunk IDs and a hash of the embedded text. New or changed chunks are embedded. Chunks from changed or removed content are deleted. Metadata-only differences are updated without re-embedding. Unchanged chunks are untouched, including their original `ingested_at`.
- Raw page changes are logged (`fetched_changed` in `fetch_log.jsonl`), and cleaned content changes record `previous_content_sha256`.
- Changing the embedding model creates a new collection (the name includes the model slug), so vectors from different models never mix.

## 6. Chunk metadata in ChromaDB

All values are scalars, as Chroma requires; lists are stored as delimited strings.

`chunk_id, doc_id, source_url, source_title, source_name, source_tier, source_domain, publisher, publication, crop, pest_name, pest_group, pest_groups, scientific_name, strawberry_specific, mentions_strawberry, category, section_path, section_index, chunk_index, n_words, updated, fetched_at, ingested_at, content_hash, doc_content_hash, text_hash, also_found_in, n_sources, embedding_model`

The collection metadata records `embedding_model` and `query_instruction`.

## 7. Embedding model

`BAAI/bge-base-en-v1.5` (768-d, cosine on normalised vectors). Queries use the BGE prefix `"Represent this sentence for searching relevant passages: "`; documents don't.

To switch models, set `embedding.model` in `config.yaml` (or `KB_EMBEDDING_MODEL=...`) and adjust `query_instruction`. Run `python -m kb index` to build the new collection, then `python -m kb eval` to compare. Larger options include `BAAI/bge-large-en-v1.5`; smaller and faster is `BAAI/bge-small-en-v1.5`.

## 8. Retrieval for questions: hybrid + rerank (`kb/hybrid.py`)

1. **Dense:** top 30 by cosine similarity, from ChromaDB.
2. **BM25:** top 30 by keyword score over `chunks.jsonl`, built in memory with light stemming. It catches grower wording that embeddings miss ("frothy", "honeydew").
3. **Fusion:** reciprocal rank fusion (`1/(60+rank)`; `bm25_weight` 1.0).
4. **Rerank:** the top 20 fused hits are re-ordered by the cross-encoder `BAAI/bge-reranker-base`, which reads query and chunk together. That takes about 1–3 s on CPU. `KB_RERANKER=none` turns it off.

`score` stays the dense cosine, so the `min_score` gate keeps its meaning. A keyword-only hit has `score: None`.

Diagnosis retrieval does not use this path. It filters by `pest_group` and takes 2 chunks from each of 7 categories (identification, damage, life cycle, monitoring, cultural, biological, chemical control).

**How settings were chosen.** A setting is chosen on the dev queries, then confirmed **once** on the held-out queries. It is kept only if held-out does not get worse:

| Change | Dev | Held-out | Kept? |
|---|---|---|---|
| Hybrid instead of dense | top-5 0.90 → 0.97 | top-5 0.75 → 0.96 | yes |
| BM25 weight 3.0 | MRR 0.90 → 0.93 | top-5 0.96 → 0.92 | **no** |
| Cross-encoder rerank (`bge-reranker-base`; `ms-marco-MiniLM-L-6-v2` was weaker on dev) | rank 1: 0.86 → 0.90, top-5 0.97 → 1.00 | rank 1: 0.63 → 0.67, MRR 0.73 → 0.77, top-5 unchanged. Side effect in the answer eval: one held-out question ("organic growers vs slugs") loses its organic-control passage, 12/12 → 11/12 expected category | yes |
| Named-pest routing (`route_named_pests`; 2026-10-24, after e2e E7) | no change (rank 1 0.862, top-5 0.931, MRR 0.886) | held-out #1: no change. Fresh held-out #2 (24 queries, written before the run): rank 1 0.79 → 1.00, top-5 0.96 → 1.00, MRR 0.88 → 1.00. Answer eval (1 run each): unchanged counts | yes |

**Named-pest routing** (`routed_search`). The cross-encoder confuses pests with similar names: for "How do I control wireworms in strawberries?" it ranked cutworm and corn-earworm passages above the wireworm page, which then fell out of the 6 sources, and the LLM rightly declined. Now, when a question contains a pest's UC IPM page title (all its words, with "strawberry" and generic words like "mite" or "beetle" not counted alone), up to 4 of that pest's best passages go first. The names come only from the page titles in the index. Held-out #2 was written by the assistant, who knew the mechanism, so its gain is likely optimistic.

A synonym list ("woodlice" → pillbugs) was considered and rejected. Its examples came from held-out misses, so using it would have meant tuning on the held-out set.

## 9. Answer layer (`kb/advisor.py`, `kb/llm.py`)

The LLM only writes. Everything that decides what may be said is code or data:

| Step | Rule |
|---|---|
| Label gates | Unknown label → expert; `strawberry_healthy` → reassure; confidence < `advisor.diagnosis_min_confidence` → expert. That value is the vision model card's τ, **0.1981** since 2026-10-25 (BioCLIP 2 run K2; `config.yaml`; was a 0.6 placeholder before 2026-10-24). A vision response with `unfamiliar: true` (familiarity gate) → `low_confidence`, expert, no advice, no risk call; with τ this low, the familiarity gate is what catches odd photos |
| Off-topic gate | Best dense score < `min_score` 0.45, **or** the LLM's own `answerable: false`. Similarity alone cannot separate in- from out-of-scope ("powdery mildew" scores 0.67) |
| Balanced context | Questions get at most 2 pesticide entries unless they ask about products, so one-product chunks don't crowd out monitoring and cultural advice |
| Validation | Each step must cite a retrieved source (`S1`…), and each number in it, including spelled-out ones, must appear in that source. Otherwise the step is dropped |
| Claim check | A second LLM (`qwen2.5:14b`) rates each step against its cited text. Unsupported steps are dropped. Partial steps are kept with `support: partial` and the judge's reason in `support_note`. Products and species are judged separately: a rate or trait moved to another one counts as unsupported. A 7B judge was tried and rejected because it dropped correct steps |
| Dose answers | Deterministic check first: every number must be in the entry of the product named just before it, which works because each product is its own chunk. The LLM judge runs only if that check can't decide |
| Products | Only from `jh_products.yaml` (reviewed by JH). The LLM never picks or invents products, rates or timings |
| Fallback | No provider available → `sources_only`: excerpts + "try again" + expert contact, never an error |
| Cache | Diagnosis advice is cached per label, keyed by the KB fingerprint and `PROMPT_VERSION` |

## 10. Technology choices

| Component | Choice | Why |
|---|---|---|
| Vector DB | ChromaDB, local `PersistentClient` | No server, account or key. Stores text, metadata and vectors together, filters with `where`, persists to `vectordb/`. FAISS has no metadata store. Supabase/pgvector needs an account, credentials and migrations, more than about 500 chunks need; it can bulk-load `data/export/` later |
| Embeddings | `BAAI/bge-base-en-v1.5` | Free, local, strong English retrieval for its size (110M, 768-d), CPU-friendly (the corpus embeds in about 1 min) |
| Reranker | `BAAI/bge-reranker-base` | Best on the dev queries, confirmed on held-out (§8) |
| Keyword search | Own BM25 (about 50 lines) | A few hundred chunks; no extra dependency |
| LLM | OpenRouter free → Groq free → own Ollama (`qwen2.5:7b` live, `qwen2.5:14b` for cached advice and the judge) | Cloud first by the user's choice. The local model has no quota and keeps the service up |
| API | FastAPI + MCP (`mcp` 2.x) mounted at `/mcp/` | One process serves the UI, partners and agent tools |
| Crawling | `requests` + BeautifulSoup/lxml | Two known templates; a crawler framework isn't needed |
