"""iNaturalist collector: open-licensed, research-grade photos of the pests UC IPM names for strawberry.

    python -m sv collect-inat              # first run: fill every class up to inat.max_per_class
    python -m sv collect-inat --update     # later runs: only observations newer than the last run

Writes data/inat/photos.jsonl (one row per photo, with license and attribution),
data/inat/taxa.json (name → taxon cache) and data/inat/state.json (newest
observation id per class), and downloads photos to data/raw/inat/<photo_id>.jpg.

Rules kept here:
* only research-grade observations, only the licenses in config (cc0, cc-by, cc-by-nc;
  `commercial_ok` marks the first two);
* 'core' taxa (species UC IPM names) are filled first, round-robin so no single species
  dominates; 'extended' taxa only top a class up to its cap (`max_photos` per class overrides
  inat.max_per_class);
* `needs_id_core: true` (whiteflies only): when research-grade photos of the core species run out,
  needs-ID observations of those species fill the rest. They carry label_status=needs_id, and
  `sv split` lets them into train only (never val/test);
* caterpillar classes keep only observations annotated Life Stage = Larva;
* a separate "context" pass keeps observations whose description mentions strawberry
  (research or needs-ID grade; "casual" observations have no community check). They are reserved for the strawberry-context test set.
API etiquette: one request per `request_interval_s` (~55/min, under iNat's 60/min guidance),
a descriptive User-Agent, and photos come from the iNaturalist Open Data bucket.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .common import DATA, append_jsonl, log, read_jsonl

API = "https://api.inaturalist.org/v1"
LIFE_STAGE_TERM, LARVA = 1, 6
# iNaturalist "Life Stage" annotation values (GET /v1/controlled_terms, checked 2026-10-24)
STAGE_IDS = {"adult": 2, "teneral": 3, "pupa": 4, "nymph": 5, "larva": 6, "egg": 7, "juvenile": 8, "subimago": 16}
STAGE_NAMES = {2: "adult", 3: "adult", 4: "pupa", 5: "nymph", 6: "larva", 7: "egg", 8: "juvenile", 16: "adult"}
INAT = DATA / "inat"
RAW = DATA / "raw" / "inat"


class Client:
    def __init__(self, cfg: dict):
        c = cfg["inat"]
        self.ua = c["user_agent"]
        self.interval = float(c["request_interval_s"])
        self._last = 0.0
        self.calls = 0

    def get(self, path: str, **params) -> dict:
        url = f"{API}/{path}?{urllib.parse.urlencode(params)}"
        for attempt in range(5):
            wait = self._last + self.interval - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            self.calls += 1
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": self.ua}),
                                            timeout=60) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503, 504):
                    time.sleep(min(60, 5 * 2 ** attempt))
                    continue
                raise
            except (urllib.error.URLError, TimeoutError):
                time.sleep(min(60, 5 * 2 ** attempt))
        raise RuntimeError(f"iNaturalist request kept failing: {path}")


def resolve_taxa(client: Client, names: list[str]) -> dict[str, dict]:
    cache_path = INAT / "taxa.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    for name in names:
        if name in cache:
            continue
        res = client.get("taxa", q=name, per_page=10)["results"]
        exact = [t for t in res if t["name"].lower() == name.lower() and t.get("is_active", True)]
        if not exact:
            raise ValueError(f"no exact iNaturalist taxon for {name!r}: {[t['name'] for t in res[:5]]}")
        t = exact[0]
        cache[name] = {"id": t["id"], "name": t["name"], "rank": t["rank"]}
    INAT.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, indent=1, ensure_ascii=False))
    return cache


def _pages(client: Client, base: dict, newer_than: int | None = None):
    """Observations newest first (stable id cursor), or only those newer than an id."""
    cursor = None
    while True:
        params = dict(base, per_page=200, order_by="id", order="desc" if newer_than is None else "asc")
        if newer_than is not None:
            params["id_above"] = cursor or newer_than
        elif cursor:
            params["id_below"] = cursor
        results = client.get("observations", **params)["results"]
        if not results:
            return
        yield results
        cursor = results[-1]["id"]
        if len(results) < 200:
            return


def life_stage(obs: dict) -> str:
    """The observation's Life Stage annotation ("" when nobody annotated it)."""
    for a in obs.get("annotations") or []:
        if a.get("controlled_attribute_id") == LIFE_STAGE_TERM:
            return STAGE_NAMES.get(a.get("controlled_value_id"), "")
    return ""


def _rows(obs: dict, label: str, tier: str, cfg: dict, per_obs: int, context: bool) -> list[dict]:
    c = cfg["inat"]
    out = []
    for p in obs.get("photos", []):
        lic = (p.get("license_code") or "").lower()
        if lic not in c["licenses"]:
            continue
        out.append({
            "photo_id": p["id"], "obs_id": obs["id"], "label": label, "tier": tier,
            "taxon": (obs.get("taxon") or {}).get("name"), "taxon_rank": (obs.get("taxon") or {}).get("rank"),
            "license": lic, "commercial_ok": lic in c["commercial_ok_licenses"],
            "attribution": p.get("attribution", ""), "observer": (obs.get("user") or {}).get("login"),
            "observer_id": (obs.get("user") or {}).get("id"), "observed_on": obs.get("observed_on"),
            "quality_grade": obs.get("quality_grade"), "obs_url": obs.get("uri"),
            "photo_url": p["url"].replace("/square.", f"/{c['photo_size']}."), "context": context,
            "life_stage": life_stage(obs),
        })
        if len(out) >= per_obs:
            break
    return out


class _ClassBatch:
    """New photo rows for one class. Context rows don't count against the class cap (`room`)."""

    def __init__(self, label: str, cfg: dict, seen_obs: set, room: int, newest: int):
        self.label, self.cfg, self.seen, self.room, self.newest = label, cfg, seen_obs, room, newest
        self.rows: list[dict] = []
        self.n_train = 0

    @property
    def full(self) -> bool:
        return self.n_train >= self.room

    def take(self, results: list[dict], tier: str, per_obs: int) -> None:
        context = tier == "context"
        for obs in results:
            self.newest = max(self.newest, obs["id"])
            if (self.label, obs["id"]) in self.seen or (not context and self.full):
                continue
            rows = _rows(obs, self.label, tier, self.cfg, per_obs, context=context)
            if rows:
                self.seen.add((self.label, obs["id"]))
                self.rows.extend(rows)
                if not context:
                    self.n_train += len(rows)


def collect(cfg: dict, update: bool = False, max_new_per_class: int = 200, download: bool = True,
            only: list[str] | None = None) -> dict:
    client = Client(cfg)
    photos_path = INAT / "photos.jsonl"
    existing = read_jsonl(photos_path)
    seen_obs = {(r["label"], r["obs_id"]) for r in existing}
    state_path = INAT / "state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    names = sorted({n for c in cfg["classes"].values() for n in c.get("core", []) + c.get("extended", [])})
    taxa = resolve_taxa(client, names)
    summary = {}
    for label, spec in cfg["classes"].items():
        if only and label not in only:
            continue
        have = sum(1 for r in existing if r["label"] == label and not r["context"])
        cap = have + max_new_per_class if update else int(spec.get("max_photos", cfg["inat"]["max_per_class"]))
        per_obs = int(spec.get("photos_per_obs", 1))
        extra = {"term_id": LIFE_STAGE_TERM, "term_value_id": LARVA} if spec.get("life_stage") == "larva" else {}
        base = dict(quality_grade=cfg["inat"]["quality_grade"], photos="true",
                    photo_license=",".join(cfg["inat"]["licenses"]), **extra)
        newer = state.get(label) if update else None
        acc = _ClassBatch(label, cfg, seen_obs, room=cap - have, newest=newer or 0)

        # 1. strawberry-context pass first, so these observations are reserved for the context test set.
        #    Description mentions strawberry; research or needs-ID grade. Skipped for the healthy class, where every
        #    photo is a strawberry plant and the word carries no extra signal.
        if label != "strawberry_healthy":
            ids = ",".join(str(taxa[n]["id"]) for n in spec.get("core", []) + spec.get("extended", []))
            ctx_base = dict(taxon_id=ids, photos="true", photo_license=",".join(cfg["inat"]["licenses"]),
                            q=cfg["context_query"], search_on="description", quality_grade="research,needs_id",
                            **extra)
            for page in _pages(client, ctx_base, newer):
                acc.take(page, "context", per_obs=4)

        # 2a. many-taxa classes (e.g. other invertebrates): an equal quota per taxon, so the first taxa
        #     can't fill the class on their own.
        if spec.get("per_taxon_max"):
            for n in spec.get("core", []):
                sub = _ClassBatch(label, cfg, seen_obs, room=int(spec["per_taxon_max"]), newest=acc.newest)
                for page in _pages(client, dict(base, taxon_id=taxa[n]["id"]), newer):
                    sub.take(page, "core", per_obs)
                    if sub.full:
                        break
                acc.rows.extend(sub.rows)
                acc.n_train += sub.n_train
                acc.newest = max(acc.newest, sub.newest)
            core = []
        else:
            # 2b. core species round-robin, then extended taxa to top up
            core = [_pages(client, dict(base, taxon_id=taxa[n]["id"]), newer) for n in spec.get("core", [])]
        while core and not acc.full:
            for gen in list(core):
                page = next(gen, None)
                if page is None:
                    core.remove(gen)
                else:
                    acc.take(page, "core", per_obs)
        for n in spec.get("extended", []) if not spec.get("per_taxon_max") else []:
            if acc.full:
                break
            for page in _pages(client, dict(base, taxon_id=taxa[n]["id"]), newer):
                acc.take(page, "extended", per_obs)
                if acc.full:
                    break
        # 3. needs-ID observations of the core species (train only, see `sv split`)
        if spec.get("needs_id_core") and not acc.full:
            core = [_pages(client, dict(base, taxon_id=taxa[n]["id"], quality_grade="needs_id"), newer)
                    for n in spec.get("core", [])]
            while core and not acc.full:
                for gen in list(core):
                    page = next(gen, None)
                    if page is None:
                        core.remove(gen)
                    else:
                        acc.take(page, "core", per_obs)
        # 4. life-stage top-up (e.g. lygus nymphs, spittlebug nymphs in their foam): field photos show these stages,
        #    while research-grade observations are mostly adults. Their own quota, on top of the class cap.
        for stage, n in (spec.get("stage_topup") or {}).items():
            sub = _ClassBatch(label, cfg, seen_obs, room=int(n), newest=acc.newest)
            sbase = dict(base, term_id=LIFE_STAGE_TERM, term_value_id=STAGE_IDS[stage])
            # Core species and extended taxa: nymphs are often identified only to genus (Lygus nymphs: 0 research-grade
            # observations at species level, 109 at genus level, 2026-10-24).
            gens = [_pages(client, dict(sbase, taxon_id=taxa[t]["id"]), newer)
                    for t in spec.get("core", []) + spec.get("extended", [])]
            while gens and not sub.full:
                for gen in list(gens):
                    page = next(gen, None)
                    if page is None:
                        gens.remove(gen)
                    else:
                        sub.take(page, "core", per_obs)
            acc.rows.extend(sub.rows)
            acc.newest = max(acc.newest, sub.newest)
        new_rows, newest = acc.rows, acc.newest
        append_jsonl(photos_path, new_rows)
        state[label] = max(newest, state.get(label) or 0)
        state_path.write_text(json.dumps(state, indent=1))
        summary[label] = {"new_photos": len(new_rows), "context_photos": sum(r["context"] for r in new_rows)}
        log.info("%s: %s", label, summary[label])
    if download:
        summary["_download"] = download_photos()
    summary["_api_calls"] = client.calls
    return summary


def collect_host_context(cfg: dict, download: bool = True) -> dict:
    """Context photos from observations whose host-plant observation field is strawberry (config inat.host_context).
    Like the description pass, they are reserved for test_context and count only after a visual review."""
    hc = cfg["inat"].get("host_context") or {}
    client = Client(cfg)
    photos_path = INAT / "photos.jsonl"
    seen_obs = {(r["label"], r["obs_id"]) for r in read_jsonl(photos_path)}
    names = sorted({n for c in cfg["classes"].values() for n in c.get("core", []) + c.get("extended", [])})
    taxa = resolve_taxa(client, names)
    summary = {}
    for label, spec in cfg["classes"].items():
        if label in hc.get("skip_classes", []):
            continue
        ids = ",".join(str(taxa[n]["id"]) for n in spec.get("core", []) + spec.get("extended", []))
        acc = _ClassBatch(label, cfg, seen_obs, room=0, newest=0)
        for field in hc.get("fields", []):
            for value in hc.get("host_taxon_ids", []):
                q = {"taxon_id": ids, "photos": "true", "photo_license": ",".join(cfg["inat"]["licenses"]),
                     "quality_grade": "research,needs_id", f"field:{field}": value}
                for page in _pages(client, q):
                    acc.take(page, "context", per_obs=4)
        append_jsonl(photos_path, acc.rows)
        summary[label] = len(acc.rows)
    if download:
        summary["_download"] = download_photos()
    summary["_api_calls"] = client.calls
    return summary


def fetch_annotations(cfg: dict) -> dict:
    """Life stage of every collected observation → data/inat/annotations.json ({obs_id: stage or ""})."""
    client = Client(cfg)
    path = INAT / "annotations.json"
    have = json.loads(path.read_text()) if path.exists() else {}
    todo = sorted({str(r["obs_id"]) for r in read_jsonl(INAT / "photos.jsonl")} - set(have))
    for i in range(0, len(todo), 200):
        ids = todo[i:i + 200]
        got = {str(o["id"]): life_stage(o) for o in client.get("observations", id=",".join(ids), per_page=200)["results"]}
        have.update({oid: got.get(oid, "") for oid in ids})
        path.write_text(json.dumps(have))
    counts: dict = {}
    for v in have.values():
        counts[v or "unknown"] = counts.get(v or "unknown", 0) + 1
    return {"observations": len(have), "stages": counts, "_api_calls": client.calls}


def _fetch(row: dict, size: str | None = None) -> str:
    """Download one photo. size=None → the collected size into data/raw/inat; e.g. "large" (1024 px) → data/raw/inat_large."""
    dest = (RAW if size is None else DATA / "raw" / f"inat_{size}") / f"{row['photo_id']}.jpg"
    if dest.exists() and dest.stat().st_size > 0:
        return "exists"
    url = row["photo_url"] if size is None else re.sub(r"/(square|small|medium|large|original)\.", f"/{size}.",
                                                         row["photo_url"])
    tmp = dest.with_suffix(".part")
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "nccu-capstone-strawberry-vision/0.1"})
            with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
                f.write(r.read())
            tmp.replace(dest)
            return "downloaded"
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(2 * (attempt + 1))
    return "failed"


def download_photos(workers: int = 16, size: str | None = None, only_photo_ids: set | None = None) -> dict:
    """size: another iNaturalist size ("large" = 1024 px long side) into data/raw/inat_<size>/ (same photo ids)."""
    (RAW if size is None else DATA / "raw" / f"inat_{size}").mkdir(parents=True, exist_ok=True)
    rows = {r["photo_id"]: r for r in read_jsonl(INAT / "photos.jsonl")
            if only_photo_ids is None or str(r["photo_id"]) in only_photo_ids}
    with ThreadPoolExecutor(workers) as ex:
        results = list(ex.map(lambda r: _fetch(r, size), rows.values()))
    out = {k: results.count(k) for k in ("downloaded", "exists", "failed")}
    log.info("photos: %s", out)
    return out


def photo_path(photo_id, size: str | None = None) -> Path:
    return (RAW if size is None else DATA / "raw" / f"inat_{size}") / f"{photo_id}.jpg"
