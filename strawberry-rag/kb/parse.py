"""Turn one raw UC IPM HTML page into a structured, cleaned document.

Two page templates are recognised (Pest Notes and Pest Management Guidelines);
anything else falls back to a generic ``<main>`` extractor. The output keeps the
page's own heading hierarchy, so nothing is forced into a fixed schema:

    {title, scientific_name, dates, publication, authors,
     sections: [{heading_path, category, blocks: [{type, text, ...}]}],
     treatments: [...], references: [...], notices: [...], outbound_links: [...]}
"""
from __future__ import annotations

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

HEADINGS = {"h2": 2, "h3": 3, "h4": 4, "h5": 5}
INLINE = {"a", "i", "em", "b", "strong", "span", "sup", "sub", "small", "abbr", "u", "font", "cite", "code"}
BLOCKY = ["p", "div", "ul", "ol", "table", "h2", "h3", "h4", "h5", "blockquote", "section"]
BLOCK_TEXT = {"p", "blockquote", "dd", "dt", "pre", "address"}
# Images and their photo-credit captions carry no text knowledge.
DROP = {"script", "style", "noscript", "img", "figcaption", "button", "nav", "form", "iframe", "svg", "input",
        "picture", "video"}
# Sections whose text is page metadata rather than pest knowledge.
REFERENCE_HEADINGS = {"references"}
SKIP_HEADINGS = {"resources", "publication information", "on this page"}

# (category, pattern) checked against the deepest heading first, then parents.
CATEGORY_RULES = [
    ("chemical_control", r"chemical|pesticide|insecticide|miticide|fumigation"),
    ("organic_control", r"organic"),
    ("biological_control", r"biological|predator|lady beetle|natural enem|parasit"),
    ("monitoring", r"monitor|treatment decision|detecting|field evaluation|sampling|threshold"),
    ("cultural_control", r"cultural|sanitation|netting|row cover|mulch|pruning|trapping|early harvest|"
                         r"harvest interval|exclusion|solarization|fallow|rotation|resistant|tolerant|"
                         r"varietal|planting|suppressive|amendment|irrigation|inside the home|ant management"),
    ("identification", r"identification|description|lookalike"),
    ("life_cycle", r"life cycle|biology"),
    ("damage", r"damage|symptom"),
    ("management", r"management|solution|control"),
    ("overview", r"introduction|overview"),
]


def categorize(path: list[str]) -> str:
    for heading in reversed(path):
        h = heading.lower()
        for cat, pat in CATEGORY_RULES:
            if re.search(pat, h):
                return cat
    return "overview"


def clean_text(s: str) -> str:
    s = s.replace("\xa0", " ").replace("​", "")
    s = re.sub(r"[ \t\r\f\v]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\s+([,.;:!?)\]])", r"\1", s)
    s = re.sub(r"([(\[])\s+", r"\1", s)
    return s.strip()


def inline_text(el) -> str:
    return clean_text(re.sub(r"\s+", " ", el.get_text("")))


def normalize_date(raw: str | None) -> str | None:
    """'07/2013' → '2013-07', '07/18' → '2018-07'."""
    if not raw:
        return None
    m = re.search(r"(\d{1,2})/(\d{2,4})", raw)
    if not m:
        return None
    month, year = int(m.group(1)), m.group(2)
    if len(year) == 2:
        year = ("20" if int(year) < 70 else "19") + year
    return f"{year}-{month:02d}"


# --------------------------------------------------------------------- tables
def table_grid(table: Tag) -> list[list[tuple[str, str]]]:
    """Expand rowspan/colspan into a rectangular grid of (tag, text)."""
    grid: list[list[tuple[str, str] | None]] = []
    for r, tr in enumerate(table.find_all("tr")):
        while len(grid) <= r:
            grid.append([])
        row = grid[r]
        c = 0
        for cell in tr.find_all(["td", "th"], recursive=False):
            while c < len(row) and row[c] is not None:
                c += 1
            rs, cs = int(cell.get("rowspan", 1) or 1), int(cell.get("colspan", 1) or 1)
            val = (cell.name, inline_text(cell))
            for dr in range(rs):
                while len(grid) <= r + dr:
                    grid.append([])
                target = grid[r + dr]
                while len(target) < c + cs:
                    target.append(None)
                for dc in range(cs):
                    target[c + dc] = val
            c += cs
    width = max((len(r) for r in grid), default=0)
    return [[(x or ("td", "")) for x in r] + [("td", "")] * (width - len(r)) for r in grid]


def generic_table(table: Tag) -> dict:
    grid = table_grid(table)
    caption = inline_text(table.caption) if table.caption else ""
    thead_rows = len(table.thead.find_all("tr")) if table.thead else 0
    n_head = thead_rows
    if not n_head:
        for row in grid:
            if all(tag == "th" for tag, _ in row):
                n_head += 1
            else:
                break
    head = grid[:n_head]
    # A header row whose cells are all the same text is a title, not column labels.
    titles = [r[0][1] for r in head if len({t for _, t in r}) == 1 and r[0][1]]
    if titles and not caption:
        caption = titles[0]
    width = len(grid[0]) if grid else 0
    labels = []
    for c in range(width):
        parts = []
        for r in head:
            if len({t for _, t in r}) == 1:
                continue
            t = r[c][1]
            if t and t not in parts:
                parts.append(t)
        labels.append(" ".join(parts))
    rows = []
    for r in grid[n_head:]:
        cells = [t for _, t in r]
        if not any(cells):
            continue
        if len(set(cells)) == 1:  # full-width row: a sub-heading inside the table
            rows.append(cells[0])
            continue
        pairs = []
        for label, val in zip(labels, cells):
            if not val or val in ("—", "-"):
                continue
            pairs.append(f"{label}: {val}" if label else val)
        rows.append("; ".join(pairs))
    return {"type": "table", "caption": caption, "rows": rows,
            "text": "\n".join(([caption] if caption else []) + rows)}


def treatment_table(table: Tag) -> tuple[list[dict], list[str]]:
    """Parse a PMG 'table-treatment-legacy' table into treatment records."""
    treatments: list[dict] = []
    notes: list[str] = []
    labels: list[str] = []
    group = ""
    current: dict | None = None
    connector = ""
    head_rows: list[list[str]] = []
    for tr in table.find_all("tr"):
        cells = tr.find_all(["td", "th"], recursive=False)
        texts = [inline_text(c) for c in cells]
        if not any(texts):
            continue
        if all(c.name == "th" for c in cells) and len(cells) >= 4 and not re.match(r"^[A-Z•]\.?$", texts[0] or "x"):
            head_rows.append(texts)
            continue
        if len(cells) == 1:
            t = texts[0]
            if t.startswith("Pesticide precautions"):
                continue
            if current is None and (len(t) > 120 or t.startswith(("Note", "(For", "Not all"))):
                notes.append(t)
            else:
                group = t
            continue
        # Treatment name row: ('A.' | '•' | '') + active ingredient spanning the rest.
        if len(cells) == 2 and cells[1].name == "th":
            label = texts[0].rstrip(".")
            if not label and current is not None and connector:
                current["active_ingredient"] += f" {connector} {texts[1]}"
                connector = ""
                continue
            current = {"label": label, "group": group, "active_ingredient": texts[1],
                       "products": [], "mode_of_action": "", "comments": "", "notes": []}
            treatments.append(current)
            continue
        if len(cells) == 2:
            t = texts[1]
            if current is None:
                notes.append(t)
            elif re.match(r"^\.*\s*(\. )*\s*(or|plus)\s*(\. )*\.*$", t, re.I):
                connector = "OR" if "or" in t.lower() else "PLUS"
            elif t.upper().startswith(("MODE-OF-ACTION", "MODE OF ACTION")):
                moa = clean_text(t.split(":", 1)[-1])
                current["mode_of_action"] = " / ".join(x for x in (current["mode_of_action"], moa) if x)
            elif t.upper().startswith("COMMENTS"):
                current["comments"] = clean_text(t.split(":", 1)[-1])
            elif t.startswith("("):
                current["products"].append({"trade_name": t.strip("()# ") + ("#" if t.endswith("#") else "")})
            elif re.match(r"^(First|Then)\b", t):
                group = t.rstrip(":").strip()
            else:
                current["notes"].append(t)
            continue
        if current is not None and len(cells) >= 3:
            if not labels:
                labels = [" ".join(p for p in dict.fromkeys(h[i] for h in head_rows if i < len(h)) if p)
                          for i in range(len(cells))] if head_rows else ["", "Common name", "Amount per acre", "REI", "PHI"]
            prod = {"trade_name": texts[1].strip("() ")}
            for lab, val in zip(labels[2:], texts[2:]):
                if val:
                    prod[lab or "value"] = val
            current["products"].append(prod)
    for t in treatments:
        t["text"] = render_treatment(t)
    return treatments, notes


def render_treatment(t: dict) -> str:
    head = f"Treatment option {t['label']}: " if t["label"] and t["label"] != "•" else "Treatment option: "
    lines = [head + t["active_ingredient"] + (f" [{t['group']}]" if t["group"] else "")]
    for p in t["products"]:
        extras = "; ".join(f"{k}: {v}" for k, v in p.items() if k != "trade_name")
        lines.append(f"- Example trade name: {p['trade_name']}" + (f"; {extras}" if extras else ""))
    if t["mode_of_action"]:
        lines.append(f"Mode-of-action group: {t['mode_of_action']}")
    lines += t["notes"]
    if t["comments"]:
        lines.append(f"Comments: {t['comments']}")
    return "\n".join(lines)


# ---------------------------------------------------------------- page walker
class Walker:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.path: list[tuple[int, str]] = []
        self.sections: list[dict] = []
        self.references: list[str] = []
        self.notices: list[str] = []
        self.treatments: list[dict] = []
        self.links: dict[str, str] = {}
        self._inline: list[str] = []

    # -- section bookkeeping
    def heading_path(self) -> list[str]:
        return [h for _, h in self.path]

    def mode(self) -> str:
        top = self.path[0][1].lower() if self.path else ""
        if top in REFERENCE_HEADINGS:
            return "references"
        if top in SKIP_HEADINGS:
            return "skip"
        return "content"

    def emit(self, block: dict, category: str | None = None) -> None:
        if not block.get("text"):
            return
        mode = self.mode()
        if mode == "skip":
            return
        if mode == "references":
            self.references.append(block["text"])
            return
        path = self.heading_path()
        cat = category or categorize(path)
        if self.sections and self.sections[-1]["heading_path"] == path and self.sections[-1]["category"] == cat:
            self.sections[-1]["blocks"].append(block)
        else:
            self.sections.append({"heading_path": path, "category": cat, "blocks": [block]})

    def flush(self) -> None:
        text = clean_text(" ".join(self._inline))
        self._inline = []
        if len(text) > 1:
            self.emit({"type": "paragraph", "text": text})

    def record_links(self, el: Tag) -> None:
        for a in el.find_all("a", href=True):
            href = a["href"].strip()
            if href.startswith(("#", "mailto:", "javascript:")):
                continue
            url = urljoin(self.base_url, href)
            self.links.setdefault(url, inline_text(a))

    # -- traversal
    def walk(self, node: Tag) -> None:
        for child in node.children:
            if isinstance(child, Comment):
                continue
            if isinstance(child, NavigableString):
                if child.strip():
                    self._inline.append(str(child))
                continue
            if not isinstance(child, Tag) or child.name in DROP:
                continue
            classes = set(child.get("class") or [])
            name = child.name
            if name in HEADINGS:
                self.flush()
                text = inline_text(child)
                if not text or text.startswith("("):
                    continue
                level = HEADINGS[name]
                self.path = [(lv, h) for lv, h in self.path if lv < level] + [(level, text)]
                continue
            if name == "a" and child.get("href"):
                href = child["href"].strip()
                if not href.startswith(("#", "mailto:", "javascript:")):
                    self.links.setdefault(urljoin(self.base_url, href), inline_text(child))
            if name in INLINE and not classes & {"in-nav-mobile"} and child.find(BLOCKY) is None:
                if name == "br":
                    continue
                self._inline.append(child.get_text(""))
                continue
            if name == "br":
                self._inline.append("\n")
                continue
            self.flush()
            if classes & {"in-nav-mobile", "side-nav", "in-page-nav", "sidebar_inner", "icons",
                          "update-date", "authors", "breadcrumb-wrapper"} or name == "aside":
                continue
            self.record_links(child)
            if "alert" in classes:
                self.notices.append(inline_text(child))
            elif name in BLOCK_TEXT:
                self.emit({"type": "paragraph", "text": inline_text(child)})
            elif name in ("ul", "ol"):
                self.emit({"type": "list", "text": list_text(child)})
            elif name == "dl":
                self.emit({"type": "list", "text": "\n".join(inline_text(x) for x in child.find_all(["dt", "dd"]))})
            elif name == "table":
                self.table(child)
            else:
                self.walk(child)
        self.flush()

    def table(self, table: Tag) -> None:
        classes = set(table.get("class") or [])
        if "table-treatment-legacy" in classes:
            treatments, notes = treatment_table(table)
            self.treatments += treatments
            for n in notes:
                self.emit({"type": "table_note", "text": n}, category="chemical_control")
            for t in treatments:
                self.emit({"type": "treatment", "text": t["text"]}, category="chemical_control")
        elif "table-key" in classes:
            text = clean_text("\n".join(inline_text(td) for td in table.find_all("td") if inline_text(td)))
            last = self.sections[-1] if self.sections else None
            # Footnotes of a treatment table belong with the chemical-control text.
            if last and last["blocks"][-1]["type"] in ("treatment", "table_note"):
                self.emit({"type": "table_note", "text": text}, category="chemical_control")
            else:
                self.emit({"type": "note", "text": text})
        else:
            self.emit(generic_table(table))


def list_text(lst: Tag, depth: int = 0) -> str:
    lines = []
    for li in lst.find_all("li", recursive=False):
        nested = li.find_all(["ul", "ol"], recursive=False)
        for n in nested:
            n.extract()
        t = inline_text(li)
        if t:
            lines.append("  " * depth + "- " + t)
        for n in nested:
            sub = list_text(n, depth + 1)
            if sub:
                lines.append(sub)
    return "\n".join(lines)


# ---------------------------------------------------------------- page-level
def parse_page(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, "lxml")
    for c in soup.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    # Footnote markers: "Mode of action<sup>1</sup>" → "Mode of action [1]".
    for sup in soup.find_all("sup"):
        t = sup.get_text(strip=True)
        sup.replace_with(f" [{t}]" if re.fullmatch(r"\d{1,2}|[a-z]", t) else t)
    main = soup.find("main") or soup.body or soup
    h1 = main.find("h1") or soup.find("h1")
    og = soup.find("meta", property="og:title")
    title = inline_text(h1) if h1 else (og["content"].split("/")[0].strip() if og else "")

    if main.select_one("div.content-body"):
        template, root = "pest_notes", main.select_one("div.content-body")
    elif main.select_one("div.col-md-12.col-lg-10"):
        template, root = "pmg", main.select_one("div.col-md-12.col-lg-10")
    else:
        template, root = "generic", main

    meta = page_metadata(main, template)
    walker = Walker(url)
    for tag in root.find_all(["h1"]):
        tag.decompose()
    walker.walk(root)
    sections = [s for s in walker.sections if any(b["text"] for b in s["blocks"])]
    for sec in sections:
        if sec["heading_path"]:
            continue
        first = sec["blocks"][0]["text"]
        # Pest Notes open with a "Quick Tips" / "In Brief" summary box.
        if first in ("Quick Tips", "In Brief"):
            sec["heading_path"] = [first]
            sec["blocks"] = sec["blocks"][1:]
        sec["category"] = categorize(sec["heading_path"] or [title])
    sections = [s for s in sections if s["blocks"]]
    return {
        "title": title,
        "template": template,
        **meta,
        "sections": sections,
        "treatments": walker.treatments,
        "references": walker.references,
        "notices": list(dict.fromkeys(walker.notices)),
        "outbound_links": [{"url": u, "text": t} for u, t in walker.links.items()],
    }


def page_metadata(main: Tag, template: str) -> dict:
    out = {"scientific_name": None, "dates": {}, "publication": None, "authors": [], "acknowledgements": []}
    if template == "pest_notes":
        info = main.select_one("div.info")
        if info:
            items = [inline_text(li) for li in info.find_all("li")]
            text = inline_text(info)
            m = re.search(r"Updated:\s*([\d/]+)", text)
            if m:
                out["dates"] = {"updated_raw": m.group(0), "updated": normalize_date(m.group(1))}
            if items:
                out["scientific_name"] = "; ".join(items)
        box = main.select_one("div.authors")
        if box:
            ps = [inline_text(p) for p in box.find_all("p")]
            pubs = [p for p in ps if "Publication" in p]
            out["publication"] = "; ".join([p for p in ps[:1] if "Pest Notes" in p] + pubs) or None
            if "Author(s)" in ps:
                out["authors"] = [p for p in ps[ps.index("Author(s)") + 1:] if p]
    elif template == "pmg" or main.select_one("div.update-date"):
        aside = main.find("aside")
        if aside:
            strong = aside.find("strong")
            out["publication"] = inline_text(strong) if strong else None
            target = out["authors"]
            for p in aside.find_all("p"):
                t = inline_text(p)
                if not t or p.find("img") or (strong and strong in p.descendants):
                    continue
                if "Acknowledgement" in t:
                    target = out["acknowledgements"]
                    continue
                target.append(t)
        upd = main.select_one("div.update-date")
        if upd:
            t = inline_text(upd)
            for key, pat in (("text_updated", r"Text Updated:\s*([\d/]+)"),
                             ("treatment_table_updated", r"Treatment Table Updated:\s*([\d/]+)")):
                m = re.search(pat, t)
                if m:
                    out["dates"][key + "_raw"] = m.group(0)
                    out["dates"][key] = normalize_date(m.group(1))
            if "text_updated" in out["dates"]:
                out["dates"]["updated"] = out["dates"]["text_updated"]
    return out
