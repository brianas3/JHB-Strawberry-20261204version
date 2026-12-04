# CLAUDE.md

Guidance for Claude Code in this repository. Each block has its own `CLAUDE.md` with details; read the one for the folder you work in.

## Layout

- `strawberry-vision/`: workflow block 1. Photo → invertebrate pest label for strawberry. Its own `.venv` (GPU torch for training); serves `/vision` on 127.0.0.1:8030 (CPU) for block 2.
- `strawberry-rag/`: workflow block 2. UC IPM knowledge base, LLM answer layer, API (:8010), MCP, public tunnel. Its own `.venv` (CPU torch).
- `app/`: the mobile web app (Flutter; web now, Android/iOS later), owned by the user. For growers, photo input only: tabs Scan (camera or photo → recommendation) and History, via the keyless `POST /app-api/analyze`; no settings or admin features. Built into `app/build/web`, served by `app/server/site.py` (:8040) on its own public URL (`app/run/public_url`). Flutter SDK in `/workspace/users/genai01/tools/flutter`. See `app/CLAUDE.md`.
- `strawberry-weather/`: workflow block 3. Weather (Open-Meteo) + UC IPM rules → low/medium/high for the 21 UC IPM invertebrates per California county, no ML. Web page (board, pest detail with rule trace, 58-county map), API (`GET /risk` = the RAG contract), MCP at `/mcp/`. Its own `.venv`; serves :8050. Built and reworked 2026-11-01 at the user's request; plugs into the RAG block through `integration.risk_url` (connected 2026-11-01: `http://127.0.0.1:8050/risk`). See `strawberry-weather/CLAUDE.md`.
- `strawberry-risk/` (Farhan, weather), `strawberry-ui/`: belong to other team members when they arrive. **Never edit them.**
- Root `scripts/` (2026-11-10): `start_all.sh` / `status.sh` / `stop.sh --yes` / `ensure_all.sh` for all blocks in
  dependency order (weather → vision → RAG → app). They only call each block's own scripts; restart a service through
  these or the block's scripts, never `pkill`. A marked block in `~/.bashrc` runs `ensure_all.sh` on interactive
  logins (at most every 10 min). `release_dry_run.sh` checks what a commit would add (secrets, files > 5 MB).
  Details: `docs/release/OPERATIONS.md`.
- `integration/`: `run_all.sh [--tag NAME]` runs all block tests plus the live checks (demo_check, `kb e2e`, contract
  checks, status) and writes `integration/reports/` (never overwritten). The live checks share the API's
  127.0.0.1 rate-limit bucket.
- `docs/research/` (weather threshold sources; proposals for the weather owner, never applied by us), `docs/release/`
  (release plan, deploy options, operations, model card draft), `docs/paper/` (paper draft and poster; every number
  carries its source path). Work status: `docs/PLAN.md` and `docs/TODO.md`.

The user owns blocks 1 and 2 and keeps them as separate blocks. They meet only through:
- `strawberry-rag/labels.yaml`;
- `strawberry-rag/contracts/vision_response.schema.json` (and `risk_response`, `analyze_response`, `jh_products` schemas for the other members);
- the RAG config (`integration.vision_url`, and `diagnosis_min_confidence`, which equals the vision model card's threshold).

Never import code across blocks. Lint both blocks with `strawberry-rag/.venv/bin/ruff` (rules in each block's `pyproject.toml`).

## Rules for the whole repository

- **Scope:** the 21 invertebrate pests on UC IPM's strawberry page (`docs/GOALS.md`). No plant diseases, other crops, weeds or off-list pests (whiteflies, vinegar fly, saltmarsh caterpillar), except as an "out of scope → expert" signal. Goals, MVP and acceptance scenarios: `docs/GOALS.md`.
- **Talk to the user in Indonesian.** Code, identifiers and docs are in English.
- **Commit only when the user asks.**
- **Secrets** live in each block's `.env`. Never print, commit or shell-source them; parse `KEY=value` lines.
- **Long jobs** run under `nohup … &` with a log in the block's `logs/`. The SSH session drops sometimes.
- **The GPUs are shared** with other users: check `nvidia-smi` before training. Use our own Ollama on port 11435; port 11434 belongs to another user.
- **Never fabricate** data, labels, metrics or results. Report failures and limitations as they are.
- A message that is only `source /workspace/users/genai01/.venv/bin/activate` is an SSH reconnect artifact. Ignore it.
