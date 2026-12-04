# Operations: root service scripts, auto-recovery, integration checks

Root scripts only call each block's own scripts and read its pid files. They never import or change block code.

| command | what it does |
|---|---|
| `scripts/start_all.sh` | Starts the blocks in order. **Weather:** its `start_all.sh`, or `start_api.sh` + `start_watchdog.sh` when its owner turned the tunnel off (no `run/tunnel.enabled`). **Vision:** `start_vision.sh`, waits for `/health`, then `start_watchdog.sh` (never `start_weekly_collect.sh`). **RAG:** `scripts/start_all.sh` (Ollama :11435, API :8010, tunnel, watchdog). **App:** `scripts/start_all.sh` (site :8040, tunnel, watchdog). Then prints the status table. Idempotent: every block script skips what already runs. |
| `scripts/status.sh [--local]` | One table: block, port, local health, pid, watchdog, public URL (`run/public_url`) and whether that URL answers (checked in parallel, 20 s timeout). `--local` skips the internet checks. Exit 1 if a local health check fails. |
| `scripts/ensure_all.sh [-q]` | Heals only what is down, in the same order, through each block's `ensure_running.sh` / `start_watchdog.sh` (see the table below). Silent, about 0.5 s, and changes nothing when all is up. Actions go to `logs/ensure_all.log`. One run at a time (`flock` on `~/.cache/strawberry/ensure_all.lock`). |
| `scripts/stop.sh --yes [app] [rag] [vision] [weather]` | Stops the blocks in reverse order (app → RAG → vision → weather) through their own `stop.sh`, watchdogs included. Without `--yes` it only prints a warning. |
| `scripts/release_dry_run.sh` | Release check, see `RELEASE.md`. |
| `integration/run_all.sh [--tag NAME]` | Whole-project run → `integration/reports/integration_<YYYY-MM-DD_HHMM>[_NAME].md`. Takes about 20 min. |

`ensure_all.sh` decides, per block:

| block | considered down when | healed by |
|---|---|---|
| weather (read-only block) | watchdog dead; or `:8050/health` fails; or the tunnel is dead while `run/tunnel.enabled` exists | its `start_watchdog.sh` (the loop's first pass starts what is missing), or its `ensure_running.sh` detached |
| vision | `:8030/health` fails; watchdog dead | its `ensure_running.sh` (stop + free port + start), waiting up to 180 s for the model, then `start_watchdog.sh` |
| RAG | Ollama `:11435/api/version`, API `:8010/health` or the tunnel is down; watchdog dead | its `ensure_running.sh` (no model pull), `start_watchdog.sh` |
| app | site `:8040/` or its tunnel down; watchdog dead | its `ensure_running.sh`; its idempotent `start_all.sh` for the watchdog |

A restarted quick tunnel gets a **new** public URL (`<block>/run/public_url`). For a stable URL, see `DEPLOY_OPTIONS.md`.

## Auto-recovery after a container restart (`~/.bashrc` hook)

The container's PID 1 is `sleep infinity`; there is no cron and no systemd. The block watchdogs are background shell
loops, so they die with the container. After the restart on 2026-11-05 10:13, the RAG, vision, app and Ollama
services stayed down for 5 days. The hook below brings them back as soon as anyone opens an interactive shell.
That includes an SSH login and a new terminal in the IDE.

```bash
# >>> strawberry ensure_all >>>
...
# <<< strawberry ensure_all <<<
```

(the block sits at the end of `~/.bashrc`). It:
- runs only in **interactive** shells (`$-` contains `i`; scripts and `bash -c` are not affected);
- runs at most **once per 10 minutes**: the epoch of the last launch is in `~/.cache/strawberry/ensure_all.stamp`,
  read with the `read` builtin; `ensure_all.sh` itself also takes a `flock`, so two shells never heal at once;
- starts `scripts/ensure_all.sh -q` in the **background** (`( nohup … & )`, so there is no job-control message) and
  prints nothing;
- costs about 1 ms. Measured 2026-11-10 with 25 runs of `bash -i -c true` each (median):

| case | median ms |
|---|---|
| `.bashrc` without the block (saved copy) | 8.2 |
| block skipped (`STRAWBERRY_NO_ENSURE=1`) | 8.3 |
| block, stamp fresh (no launch) | 8.4 |
| block, stamp older than 10 min (launches `ensure_all.sh`) | 9.4 |

Test of the down case (2026-11-10): `app/scripts/stop.sh site` → site HTTP 000. Set the stamp to `0`, then open
`script -qc "bash -i -c true"`: the shell printed 0 bytes, and the site answered HTTP 200 about 1 s later.
`logs/ensure_all.log` shows `app: site or tunnel down → app/scripts/ensure_running.sh`.

**Skip it once:** `STRAWBERRY_NO_ENSURE=1 bash -i`.
**Remove it:** delete everything from `# >>> strawberry ensure_all >>>` to `# <<< strawberry ensure_all <<<`
(both lines included) in `~/.bashrc`, e.g.
`sed -i '/^# >>> strawberry ensure_all >>>$/,/^# <<< strawberry ensure_all <<<$/d' ~/.bashrc`, then
`rm -rf ~/.cache/strawberry`. A copy of `~/.bashrc` from before the block is in
`~/.cache/strawberry/bashrc.backup.20261110`.

Limit: nothing happens until someone opens an interactive shell. A server with no logins stays down. Only a host
service (cron `@reboot`, systemd, or a container restart policy with a real init) closes that gap. See
`DEPLOY_OPTIONS.md`.

## Integration checks

`integration/run_all.sh` runs:
1. offline block tests, in parallel: RAG `pytest`, vision `unittest`, weather `pytest` (read-only:
   `-p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`), app `flutter test`;
2. live checks, one after another (they share the RAG API's 10 requests/min): RAG `scripts/demo_check.sh` (READY /
   NOT READY), RAG `kb e2e` (nohup; it fails if any scenario fails), `integration/check_contracts.py`;
3. `scripts/status.sh`.

`integration/check_contracts.py` runs with `strawberry-rag/.venv/bin/python`:
- weather `GET /risk` for the 20 pest_groups of the 21 pests, × the 8 strawberry counties. Hoplia beetle and
  weevils share `root_weevils_and_beetles`, so those two are also asked by `pest=`. Each answer is validated
  against `strawberry-rag/contracts/risk_response.schema.json`, and the report gives the `risk_status`/level
  distribution. Paced at 2 s (the limit is 60/min).
- every demo photo of the app site (`/demo/demo.json`) is sent to `POST :8040/app-api/analyze`, paced at 7 s (the
  limit is 10/min) with retries on 429. Each answer is validated against `contracts/analyze_response.schema.json`.
  Its `risk` (level, risk_status, reason, rule_source, pest_group, date) is compared with a direct weather call.

The demo photos have cached advice, so analyze calls normally spend no cloud LLM quota. The RAG `demo_check.sh` and
`kb e2e` do send a few questions through the cloud chain: about 5 OpenRouter free requests for both together,
judging by the coordinator's 01:25 baseline (45/50 left afterwards).
