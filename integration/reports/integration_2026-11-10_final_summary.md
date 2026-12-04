# Final integration check, 2026-11-10 (after all block workers)

Run by the app worker for the integration-ops follow-up (`task_17b10b62ae39`), 03:25–03:40 CST.
Read-only for block code. No service was started, stopped or restarted.

- Final run: [integration_2026-11-10_0325_final.md](integration_2026-11-10_0325_final.md) (`integration/run_all.sh
  --tag final`, 03:25:54, 10 min, **0 failing checks**).
- Contract details: [contracts_2026-11-10_0325_final.md](contracts_2026-11-10_0325_final.md).
- Baseline: [integration_2026-11-10_0136_baseline.md](integration_2026-11-10_0136_baseline.md) (01:36, 2 failing
  checks).

## Before / after, check by check

| check | baseline 01:36 | final 03:25 | change | cause |
|---|---|---|---|---|
| rag pytest | **FAIL**: 2 failed / 158 passed | **pass**: 163 passed | fixed | rag worker: `contracts/openapi.json` regenerated (`kb contracts`: optional `X-KB-Via` header), and `tests/test_contracts.py` updated for the new rule "confidence required with a label" (PLAN #3). The baseline failures were its work in progress (`kb/advisor.py` / API changed at 01:31). |
| vision unittest | **FAIL**: 31 run, 4 errors (`sv.multicrop`, `sv.croprej` not found) | **pass**: Ran 49, OK | fixed | vision worker #16: experiment code moved to `sv/experiments/`; `tests/test_pipeline.py` split into 6 files (48 tests). The 49th test is from `tests/test_evaluation.py`, changed at 03:05 by the vision retrain follow-up. The vision README still says 48 (doc drift, not a failure). |
| weather pytest | pass, 94 | pass, 94 | same | weather is read-only tonight |
| app flutter test | pass, 28 | pass, 28 | same | the app's later changes (replay build) added tests outside `test/`: `test_replay/`, 3 tests, run with `--dart-define=REPLAY=true` |
| rag demo_check | pass: READY, 13/0/0 | pass: READY, 13 pass / 0 degraded / 0 fail → `strawberry-rag/reports/demo_2026-11-10_032742.md` | same | |
| rag kb e2e | pass: 14/0/0 | pass: 14 pass / 0 degraded / 0 fail → `strawberry-rag/reports/e2e_2026-11-10_032928.md` | same | |
| contracts: weather /risk | pass: 176 calls, 0 HTTP / 0 schema errors; low 114, medium 21, high 1, no_rule 24 | pass: identical counts and distribution | same | |
| contracts: app /app-api/analyze | pass: 11/11 valid, risk = direct weather call | pass: 11/11, same statuses and labels; only the seconds column differs; 0 retries on 429 | same | |
| status | pass: 5 rows healthy, 3 URLs answer | pass: same (RAG API pid 1724163 → 1769349) | same | the RAG API was restarted at 02:59:19 onto the final overnight code (coordinator's note) |

**Regressions: none.** The two baseline failures are fixed. Every live check gives the same result as at 01:36.

## End state (03:30–03:40)

- **`scripts/status.sh`** (03:30, exit 0):

  | block | port | health | pid | watchdog | public URL | answers |
  |---|---|---|---|---|---|---|
  | weather | 8050 | ok | 834754 | alive | https://titled-riverside-argue-glad.trycloudflare.com | yes |
  | vision | 8030 | ok | 1727870 | alive | – | – |
  | rag-api | 8010 | ok | 1769349 | alive | https://attacks-sponsor-tribal-heather.trycloudflare.com | yes |
  | rag-ollama | 11435 | ok | 1699160 | – | – | – |
  | app-site | 8040 | ok | 1719201 | alive | https://conscious-crest-focal-latina.trycloudflare.com | yes |

- **Public URLs:** RAG `/health` 200 (0.09 s), weather `/health` 200 (0.32 s), app `/` 200 (0.13 s); app → API
  `/health` through the app's public URL 200. Same three URLs as at the baseline, so no tunnel restarted.
- **Live models:**
  - Vision `/health`: `bioclip2:20261025-004148_bioclip2_k2_bioclip_ft_large`, the champion; nothing promoted.
  - RAG `/health`: 481 chunks, fingerprint `1ef72288e513f459`, no provider cooling down, OpenRouter free 34/50 left.
- **Proxy header and per-phone rate limit** (03:36, empty POSTs: they fail validation with 422 after the rate
  limiter has counted them, so no photo check and no LLM call):
  - Via the app site (:8040) with `cf-connecting-ip: 198.51.100.71` ("phone A", a documentation address), 11
    posts gave `422 ×10, then 429`. Right after, "phone B" (`198.51.100.72`) got 422, not 429. So the API counts
    each phone separately.
  - The API trusts `cf-connecting-ip` only together with `X-Proxy-Secret` (`kb/api.py client_id`). So this proves
    the site sends the secret.
  - Control: the same "phone A" header sent straight to :8010 without the secret got 422, not 429. It was counted
    under 127.0.0.1, so the spoofed header is ignored.
- **Disk:** `df -h /workspace` shows **18 G free** (1.8T total, 99 % used). It was 20 G at 01:25. About 1.2 G of
  the drop is the vision retrain run folder `strawberry-vision/runs/20261110-030622_bioclip2_exp_overnight`
  (allowed: one new checkpoint tonight). Above the 12 G floor.
- **GPU 0: not idle.** 100 %, about 15–28 GB, used by the **vision retrain experiment** `sv retrain --no-promote
  --tag exp_overnight --gpu 0` (pid 1775016, started 03:06:15, log `strawberry-vision/logs/retrain_exp_overnight.log`).
  - It was dispatched by the coordinator (`.overnight/specs/vision-retrain-exp.md`, deadline 05:30). It finished
    10 epochs at 03:29:25 and was in evaluation at 03:35.
  - It should keep running; it is the one remaining legitimate job.
  - GPU 1 (other user) also shows 100 % / 41 GB; not ours.

**Vision tests and the retrain.**
- I read the coordinator's note ("run the vision unit tests on CPU, `CUDA_VISIBLE_DEVICES=""`") only after the
  run, and `integration/run_all.sh` does not set it.
- Still, every model-loading vision test pins the CPU: `Predictor(device="cpu")` in `tests/test_production.py:28`,
  `evaluate_run(..., device="cpu")` in `tests/test_evaluation.py`, and `tests/test_experiments.py:89`. So the tests
  did not use the GPU.
- The overlap still cost the retrain about 12 s of CPU contention: epoch 10 took 149.3 s against about 137 s for
  the others. Its training finished at 03:29:25 (10 epochs, best val macro recall 0.9524), and it went on to
  evaluation.
- Recommendation: run vision_unittest with `env CUDA_VISIBLE_DEVICES=` in `run_all.sh`, so a future test that
  forgets `device="cpu"` cannot touch a GPU. Not changed tonight, so as not to alter the script after the final run.

### Processes started tonight that are still running

| process | pid | should it run? |
|---|---|---|
| the five services, three tunnels, four watchdogs in the table above (weather's watchdog 834846 is older) | – | yes |
| vision `sv retrain --no-promote --tag exp_overnight` and its 20 DataLoader workers | 1775016 | yes, until it ends (sanctioned experiment, deadline 05:30). Its pid file `logs/run/retrain_exp_overnight.pid` holds 1775015 (the launcher shell, already exited), not the python pid: kill the process group or 1775016 if it ever has to be stopped |
| orca/omp agent shells, `coord_wait.sh` | – | the orchestration itself |

Nothing else is running.
- No nohup job left from any worker: `kb e2e` runs finished, no Chrome, no flutter, no http.server; the app's
  replay server was stopped.
- The weekly iNat collector is not running (`weekly.pid` 1266998 is gone).

**Zombies, not running processes.** `ps` shows 242 defunct (`Z`) processes started tonight: 164 chrome-headless,
29 bash, 21 dart, 10 pt_data_worker, 8 python, 6 python3, 2 uvicorn, 1 sh, 1 sshd. Across all users there are
3,597, the oldest about 4.7 days old.
- Cause: PID 1 in this container is `sleep infinity`, which never reaps orphans, so every exited child of a
  detached process stays a zombie. These come from QA browsers, old API processes, and flutter's analysis server.
- They hold no memory or CPU and cannot be killed, only reaped by their parent. The pid cgroup has 8,844 of
  431,913 in use, so there is no risk tonight.
- Owner: run the container with an init (`docker run --init` / `tini`) at its next restart. This is the same root
  cause as the scripts' "zombie counts as dead" rule.

## Release dry run (`scripts/release_dry_run.sh`, 03:28, exit 0)

| block | files 01:37 | MB 01:37 | files 01:55 (ops report) | files 03:28 | MB 03:28 |
|---|---|---|---|---|---|
| root | 19 | 0.2 | – | 27 | 0.4 |
| strawberry-rag | 439 | 25.8 | – | 478 | 27.6 |
| strawberry-vision | 324 | 35.5 | – | 358 | 37.7 |
| app | 110 | 1.0 | – | 143 | 2.2 |
| strawberry-weather | 67 | 0.4 | – | 67 | 0.4 |
| **total** | **959** | **62.9** | **996 / 65.1 MB** | **1073** | **68.3** |

- Secret scan: 1,073 files against 10 token patterns, `KEY=` literals and the 4 `.env` values (which include the
  new `KB_PROXY_SECRET`). **0 findings.** `.env` files that would be added: 0. `.git/index` unchanged (none
  exists).
- Files over 5 MB: still only the 3 documented exceptions (`data/inat/photos.jsonl`, `data/manifest.csv`,
  `vectordb/chroma.sqlite3`). **RESULT: OK.**
- Tonight's new large items stay out of the commit:
  - the vision retrain run (1.2 G, `runs/`)
  - `app/build/` and `app/demo_video/` (git-ignored)
  - `app/assets/fonts/source/Archivo[wdth,wght].ttf` (659 KB) is added. It is the original font kept for re-cutting
    (OFL), well under 5 MB.
  - `app/replay_data/` (948 KB, 11 CC BY-NC demo photos already in the RAG demo, plus recorded answers) is
    added on purpose for the offline booth build. That is fine only while the repo stays private, the same
    condition as the other CC BY-NC photos (`docs/release/RELEASE.md`).
- Full output: `logs/release_dry_run_final.log` (root `logs/`, ignored).

## Notes for the owner

- No regressions; nothing to fix in any block.
- Doc drift found:
  - `strawberry-vision/README.md` says "48 tests"; there are 49 since `tests/test_evaluation.py` changed at 03:05.
  - `strawberry-vision/logs/run/retrain_exp_overnight.pid` stores the launcher pid, not the training process.
- GPU 0 frees itself when the retrain experiment ends (by 05:30). Re-check `nvidia-smi` in the morning.
- The zombie build-up needs an init process in the container (see above).
