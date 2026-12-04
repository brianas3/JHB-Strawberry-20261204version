"""JH Biotech product table (`jh_products.yaml`): load and validate.

The format is `contracts/jh_products.schema.json`, described for Ben in `docs/JH_PRODUCTS.md`. Code, never the
LLM, decides what is shown: only entries that pass every check, for the diagnosed pest group. An entry that fails
is left out and reported (`python -m kb check-products`, `/health → jh_products_rejected`), so one bad entry never
takes the API down and is never shown half-checked.
"""
from __future__ import annotations

import json
import logging

import jsonschema
import yaml

from .config import Config

log = logging.getLogger(__name__)
SCHEMA_FILE = "contracts/jh_products.schema.json"


def _schema(cfg: Config) -> dict:
    return json.loads((cfg.root / SCHEMA_FILE).read_text(encoding="utf-8"))


def load_products(cfg: Config, path=None) -> tuple[dict, dict, list[str]]:
    """Return (products, supporting, problems). Products and supporting entries are keyed by pest_group;
    entries with problems are dropped. A file that is not a mapping is rejected as a whole."""
    path = path or cfg.root / cfg.data["advisor"]["products_file"]
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        return {}, {}, [f"{path.name}: expected a mapping with a 'products' key"]
    schema = _schema(cfg)
    scope = set(cfg.scope.get("pest_groups") or [])
    problems = [f"{path.name}: unknown top-level key {k!r}" for k in data if k not in schema["properties"]]
    out = {}
    for section, ref in (("products", "product"), ("supporting", "supporting")):
        table = data.get(section) or {}
        if not isinstance(table, dict):
            problems.append(f"{section}: expected pest_group → list of entries")
            out[section] = {}
            continue
        validator = jsonschema.Draft202012Validator({"$defs": schema["$defs"], "$ref": f"#/$defs/{ref}"})
        kept = {}
        for group, entries in table.items():
            if scope and group not in scope:
                problems.append(f"{section}.{group}: unknown pest_group (not in config.yaml → scope.pest_groups)")
                continue
            if not isinstance(entries, list):
                problems.append(f"{section}.{group}: expected a list of entries")
                continue
            for i, entry in enumerate(entries):
                name = entry.get("name", f"#{i + 1}") if isinstance(entry, dict) else f"#{i + 1}"
                errors = sorted(validator.iter_errors(entry), key=lambda e: list(e.path))
                if errors:
                    problems += [f"{section}.{group}[{name}]: {_explain(e)}" for e in errors]
                else:
                    kept.setdefault(group, []).append(entry)
        out[section] = kept
    for p in problems:
        log.warning("jh_products: %s", p)
    return out["products"], out["supporting"], problems


def _explain(e: jsonschema.ValidationError) -> str:
    where = ".".join(str(p) for p in e.path)
    if e.validator == "required":
        return f"missing {e.message.split(' is a required')[0]}" + (f" in {where}" if where else "")
    if e.validator == "const":
        return f"{where} must be true (only products whose label lists strawberry and this pest)"
    if e.validator == "anyOf" and where == "source":
        return "source needs a url or a file"
    return f"{where or 'entry'}: {e.message}"
