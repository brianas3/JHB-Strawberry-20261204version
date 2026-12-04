"""Controlled crawler: seed pages → selected sections → pest detail pages.

Only links inside the configured headings of each seed page are followed, and
only one level deep. Every fetch honours robots.txt, a fixed per-host delay and
conditional requests (ETag / Last-Modified). Raw HTML is stored untouched in
``data/raw/html/<doc_id>.html``; ``manifest.json`` holds the latest state per
URL and ``fetch_log.jsonl`` is an append-only history of every request.
"""
from __future__ import annotations

import hashlib
import json
import logging
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from .config import Config

log = logging.getLogger(__name__)

HEADING_TAGS = ["h1", "h2", "h3", "h4", "h5", "h6"]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def canonical_url(url: str) -> str:
    """Normalise a URL: lowercase host, drop query/fragment, add a trailing slash
    to extension-less paths (UC IPM serves both forms of the same page)."""
    parts = urlsplit(url)
    path = parts.path or "/"
    last = path.rsplit("/", 1)[-1]
    if last and "." not in last:
        path += "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, "", ""))


def doc_id_for(prefix: str, url: str) -> str:
    slug = urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1].lower()
    return f"{prefix}__{slug}"


def section_links(html: str, base_url: str, headings: list[str]) -> list[tuple[str, str]]:
    """Return (url, anchor text) for links between each named heading and the
    next heading of the same or higher level."""
    soup = BeautifulSoup(html, "lxml")
    found: list[tuple[str, str]] = []
    wanted = {h.strip().lower() for h in headings}
    for h in soup.find_all(HEADING_TAGS):
        if h.get_text(" ", strip=True).lower() not in wanted:
            continue
        level = int(h.name[1])
        for el in h.find_all_next():
            if el.name in HEADING_TAGS and int(el.name[1]) <= level:
                break
            if el.name == "a" and el.get("href"):
                found.append((urljoin(base_url, el["href"]), el.get_text(" ", strip=True)))
    seen, out = set(), []
    for url, text in found:
        c = canonical_url(url)
        if c not in seen:
            seen.add(c)
            out.append((c, text))
    return out


class Fetcher:
    def __init__(self, cfg: Config):
        c = cfg.crawl
        self.delay = float(c["delay_seconds"])
        self.timeout = float(c["timeout_seconds"])
        self.retries = int(c["max_retries"])
        self.allowed = set(c["allowed_domains"])
        self.session = requests.Session()
        self.session.headers["User-Agent"] = c["user_agent"]
        self._robots: dict[str, RobotFileParser] = {}
        self._last: dict[str, float] = {}

    def _wait(self, host: str) -> None:
        elapsed = time.monotonic() - self._last.get(host, 0.0)
        if elapsed < self.delay:
            time.sleep(self.delay - elapsed)
        self._last[host] = time.monotonic()

    def allowed_by_robots(self, url: str) -> bool:
        parts = urlsplit(url)
        host = parts.netloc
        if host not in self._robots:
            rp = RobotFileParser()
            robots_url = f"{parts.scheme}://{host}/robots.txt"
            self._wait(host)
            r = self.session.get(robots_url, timeout=self.timeout)
            if r.status_code >= 400:
                rp.parse([])  # no robots.txt → everything allowed
            else:
                rp.parse(r.text.splitlines())
            self._robots[host] = rp
        return self._robots[host].can_fetch(self.session.headers["User-Agent"], url)

    def in_scope(self, url: str) -> bool:
        return urlsplit(url).netloc in self.allowed

    def get(self, url: str, etag: str | None = None, last_modified: str | None = None):
        headers = {}
        if etag:
            headers["If-None-Match"] = etag
        if last_modified:
            headers["If-Modified-Since"] = last_modified
        host = urlsplit(url).netloc
        for attempt in range(self.retries + 1):
            self._wait(host)
            try:
                r = self.session.get(url, headers=headers, timeout=self.timeout)
            except requests.RequestException as e:
                if attempt == self.retries:
                    raise
                log.warning("retrying %s after error: %s", url, e)
                continue
            if r.status_code in (429, 500, 502, 503, 504) and attempt < self.retries:
                time.sleep(self.delay * (attempt + 2))
                continue
            return r
        return r


class RawStore:
    """data/raw/{html/, manifest.json, fetch_log.jsonl}"""

    def __init__(self, raw_dir: Path):
        self.dir = raw_dir
        self.html_dir = raw_dir / "html"
        self.html_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_path = raw_dir / "manifest.json"
        self.log_path = raw_dir / "fetch_log.jsonl"
        self.manifest: dict[str, dict] = {}
        if self.manifest_path.exists():
            self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def save_manifest(self) -> None:
        tmp = self.manifest_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.manifest_path)

    def log(self, entry: dict) -> None:
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def html_path(self, doc_id: str) -> Path:
        return self.html_dir / f"{doc_id}.html"

    def read_html(self, url: str) -> str:
        return self.html_path(self.manifest[url]["doc_id"]).read_text(encoding="utf-8")


def fetch_one(fetcher: Fetcher, store: RawStore, url: str, record: dict,
              refresh: bool, max_age: timedelta) -> dict:
    """Fetch ``url`` unless a fresh raw copy exists. Returns the manifest entry."""
    prev = store.manifest.get(url)
    path = store.html_path(record["doc_id"])
    if prev and path.exists() and not refresh:
        checked = datetime.fromisoformat(prev["checked_at"])
        if datetime.now(timezone.utc) - checked < max_age:
            prev.update(record)
            return prev | {"action": "cached"}

    if not fetcher.in_scope(url):
        return {**record, "url": url, "status": "skipped_out_of_scope"}
    if not fetcher.allowed_by_robots(url):
        log.warning("robots.txt disallows %s", url)
        store.log({"url": url, "at": now_iso(), "result": "robots_disallowed"})
        return {**record, "url": url, "status": "robots_disallowed"}

    have_file = prev is not None and path.exists()
    r = fetcher.get(url, prev.get("etag") if have_file else None,
                    prev.get("last_modified") if have_file else None)
    at = now_iso()
    entry = dict(prev or {}) | record | {"url": url, "checked_at": at, "http_status": r.status_code}

    if r.status_code == 304:
        entry["action"] = "not_modified"
    elif r.status_code == 200:
        body = r.content
        sha = hashlib.sha256(body).hexdigest()
        changed = sha != (prev or {}).get("sha256")
        path.write_bytes(body)
        entry.update({
            "final_url": canonical_url(r.url),
            "fetched_at": at,
            "sha256": sha,
            "bytes": len(body),
            "etag": r.headers.get("ETag"),
            "last_modified": r.headers.get("Last-Modified"),
            "content_type": r.headers.get("Content-Type"),
            "raw_path": f"html/{path.name}",
            "action": "fetched_changed" if (prev and changed) else ("fetched_new" if not prev else "fetched_unchanged"),
        })
        entry.setdefault("first_seen_at", at)
    else:
        entry["action"] = "error"
        log.error("HTTP %s for %s", r.status_code, url)
    entry["status"] = "ok" if r.status_code in (200, 304) else "error"
    store.log({"url": url, "at": at, "http_status": r.status_code, "action": entry["action"],
               "sha256": entry.get("sha256")})
    store.manifest[url] = entry
    store.save_manifest()
    return entry


def crawl(cfg: Config, refresh: bool = False) -> dict:
    """Run discovery + fetching for all seeds. Returns a summary dict."""
    store = RawStore(cfg.path("raw_dir"))
    fetcher = Fetcher(cfg)
    max_age = timedelta(days=float(cfg.crawl["refetch_after_days"]))
    results: list[dict] = []
    discovered: set[str] = set()

    for seed in cfg.crawl["seeds"]:
        seed_url = canonical_url(seed["url"])
        seed_rec = {"doc_id": f"{seed['name']}__index", "role": "seed", "seed": seed["name"],
                    "source_name": seed["source_name"], "tier": seed["tier"], "depth": 0}
        # Seeds are always re-checked so new pest links get discovered.
        entry = fetch_one(fetcher, store, seed_url, seed_rec, refresh=True, max_age=max_age)
        results.append(entry)
        if entry.get("status") != "ok":
            continue
        links = section_links(store.read_html(seed_url), seed_url, seed["sections"])
        log.info("%s: %d links in sections %s", seed["name"], len(links), seed["sections"])
        for url, text in links:
            if not fetcher.in_scope(url):
                continue
            discovered.add(url)
            rec = {"doc_id": doc_id_for(seed["name"], url), "role": "document", "seed": seed["name"],
                   "source_name": seed["source_name"], "tier": seed["tier"], "depth": 1,
                   "discovered_from": seed_url, "link_text": text}
            results.append(fetch_one(fetcher, store, url, rec, refresh, max_age))

    for extra in cfg.crawl.get("extra_urls") or []:
        url = canonical_url(extra["url"])
        discovered.add(url)
        rec = {"doc_id": doc_id_for("extra", url), "role": "document", "seed": "extra",
               "source_name": extra.get("source_name", urlsplit(url).netloc),
               "tier": extra.get("tier", "supplementary"), "depth": 1,
               "discovered_from": "config.extra_urls", "link_text": extra.get("title", "")}
        if extra.get("pest_group"):
            rec["pest_group"] = extra["pest_group"]
        results.append(fetch_one(fetcher, store, url, rec, refresh, max_age))

    # Pages that were linked before but are no longer linked from any seed.
    for url, e in store.manifest.items():
        if e.get("role") == "document":
            e["currently_linked"] = url in discovered
    store.save_manifest()

    summary: dict[str, int] = {}
    for r in results:
        key = r.get("action") or r.get("status")
        summary[key] = summary.get(key, 0) + 1
    return {"documents": sum(1 for r in results if r.get("role") == "document"),
            "actions": summary,
            "not_ok": [r["url"] for r in results if r.get("status") not in ("ok", None)]}
