# Release preparation (E7): GitHub + Hugging Face

Status 2026-11-10 (morning): pushed to the private repository https://github.com/qosimtechlife/strawberry-project as
21 feature commits (root, RAG, vision, app, ops, docs; pushed one at a time). Kept out until their owners agree:
`strawberry-weather/` and Ben's JH material (`strawberry-rag/data/jh/`, `strawberry-rag/docs/JH_CATALOG.md`).
Commit identity: `qosimtechlife` with the GitHub noreply address. The commands below stay as the reference for later
commits and for the open decisions.

Check before every commit: `scripts/release_dry_run.sh`. It runs `git add --dry-run -A` per block and lists every
file > 5 MB. It also scans the files that would be added for secrets (token patterns, `KEY=`/`TOKEN=`/`SECRET=`
literals, and verbatim values from any block `.env`) and prints only `file:line` and the key name. It must end with
`RESULT: OK`. It never writes the index (`GIT_OPTIONAL_LOCKS=0`; it compares the `.git/index` checksum before and after).

Result on 2026-11-10 01:37, after tonight's `.gitignore` audit:

| block | files | MB |
|---|---|---|
| root (docs, scripts, integration) | 19 | 0.2 |
| strawberry-rag | 439 | 25.8 |
| strawberry-vision | 324 | 35.5 |
| app | 110 | 1.0 |
| strawberry-weather | 67 | 0.4 |
| **total** | **959** | **62.9** |

There are no secrets, no `.env` files, and only the 3 documented files over 5 MB (see exceptions below). Before the
audit, the same dry run would have added 1,367 files / 957 MB. That included 499 MB of `.npz` feature caches, 243 MB
of kNN banks, 149 MB of JH material (`jh.zip`, PDFs, photos), `logs/` and the agent folder `.omp/`. Other workers
change files tonight, so re-run the script for current numbers.

## What goes where

| Where | What | Why |
|---|---|---|
| **GitHub, private repo** | code, configs, `contracts/`, tests and fixtures, docs, reports (`.md`/`.json`/`.csv`), `labels.yaml`, the RAG knowledge base (`data/raw`, `data/clean`, `data/chunks`, `vectordb/`), vision data manifests (`data/manifest.csv`, `data/inat/photos.jsonl`, `data/afzaal/images.jsonl`), review CSVs, every run's `config.json`/`model_card.json`/reports, demo photos (`strawberry-rag/kb/static/demo/`, licence + attribution per photo in `demo.json`), app source (Flutter, Android/iOS shells), weather source + `rules.yaml` + `data/uc_ipm_evidence/` | needed to rebuild and review everything. **Private** because UC IPM content (© UC Regents) may not be redistributed or stored in a public retrieval system, and 69% of the training photos are CC-BY-NC. |
| **Hugging Face, private model repo** | the live vision model: `strawberry-vision/runs/20261025-004148_bioclip2_k2_bioclip_ft_large/model.pt` (1,216,025,739 B = 1.22 GB), `knn_bank.pt` (17 MB, the familiarity gate), `model_card.json`, `report.md`, `ood_report.md`; README = `docs/release/MODEL_CARD_vision.md` | GitHub blocks files > 100 MiB. Git LFS would work (GitHub Free includes 10 GiB storage + 10 GiB bandwidth/month, [docs](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)), but `git-lfs` is not installed on this server, and every clone would pull 1.2 GB. HF private repos are free, and the `hf` CLI is already in `strawberry-vision/.venv` (huggingface_hub 2.3.0). |
| **Nowhere (ignored)** | `.env*` (except `.env.example`), venvs, `__pycache__`/pytest/ruff caches, `logs/`, `run/`, `*.log`, weights (`*.pt`, `*.safetensors`, `*.onnx`, `*.gguf`, `*.ckpt`), `*.npz`/`*.npy`, SQLite (`weather.sqlite`), vision photos (`data/raw/`, `data/cache/`, `data/review/*.jpg`), `strawberry-vision/data/jh_dropbox/`, `test_photos/` + `test_photos.zip`, Flutter `build/` + `.dart_tool/`, `node_modules/`, `.omp/` | secrets; regenerable files; third-party photo licences; JH's own material. |

Files > 5 MB that are kept on purpose (the exceptions listed in `scripts/release_dry_run.sh`):

| file | MB | why keep |
|---|---|---|
| `strawberry-vision/data/inat/photos.jsonl` | 9.8 | source URL + licence of every iNaturalist photo, so the images can be re-downloaded |
| `strawberry-vision/data/manifest.csv` | 9.2 | the stable, group-aware splits (rows are never reassigned) |
| `strawberry-rag/vectordb/chroma.sqlite3` | 8.8 | `strawberry-rag/Dockerfile` copies `vectordb/` (Hugging Face Space plan); can be rebuilt with `kb index` |

## `.gitignore` audit (2026-11-10)

| file | change |
|---|---|
| `.gitignore` (root) | Rewritten. It covers every block, including `strawberry-weather/`, whose own `.gitignore` stays untouched (read-only block). Adds `.env.*` with a `!.env.example` exception; Python/Node/Dart caches; `*.log`, `logs/`, `run/`; weights and `*.npz`/`*.npy`; SQLite (`!strawberry-rag/vectordb/chroma.sqlite3`); `.omp/`, editor files; `integration/reports/logs/`. |
| `strawberry-vision/.gitignore` | adds `runs/**/*.npz` (multicrop feature caches, 10–171 MB each), `runs/*/knn_bank.pt` (17 MB × 14), `data/jh_dropbox/` |
| `strawberry-rag/.gitignore` | adds `.env.*`, `!.env.example`, `.ruff_cache/` |
| `app/.gitignore` | adds `.env`, `.env.*`, `!.env.example` (`app/.env` exists; it was only covered by the root file before) |
| `strawberry-weather/.gitignore` | unchanged (already ignores `.venv/`, caches, `data/weather.sqlite*`, `logs/`, `run/`; its `.env` is covered by the root file) |

Still in the commit, for the owner to confirm:
- `strawberry-rag/data/jh/` (Ben's product data and 3 JH label images): Ben's work; ship only with Ben's and JH's OK.
- `strawberry-rag/data/raw/` + `data/clean/` (UC IPM pages, 3.4 MB): fine for a private repo. Ignore them
  (plus `data/chunks/` and `vectordb/`) if the repo ever becomes public.
- `strawberry-vision/data/jh_dropbox/` is ignored entirely. If a manifest from it should ship (e.g. a CSV without
  photos), add a `!` exception for that one file.

## Commit order and exact commands (owner)

One commit per block: **RAG → vision → app → weather** (weather only if its owner agrees). It is preceded by a small
root commit, because the root `.gitignore` governs every block. All commands run from the project root.

```bash
cd /workspace/users/genai01/strawberry-project
git config user.name  "<Your Name>"            # this repository only
git config user.email "<you@example.com>"      # the GitHub account's email (or its noreply address)
scripts/release_dry_run.sh                     # must end with RESULT: OK

# 0. root: ignore rules, docs, service scripts, integration checks
git add .gitignore README.md CLAUDE.md docs scripts integration
git status --short | grep -v '^??'             # review what is staged
git commit -m "Repository root: docs, ignore rules, service scripts, integration checks"

# 1. RAG (block 2)
git add strawberry-rag && git status --short strawberry-rag | grep -v '^??' | wc -l
git commit -m "strawberry-rag: UC IPM knowledge base, answer layer, API, contracts"

# 2. vision (block 1; weights are on Hugging Face, not in git)
git add strawberry-vision && git commit -m "strawberry-vision: pest photo classifier code, data manifests, run reports"

# 3. grower app
git add app && git commit -m "app: grower web app (Flutter) and its site server"

# 4. weather (block 3): ONLY after its owner agrees
git add strawberry-weather && git commit -m "strawberry-weather: weather risk per county (Open-Meteo + UC IPM rules)"

git status --short                              # should list only ignored-free leftovers, ideally nothing
git branch -M main
git remote add origin git@github.com:<account>/strawberry-project.git   # or https://github.com/<account>/strawberry-project.git
git push -u origin main
```

Private repo + lecturer: create the repository on GitHub as **Private** (no README/licence, so the first push is
clean), then Settings → Collaborators → Add people → the lecturer's GitHub account (read access is enough).

Vision weights to Hugging Face (needs a write token; it stays in the HF cache, never in the repository):

```bash
cd /workspace/users/genai01/strawberry-project/strawberry-vision
RUN=runs/20261025-004148_bioclip2_k2_bioclip_ft_large
.venv/bin/hf auth login                          # paste the token when asked (not on the command line)
.venv/bin/hf repos create <account>/strawberry-pest-vision --repo-type model --private
cp ../docs/release/MODEL_CARD_vision.md /tmp/README.md
.venv/bin/hf upload <account>/strawberry-pest-vision /tmp/README.md README.md
.venv/bin/hf upload <account>/strawberry-pest-vision $RUN . \
    --include "model.pt" "knn_bank.pt" "model_card.json" "config.json" "report.md" "ood_report.md"
rm /tmp/README.md
```

Flags checked against `hf repos create --help` / `hf upload --help` (huggingface_hub 2.3.0 here). To restore the
model elsewhere, use `hf download <account>/strawberry-pest-vision --local-dir $RUN`, then
`ln -sfn <run dir name> runs/production`.

## Owner decisions still open

1. **GitHub account**: personal or an NCCU / team organisation (it decides the remote URL and who administers it).
2. **Private repo + invite the lecturer** (recommended: private, because of UC IPM terms and CC-BY-NC photos). Who
   else gets access (JH, Ben, Farhan)?
3. **Weather block**: its owner agrees to commit 4, or it stays out of the repository.
4. **Hugging Face**: account, and whether the model repo is private (recommended) and what `license:` it declares.
   The training photos are 69% CC-BY-NC, so it cannot be a permissive licence. See `MODEL_CARD_vision.md`.
5. **Ben's `strawberry-rag/data/jh/`** and any JH material: ship or keep out.
6. **Commit identity**: `user.name` / `user.email` (GitHub noreply address if the email should stay private).
7. Later, if the repository is ever made public: drop the UC IPM KB files and the CC-BY-NC demo photos first, and
   rewrite history (`git filter-repo`), because removing them in a new commit leaves them in history.
