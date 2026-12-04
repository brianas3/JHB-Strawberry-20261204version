# JH Biotech capstone: strawberry pest system (NCCU, Fall 2026)

One folder per block of the team workflow ("AI Plant Pest and Risk Prediction System"). Scope: **the 21 strawberry invertebrate pests on UC IPM's page** (Pests and Disorders → Invertebrates). No plant diseases, grapes or almonds.

**Start with [`docs/GOALS.md`](docs/GOALS.md):** the goal, the 21-pest scope, the MVP for November–December, owners and contracts, acceptance scenarios and open questions for JH.

| Folder | Workflow block | Owner | Status |
|---|---|---|---|
| [`strawberry-vision/`](strawberry-vision/) | 1 · Identify pest from a photo (fine-tuned vision model) | this repo's owner | Working model: BioCLIP 2 fine-tuned on public data (19 classes, test macro recall 0.97, real strawberry photos 0.87; end to end 85% correct, 1.9% wrong advice) with a familiarity gate; connected to RAG at :8030; retrain on JH photos with `scripts/retrain.sh`. Multi-crop fallback and crop rejectors: tested 2026-10-25, not deployed |
| [`strawberry-rag/`](strawberry-rag/) | 2 · Recommend a solution (knowledge base + LLM, API, MCP) | this repo's owner | Working, online; test page with demo kit, `scripts/demo_check.sh` (READY, 13/13 demo scenarios); prompt `.5` (`.6` rejected again with Groq 2026-10-25) |
| [`app/`](app/) | Phase C · answer to the grower (mobile web app, Flutter; Android/iOS later) | this repo's owner | Scan → photo → recommendation, working, on its own public URL (`app/run/public_url`) |
| `strawberry-risk/` | 3 · Predict regional risk | Farhan (weather) | to be added by them |

Project-level folders (added 2026-11-10):
- [`scripts/`](scripts/): `start_all.sh`, `status.sh`, `stop.sh --yes` and `ensure_all.sh` for all blocks in
  dependency order, plus `release_dry_run.sh`. They only call each block's own scripts. How to run, recover and
  release: [`docs/release/OPERATIONS.md`](docs/release/OPERATIONS.md).
- [`integration/`](integration/): `run_all.sh` runs every block's tests and the live contract checks;
  before/after reports are in `integration/reports/`.
- [`docs/research/`](docs/research/): sourced weather thresholds for the 21 pests, a proposal for the weather
  block's owner.
- [`docs/release/`](docs/release/): release plan (what ships, `.gitignore` policy), deploy options, operations, and a
  draft vision model card.
- [`docs/paper/`](docs/paper/): paper draft and poster content; also [`docs/JH_REQUESTS.md`](docs/JH_REQUESTS.md)
  and [`docs/PRODUCTION_PROPOSAL.md`](docs/PRODUCTION_PROPOSAL.md).
- Work status: [`docs/PLAN.md`](docs/PLAN.md) (items #1–#23, each with a status line) and [`docs/TODO.md`](docs/TODO.md).

How the blocks connect:
- vision → RAG: a label from `strawberry-rag/labels.yaml` plus a confidence, in the format of `strawberry-rag/contracts/vision_response.schema.json`;
- RAG → app: `POST /app-api/analyze` (the keyless, photo-only twin of `POST /analyze`), see `strawberry-rag/docs/INTEGRATION.md`.

`test_photos/` (git-ignored) holds 93 real test-split photos with an answer key for hand testing; the English presentation deck is a private claude.ai artifact (link in `strawberry-rag/EXECUTION_LOG.md`).

Each block has its own README, virtual environment and requirements. How teammates add their folders is in `strawberry-rag/docs/TEAM_MERGE.md`.

The UC IPM text in `strawberry-rag/` is © UC Regents (educational use), so **keep this repository private**.
