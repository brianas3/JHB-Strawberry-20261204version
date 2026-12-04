#!/usr/bin/env bash
# What a `git add -A` would put in the first commits, WITHOUT touching the index: scripts/release_dry_run.sh
#   - `git add --dry-run -A -- <block>` per block (root files, strawberry-rag, strawberry-vision, app, strawberry-weather);
#   - file count and total size per block; every file > 5 MB (documented exceptions marked as such);
#   - a secret scan of those files: token patterns, KEY=/TOKEN=/SECRET= assignments with a literal value, and any
#     value from a block's .env found verbatim. Only file:line and the key/pattern NAME are printed, never a value.
# Exit 1 if a secret is found or a file > 5 MB is not a documented exception. Checks that .git/index is unchanged.
# The exceptions and the ship/do-not-ship policy are in docs/release/RELEASE.md.
set -uo pipefail
PROJECT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT" || exit 2
export GIT_OPTIONAL_LOCKS=0            # no opportunistic index refresh
idx_before="$(sha256sum .git/index 2>/dev/null | cut -d' ' -f1)"
LIST="$(mktemp)"; trap 'rm -f "$LIST"' EXIT

for part in strawberry-rag strawberry-vision app strawberry-weather; do
  git add --dry-run -A -- "$part" 2>&1 | sed -n "s/^add '\(.*\)'$/$part\t\1/p" >> "$LIST"
done
# Root files: everything not inside one of the four blocks.
git add --dry-run -A -- . 2>&1 | sed -n "s/^add '\(.*\)'$/\1/p" \
  | grep -vE '^(strawberry-rag|strawberry-vision|app|strawberry-weather)/' | sed 's/^/root\t/' >> "$LIST"

idx_after="$(sha256sum .git/index 2>/dev/null | cut -d' ' -f1)"

python3 - "$LIST" "$idx_before" "$idx_after" <<'PY'
import collections, os, re, sys
from pathlib import Path

lst, idx_before, idx_after = sys.argv[1:4]
MB = 1024 * 1024
LIMIT = 5 * MB
# Files > 5 MB that are meant to be committed (reasons in docs/release/RELEASE.md).
EXCEPTIONS = {
    "strawberry-rag/vectordb/chroma.sqlite3": "vector index; the Dockerfile copies vectordb/ (rebuild: kb index)",
    "strawberry-vision/data/inat/photos.jsonl": "source URL + licence of every iNaturalist photo (re-download list)",
    "strawberry-vision/data/manifest.csv": "stable group-aware splits (never reassigned)",
}
rows = [l.rstrip("\n").split("\t", 1) for l in open(lst) if "\t" in l]
by = collections.defaultdict(list)
for part, f in rows:
    by[part].append(f)

print("Release dry run (git add --dry-run -A; the index is not modified)\n")
print(f"{'block':<20}{'files':>7}{'size MB':>10}")
total_n = total_s = 0
sizes = {}
for part in ["root", "strawberry-rag", "strawberry-vision", "app", "strawberry-weather"]:
    s = 0
    for f in by.get(part, []):
        try:
            sizes[f] = os.path.getsize(f)
        except OSError:
            sizes[f] = 0
        s += sizes[f]
    total_n += len(by.get(part, [])); total_s += s
    print(f"{part:<20}{len(by.get(part, [])):>7}{s / MB:>10.1f}")
print(f"{'TOTAL':<20}{total_n:>7}{total_s / MB:>10.1f}\n")

big = sorted(((s, f) for f, s in sizes.items() if s > LIMIT), reverse=True)
unexpected = [f for s, f in big if f not in EXCEPTIONS]
print(f"Files > 5 MB: {len(big)} ({len(unexpected)} not in the documented exceptions)")
for s, f in big:
    print(f"  {s / MB:7.1f} MB  {f}  " + (f"[exception: {EXCEPTIONS[f]}]" if f in EXCEPTIONS else "[NOT EXPECTED]"))

# Secret scan.
TOKENS = {
    "openrouter_key": r"sk-or-v1-[A-Za-z0-9]{20,}",
    "openai_style_key": r"\bsk-[A-Za-z0-9_\-]{32,}",
    "groq_key": r"\bgsk_[A-Za-z0-9]{20,}",
    "huggingface_token": r"\bhf_[A-Za-z0-9]{30,}",
    "github_token": r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}",
    "aws_access_key": r"\bAKIA[0-9A-Z]{16}\b",
    "slack_token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "google_api_key": r"\bAIza[0-9A-Za-z_\-]{35}\b",
    "private_key_block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "cloudflare_tunnel_token": r"\beyJhIjoi[A-Za-z0-9+/=]{40,}",
}
TOKENS = {k: re.compile(v) for k, v in TOKENS.items()}
ASSIGN = re.compile(r"""^\s*(?:export\s+)?["']?([A-Za-z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|PASSWD)[A-Za-z0-9_]*)["']?\s*[:=]\s*["']?([^\s"'#]+)""",
                    re.I)
PLACEHOLDER = re.compile(r"^(\$|<|\{|\.\.\.|your|changeme|xxx|none|null|true|false|os\.|env|getenv|str|int|""$)", re.I)

def env_values():
    """Values of every block's .env (never printed): a verbatim hit anywhere is a leak."""
    vals = {}
    for env in Path(".").glob("*/.env"):
        for line in env.read_text(errors="ignore").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                v = v.strip().strip('"').strip("'")
                if len(v) >= 12:
                    vals[v] = f"{env.parent.name}/.env:{k.strip()}"
    return vals

ENV = env_values()
hits = []
for part, f in rows:
    if sizes.get(f, 0) > 2 * MB or f.endswith((".png", ".jpg", ".jpeg", ".webp", ".pdf", ".zip", ".ttf", ".bin",
                                                ".sqlite3", ".ico")):
        continue
    try:
        text = open(f, encoding="utf-8", errors="ignore").read()
    except OSError:
        continue
    for n, line in enumerate(text.splitlines(), 1):
        for name, rx in TOKENS.items():
            if rx.search(line):
                hits.append(f"{f}:{n}  {name}")
        m = ASSIGN.match(line)
        if m:
            val = m.group(2)
            if len(val) >= 16 and re.search(r"\d", val) and re.search(r"[A-Za-z]", val) and not PLACEHOLDER.match(val) \
                    and "(" not in val and "." not in val[:4]:
                hits.append(f"{f}:{n}  literal value for {m.group(1)}")
        for v, src in ENV.items():
            if v in line:
                hits.append(f"{f}:{n}  value of {src}")
hits = sorted(set(hits))
print(f"\nSecret scan of {len(rows)} files against {len(TOKENS)} token patterns, KEY= literals and {len(ENV)} .env values: "
      f"{len(hits)} finding(s) (file:line and key name only)")
for h in hits:
    print("  " + h)

envs = [f for _, f in rows if re.search(r"(^|/)\.env(\.|$)", f) and not f.endswith(".env.example")]
print(f".env files that would be added: {len(envs)}" + "".join(f"\n  {e}" for e in envs))
same = idx_before == idx_after
print(f"\n.git/index unchanged: {'yes' if same else 'NO'} ({'no index yet' if not idx_before else 'sha256 compared'})")
bad = bool(hits) or bool(unexpected) or bool(envs) or not same
print("RESULT: " + ("NOT READY" if bad else "OK (no secrets, no unexpected file > 5 MB)"))
sys.exit(1 if bad else 0)
PY
