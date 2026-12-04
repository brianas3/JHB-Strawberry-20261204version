# Merging with the rest of the team

This folder is column 2, "Recommend a solution". The repository `strawberry-project/` holds one folder per workflow block:
- `strawberry-vision/`: column 1, photo → pest;
- `strawberry-rag/`: column 2, this folder.

Both are owned by the same person, but they are kept as separate blocks. The weather/risk module (column 3) and the UI (column 4) belong to other team members. This page describes how the parts come together without anyone editing someone else's code.

## Rule

Each member owns their folder. This project changes only its own folder. Anything shared is changed by a pull request that the affected owner reviews:
- the label list in `labels.yaml`;
- the files in `contracts/`.

## Repository layout

`strawberry-project/` is already laid out as the team repository: one folder per block, each with its own environment and requirements.

```
strawberry-project/            the repository (keep it private, see "What to commit")
├── strawberry-vision/         column 1, photo → pest label (separate .venv with GPU torch)
├── strawberry-rag/            column 2, this folder (own .venv, CPU torch)
│   ├── contracts/             the JSON contracts between the parts (see below)
│   └── ...
├── strawberry-risk/           column 3, weather team (to be added by them)
├── strawberry-ui/             column 4, UI team (to be added by them)
├── README.md, CLAUDE.md       repository-level overview and rules
└── CODEOWNERS                 (to add)
```

This folder works unchanged under any parent name:
- all paths are relative to `config.yaml`;
- the scripts find their own folder;
- there are no absolute paths;
- it has its own `requirements.txt`.

This was checked on 2026-10-24, by copying it into `team/knowledge/` and by moving it from the repository root into `strawberry-rag/`. Tests, the API and the public URL kept working. After a move, only the `.venv` script headers needed rewriting.

**Use one virtual environment per part.** This project uses CPU-only torch. A vision model usually needs a GPU build, and one shared environment would force one version on both.

## Adding the other blocks

Do this after this repository's first commit. Teammates add their own folder; `git subtree` keeps their history:

```bash
# inside strawberry-project/
git remote add risk <their repository URL>
git fetch risk
git subtree add --prefix=strawberry-risk risk main

# later, to bring in their new work
git subtree pull --prefix=strawberry-risk risk main
```

There are two alternatives:
- **Git submodule:** use it if the team prefers separate repositories that are pinned together.
- **No shared repository:** the parts only talk over HTTP (URLs in the configuration), so separate repositories also work.

## What to commit

| Path | Commit? | Why |
|---|---|---|
| `.env` | **Never** | API keys. Each deployment has its own |
| `logs/`, `run/`, `data/logs/`, `data/cache/`, `data/export/` | No (already in `.gitignore`) | Runtime files, or files the code can regenerate |
| `data/raw/`, `data/clean/`, `data/chunks/`, `vectordb/` (about 15 MB) | **Only to a private repository** | The UC IPM text is © UC Regents. Putting it in a public repository counts as redistribution, which their terms forbid. Without these folders, rebuild with `python -m kb run` (crawls UC IPM: evenings or weekends, Pacific time) |
| everything else (code, `config.yaml`, `contracts/`, `eval/`, `reports/`, `docs/`) | Yes | |

## How the parts connect at runtime

```
              ┌──────────── photo ────────────┐
UI (col. 4) ──┤                               ▼
              │                    POST {vision_url}            vision (col. 1)
              └─► POST /analyze ──►   label + confidence
                  knowledge (col. 2) ── advice from UC IPM + LLM
                       │
                       └─► GET {risk_url}?county=&pest_group=&date=   risk (col. 3)
                  ◄── one JSON answer: message, diagnosis, advice, risk, talk_to_expert
```

The UI can connect in two ways:
- **Send the photo to `/analyze`** (simplest). This project calls vision and risk.
- **Call vision itself, then `POST /advise`** with the label, confidence and the `risk` object, which is passed through unchanged.

| Setting | Where it is set | Who provides the value |
|---|---|---|
| Vision URL | `config.yaml → integration.vision_url` or `KB_VISION_URL` | Vision team |
| Risk URL | `config.yaml → integration.risk_url` or `KB_RISK_URL` | Weather team |
| Label list | `labels.yaml` | Vision team (the labels); this project maps them to `pest_group` |
| API key sent by the UI | `.env → KB_API_KEY`, sent as header `X-API-Key` | This project gives it to the UI team privately |
| Allowed browser origin | `KB_CORS_ORIGINS` (default `*`) | The UI's URL |
| Ports on the lab server | API 8010, own Ollama 11435, mock partners 8020 and e2e API instances 8013/8014 (tests only) | Partners choose their own |

## Contracts (`contracts/`)

| File | Describes | Owner of the producing side |
|---|---|---|
| `vision_response.schema.json` | What `POST {vision_url}` must return | Vision team |
| `risk_response.schema.json` | What `GET {risk_url}` must return | Weather team |
| `analyze_response.schema.json` | What `POST /analyze` returns to the UI and the dashboard | This project |
| `openapi.json` | Every endpoint of this API (generated: `python -m kb contracts`) | This project |
| `examples/analyze_*.json` | Real responses recorded from the running API | This project |

`tests/test_contracts.py` fails when the code, the mock partners (`scripts/mock_partners.py`) and these files disagree, and when `openapi.json` is out of date.

The prose version, with every `status` value and what the UI should show for it, is in [`INTEGRATION.md`](INTEGRATION.md).

To change a contract:
- **add** optional fields; never rename or remove one;
- open a pull request reviewed by the team on the other side.

A partner can check its service against its schema with any JSON Schema validator. For example, in Python with `jsonschema`:

```python
import json, jsonschema, requests
schema = json.load(open("strawberry-rag/contracts/vision_response.schema.json"))
jsonschema.validate(requests.post(VISION_URL, files={"photo": open("leaf.jpg", "rb")}).json(), schema)
```

## Suggested `CODEOWNERS` (team repository root)

Replace the placeholders with GitHub usernames:

```
/strawberry-vision/              <vision-owner>
/strawberry-rag/                 <rag-owner>
/strawberry-rag/labels.yaml      <rag-owner> <vision-owner>
/strawberry-rag/contracts/       <rag-owner> <vision-owner> <risk-owner> <ui-owner>
/strawberry-risk/                <risk-owner>
/strawberry-ui/                  <ui-owner>
```

## Checklist before the first merge

- [ ] First commit of this repository (when you decide)
- [ ] The team decides the repository's visibility: **private**, because of the UC IPM terms
- [ ] Rotate the OpenRouter key before anything becomes public (it was printed in a session log on 2026-10-23)
- [ ] The vision team confirms its class list → final `labels.yaml`
- [ ] Set `vision_url` / `risk_url`, then run the end-to-end check: `python -m kb e2e` (it starts its own API instances on 8013/8014, never touching the public one)
- [ ] Add `CODEOWNERS`
