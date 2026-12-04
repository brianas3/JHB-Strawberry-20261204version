# TODO

Remaining work to finish `strawberry-project`. Item numbers `#N` refer to `docs/PLAN.md`; `A#` to
`Project Documents/Summary/07_hal_terbuka.md`. `(you)` = only the owner can do it.

Each epic owns the folders on its **Touches** line, so epics can run in parallel sessions. Items marked
⚠ touch another epic's folder: coordinate first.

---

## Overnight run 2026-11-10 (01:00–07:00 CST)

Supervised Orca run `run_f317cbaddde7`. Worker specs and reports: `/workspace/users/genai01/.overnight/`
(`specs/`, `reports/`, `COMMON.md`).

**State found at 01:10**
- The container restarted on 5 Nov 10:13; RAG, vision, app and Ollama had been down since then (weather was restarted
  by hand on 6 Nov). All restarted at 01:17. New quick-tunnel URLs are in each block's `run/public_url`.
- Baseline after the restart: RAG `demo_check.sh` READY (13/13), `kb e2e` 14/14 with real weather risk (A5, first run
  since weather was connected).
- New since 2 Nov: JH's Dropbox folder (6 Nov: ~200 pest/disease photos + product labels; Ben used only the labels,
  `strawberry-rag/docs/JH_CATALOG.md`); the weather block's owner asked for sourced thresholds only (6 Nov, unanswered).

**Decisions taken for the owner**
- No commits in the project's git. A separate safety snapshot (baseline before any change) lets every overnight change
  be diffed or reverted: `git --git-dir=/workspace/users/genai01/.overnight/strawberry-snapshot.git diff`.
- `strawberry-weather/` and Ben's product files are another person's work: read-only tonight; proposals only.
- Nothing is promoted tonight: no new vision model or τ, no new RAG prompt version. Bug fixes go live.
- PLAN #4 contract: shared `KB_PROXY_SECRET` in `strawberry-rag/.env` and `app/.env`; the app site sends
  `X-Proxy-Secret`, and the API trusts `cf-connecting-ip` only with it.

| Worker | Epic / items | Follow-up task |
|---|---|---|
| rag | E2: #1, #2, #3, #10, #4, #5, #6, #7, #8, contract tests; #9 experiment if time | — |
| vision | E3: #11, #16, #12, #13, #14, #15 | live model on JH field photos (spider mite / lygus vs the 0.85 target), τ analysis |
| jh-photos | E3: JH Dropbox photos → manifest, duplicates vs training data, label mapping; #17 field-photo sources | — |
| app | E1/E4: #4 app side, A4 risk label + basis, Share tests, load size, headless QA | E8: offline replay build, backup video, booth runbook |
| weather-research | E5: sourced-threshold research + proposal for the weather owner (`docs/research/`) | — |
| integration-ops | E6/E7: root start/status/stop/ensure scripts, auto-recovery after restarts, integration checks, release prep (dry run only), #22 options | final integration run, before/after |
| deliverables | E9/E10: #19 JH requests, #20 production proposal, paper draft, poster | #23 docs sweep (PLAN, TODO, Summary) |

Still for the owner after the run: git identity + GitHub repo (E7), OpenRouter key rotation (A9), phone camera and
Share test, 30 Oct presentation outcome (A16), Ben's **four** product questions (`strawberry-rag/docs/JH_CATALOG.md`),
A3 (weather ownership), promoting any experiment (none was promoted tonight).

**Result (docs sweep 03:40–04:00, coordinator follow-ups until 05:20).**
- Final integration run: 0 failing checks; the baseline's two failures (RAG pytest, vision unittest) are fixed; all
  services healthy; release dry run OK. Report: `integration/reports/integration_2026-11-10_final_summary.md`.
- PLAN status lines and the score re-estimate (RAG ±86% → ±90%, vision ±79% → ±87%) are in `docs/PLAN.md`.
- What changed in which document: `/workspace/users/genai01/.overnight/reports/docs-sweep.md`.
- After the sweep: the 649-photo end-to-end run was repeated (identical counts); a second #9 round found one passing
  option, self-check (not promoted); doc drift fixed and Summary 03/04/05/08 got a "Pembaruan 10 Nov" section. The
  RAG API was restarted onto the final code at 05:04: `demo_check.sh` READY 13/13 and `kb e2e` 14/14
  (`strawberry-rag/reports/e2e_2026-11-10_050643.md`).

Tags: ✔ = done tonight (evidence after the dash); `(new)` = found by tonight's reports.

---

## E1 · Integration and end-to-end checks
Touches: `app/lib/`, `strawberry-rag/contracts/`, `strawberry-rag/kb/e2e*`, QA scripts

- [x] Fix risk label: `risk_status: no_rule` / `no_data` shows "Not connected yet" (A4). ✔ App `riskLine()`: level +
  "Weather-based" / "Seasonal (calendar)", or "No weather rule for this pest" / "No weather data" with the reason;
  8 widget tests (`.overnight/reports/app.md` §1.2)
- [x] Rerun `kb e2e` E1–E13 against the live API with real weather (A5). ✔ 14/14
  (`strawberry-rag/reports/e2e_2026-11-10_014849.md`, again at `e2e_2026-11-10_032928.md`)
- [x] Rerun `scripts/demo_check.sh` → READY. ✔ 13/0/0 (`strawberry-rag/reports/demo_2026-11-10_032742.md`)
- [x] Rerun the end-to-end photo eval (real photos → advice + risk). ✔ 649 photos through `/analyze` on 2026-11-10,
  identical to 25 Oct: test_context 85% correct / 10% referred / 3% missed / 2% wrong advice; unsupported 17% wrong
  advice (`strawberry-rag/reports/photo_eval_overnight_2026-11-10_2026-11-10.md`)
- [x] Rerun app QA: 11 sample photos, risk section, History, Share. ✔ 25/25 local and 25/25 public
  (`.overnight/reports/app.md` §1.5)
- [x] Contract test: validate live weather `/risk` answers against `contracts/risk_response.schema.json` in RAG tests.
  ✔ `strawberry-rag/tests/test_live_contracts.py` with recorded fixtures; integration check: 176 live calls, 0 errors
- [x] Contract test: `/app-api/analyze` answer for rated / no_rule / no_data against `analyze_response.schema.json`.
  ✔ `test_analyze_from_recorded_risk_follows_the_response_contract[3]`
- [x] (new) Whole-project integration run. ✔ `integration/run_all.sh`; final run 0 failing checks
  (`integration/reports/integration_2026-11-10_0325_final.md`)
- [x] (new) Run the vision unit tests with `CUDA_VISIBLE_DEVICES=` in `integration/run_all.sh`. ✔ Done 2026-11-10
  (`integration/run_all.sh`, vision_unittest line)

## E2 · RAG quality and hardening
Touches: `strawberry-rag/`

- [x] #1 answer with all steps rejected → `sources_only`, not "answered". ✔ (PLAN #1 status)
- [x] #2 broken LLM output must not return HTTP 500. ✔
- [x] #3 validate inputs to `/analyze` and the MCP tool. ✔ (now stricter: confidence required with a label)
- [x] #10 script and doc fixes. ✔
- [x] #4 rate limit can't be dodged + constant-time key check. ✔ RAG and app site; live per-phone check passed
- [x] #5 provider cooldown under load (LLM thread pool). ✔
- [x] #6 separate test traffic from real usage in logs. ✔ (lines from before tonight are not re-tagged)
- [x] #7 Groq token counter + automatic brake (A6). ✔
- [x] #8 tests for decision logic, isolated from real data. ✔ 65 → 163 tests (170 after the second #9 round)
- [ ] #9 answer faithfulness experiment. Done as experiments, nothing promoted: (d) prompt `.7` rejected; (a) rewrite
  rejected; **(b) self-check passes** dev 0.768 → 0.862 and held-out 0.732 → 0.793
  (`strawberry-rag/reports/faithfulness_experiment_2_2026-11-10.md`). (new, you) Decide whether to promote (b):
  repair writer, judge cost per answer, spot-read the repaired steps, prompt bump + advice cache regeneration
- [ ] Try `qwen/qwen3.8-27b` as 4th writer (A7). Partly: 2 dev runs 0.811 / 0.831, run 3 refused by the token brake;
  1,000 output tokens/min limit makes it a fallback at best
- [ ] Held-out eval set from JH's 30–50 real questions (when they arrive, E9)
- [ ] Reach code score ≥ 90%: now ±90% (estimate, PLAN §1); faithfulness (≈ 76% of steps fully backed) is the gap
- [ ] (new) Callers through the API's own quick tunnel all share the 127.0.0.1 rate-limit bucket. Option: put the
  API's public URL behind the same proxy pattern as the app (`.overnight/reports/rag.md` §4)
- [x] (new) Doc drift found by the deliverables review. ✔ `docs/DESIGN.md` §9 now says τ 0.1981 + familiarity gate;
  `docs/HARDWARE.md` latency restated from tonight's measurements; README held-out 0.636 is correct (21-pest view of
  `reports/retrieval_eval_before_t2_heldout_hybrid.md`), sources note added (`.overnight/reports/polish.md`)
- [ ] (new) The README/EXECUTION_LOG/ROADMAP dev "before" values 0.889 / 0.924 are in no report (the report gives
  0.923 / 0.94 on 26 in-scope queries); re-score with `kb eval` or reword (`.overnight/reports/polish.md` §1)

## E3 · Vision quality and hardening
Touches: `strawberry-vision/`

- [x] #11 reject huge / broken images (decompression bomb). ✔ demo photos byte-identical before/after
- [x] #16 move experiment code out of the live path. ✔
- [x] #12 choose models on validation only; side-effect-free retrain. ✔
- [x] #13 clean test sets + JH `group_id`. ✔ (see the new Kaggle item below)
- [x] #14 evaluation = live inference path. ✔ as-deployed numbers unchanged (test 0.971, test_context 0.874)
- [x] #15 tests for stateful parts. ✔ 31 → 48 (49 at the final run)
- [x] #17 field photo sources, links only, spider mite first (A8). ✔ `strawberry-vision/docs/FIELD_PHOTOS.md`:
  fewer than 10 open strawberry-field spider-mite photos exist. Your pick of sources is still open
- [ ] #18 retrain with field photos + rerun crop experiments. No field photos yet: JH's Dropbox pest photos are UC
  IPM library images (`strawberry-vision/docs/JH_PHOTOS.md`)
- [x] (new) Live model on JH's clean held-out set. ✔ recall 0.72 (40 photos), spider mite 4/5, 0 pest advice on 90
  disease photos; keep τ and the gate (`strawberry-vision/reports/jh_field_eval_2026-11-10.md`)
- [ ] (new) Group the Kaggle burst shots (same leaf in train and test) before the next retrain
  (`…/reeval_as_deployed_20261110/near_duplicates_20261110.md`)
- [ ] (new) Group the 46 mirrored Afzaal image pairs (23 across splits) before the next retrain
  (`strawberry-vision/data/jh_dropbox/afzaal_mirror_pairs.csv`)
- [ ] (new, you) Keep τ 0.1981 for the frozen-data model, or retrain on the grown manifest (20,714 images; τ would be
  0.2004). Never re-run `sv evaluate` on production in place (`.overnight/reports/vision.md` §4)
- [x] (new) Experiment-only retrain on the grown manifest (`exp_overnight`). ✔ Not promoted.
  - Validation tie: 0.951 vs 0.952.
  - Failed the unsupported-photo veto: 25.2% vs 21.2% labelled confidently.
  - Worse on test_context: 0.796 vs 0.845. Identical on the JH set.
  - Recommendation: do not promote; more iNaturalist data does not fix field photos
    (`strawberry-vision/reports/retrain_exp_2026-11-10.md`).
- [ ] (new, you) Delete or keep the experiment checkpoint `strawberry-vision/runs/20261110-030622_bioclip2_exp_overnight/`
  (1.2 GB; nothing links to it)
- [ ] (new) Get 1024 px copies of the 1,904 photos added on 2026-10-31 (download approval); the experiment trained on
  500 px copies for those
- [x] (new) Vision README test count. ✔ 49, verified (`.overnight/reports/polish.md`)
- [ ] Reach code score ≥ 90%: now ±87% (estimate, PLAN §1); needs field photos

## E4 · Grower app
Touches: `app/`

- [ ] Test the camera on a real phone (you: open URL, send screenshot)
- [ ] Test Share via Email / WhatsApp on a real phone (you). The link tests are done: special characters, long advice
  (`app/test/app_test.dart`, `share links` group)
- [x] #4 app side: forward client IP / rate limit in `app/server/site.py`. ✔ `X-Proxy-Secret` from `app/.env`
- [ ] Show JH products once `jh_products.yaml` is filled (now "Pending JH review") ⚠ after E9 Ben
- [ ] Optional: attach the photo to Share (`share_plus`, needs dependency approval)
- [x] Optional: reduce first load (~4 MB) for field signal. ✔ 3.54 → 3.40 MB through the tunnel: Archivo Latin
  subset (pixel-identical) and gzip in `site.py` (`.overnight/reports/app.md` §1.4)
- [ ] (new, you) Confirm the Archivo subset (`app/DEPENDENCIES.md`); decide on Brotli (≈ 0.75 MB less, needs a build
  tool)
- [ ] Optional: Spanish UI
- [ ] Optional: Android APK (needs Android SDK approval)

## E5 · Weather risk
Touches: `strawberry-weather/`

- [ ] Decide: this block vs Farhan's `strawberry-risk/`: official, temporary, or comparison? (A3, you)
- [ ] Apply JH agronomist review of team cut-offs (`docs/UC_IPM_NUMBERS.md`), spider mite + lygus first ⚠ after E9
- [x] Stop preview server on :8001 once the public URL is enough. ✔ Not running since the 5 Nov restart (no answer
  on :8001 at 03:47 on 10 Nov)
- [ ] Rerun back-check after any rule change (must stay 8/8)
- [ ] (new, weather owner) Review the sourced-threshold proposal `docs/research/weather_thresholds.{md,yaml}`.
  - 89 numbers: 68 are the team's own.
  - 74 proposals: keep 36, replace 16, demote 8, no_rule 12, add 2.
  - It also covers contradictions (thrips high tier, the "14 days at 77 °F" mite figure) and "weather suitability"
    wording.
- [ ] (new) The CIMIS legacy API's end date (31 Jul 2026) has passed; it timed out tonight. NWS answers
  (`docs/research/weather_thresholds.md` §5)

## E6 · Ops and deployment
Touches: root `scripts/`, each block's `scripts/` (start/stop/status only)

- [x] Kill the stale uvicorn on :8011 (A10). ✔ Gone since the 5 Nov restart (no answer on :8011 at 03:47 on 10 Nov)
- [x] One root `start_all` / `status` / `stop` for all 4 blocks in dependency order. ✔ `scripts/start_all.sh`,
  `status.sh`, `stop.sh --yes`, `ensure_all.sh` (`docs/release/OPERATIONS.md`)
- [ ] #22 stable URLs instead of 3 quick tunnels. Options are written (`docs/release/DEPLOY_OPTIONS.md`: named
  tunnel recommended; HF Spaces now paid); your decision
- [ ] Auto-start after server reboot. Partly: a `~/.bashrc` hook runs `scripts/ensure_all.sh` on the next interactive
  login. A restart with no login still needs a host-level init or cron (server admin)
- [ ] Rotate the OpenRouter key before anything goes public (A9, you)
- [ ] (new) The container's PID 1 (`sleep infinity`) never reaps: 3,597 zombie processes at 03:30. Ask the admin to
  run the container with an init (`--init` / tini) at its next restart
  (`integration/reports/integration_2026-11-10_final_summary.md`)
- [x] (new) The vision retrain pid file stored the launcher pid. ✔ Not repo code: an ad-hoc launch command tonight;
  nothing to fix (`.overnight/reports/polish.md`, item 4)

## E7 · Release and repository
Touches: root `.gitignore`, git history, model card
Depends on: E1 green. Commit only when asked.

- [x] `.gitignore` audit: `.env`, caches, `build/`, licensed photos, `run/`, `logs/`, large data. ✔ 1,367 files /
  957 MB → 1,073 files / 68.3 MB. `scripts/release_dry_run.sh`: no secrets, only 3 documented files > 5 MB
  (`docs/release/RELEASE.md`)
- [ ] Decide what ships: `weather.sqlite` (13 MB), vision model (1.22 GB → private Hugging Face model repo
  recommended, not Git LFS). The options and commands are in `docs/release/RELEASE.md`; your decisions
- [x] Vision model card. ✔ Draft `docs/release/MODEL_CARD_vision.md`
- [x] Feature commits, root first. ✔ 2026-11-10: 21 commits (root, RAG ×5, vision ×5, app ×4, ops, docs ×5) pushed
  one at a time to https://github.com/qosimtechlife/strawberry-project. Still out, pending their owners' OK:
  `strawberry-weather/` (A3), Ben's `strawberry-rag/data/jh/` and `strawberry-rag/docs/JH_CATALOG.md`
- [ ] GitHub repo. Partly: private repo created on `qosimtechlife`, default branch `main`. Open: invite the lecturer
  (you: their GitHub username). Must stay private: UC IPM text, CC BY-NC photos, `app/replay_data/`
- [ ] Upload model to Hugging Face (needs approval)

## E8 · Booth demo (14 Dec)
Touches: new `demo/` or root scripts; reads all blocks
Depends on: E1 green. Feature freeze proposed 4 Dec.

- [ ] Pick the demo laptop + check vision on CPU (~0.5 s/photo) (you)
- [ ] Offline mode: app + RAG + vision + cached advice + Ollama fallback, no tunnel (A15). Partly: an offline
  **replay** build of the app (the 11 sample photos with their recorded answers, no network:
  `app/scripts/build_replay.sh`, `serve_replay.sh`) is done; the full offline stack is not
- [ ] Weather offline fallback (cached DB snapshot)
- [ ] One "start demo" script
- [x] Backup demo video. ✔ `app/demo_video/booth_demo.mp4` (57 s, git-ignored; re-record per event)
- [ ] QR code + "How to try" page for the poster. Partly: `app/scripts/booth_qr.py` makes the QR of the day's URL;
  the page is not written. Runbook: `app/BOOTH.md`
- [ ] (new, you) Before the booth: copy `app/build/web_replay`, the video and the QR to the laptop; scan the QR with a
  phone; refresh the replay answers if they changed (`app/BOOTH.md`)

## E9 · Team and JH inputs
Touches: none (communication); results feed E2/E3/E4/E5

- [ ] Record the 30 Oct presentation outcome (A16, you)
- [ ] Confirm "Ben" = Bernard (A17, you)
- [ ] Ben fills `strawberry-rag/jh_products.yaml`, then `kb check-products` (4 open questions in
  `strawberry-rag/docs/JH_CATALOG.md`)
- [x] #19 draft requests to JH. ✔ `docs/JH_REQUESTS.md`, messages a–f + cover note. **Sending is yours** (directly or
  via the lecturer):
  - [x] field photos (with field/plot/date groups; says plainly the Dropbox pest photos are UC IPM library images)
  - [x] taxonomy / class approval
  - [x] cost of errors (sets τ)
  - [x] agronomist review: `strawberry-rag/reports/advice_review.csv` + weather cut-offs
  - [x] UC IPM text + commercial use permission
  - [x] 30–50 realistic test questions
- [ ] (new) Questions for UCCE advisors on the weather cut-offs: 11 drafted in `docs/research/weather_thresholds.md`
  §6 (10 for the JH agronomist)
- [ ] #21 connect teammates' parts (products, risk owner). Partly: our weather block is connected and
  contract-checked; products are not
- [ ] Old open questions: paper deadline, team roles, developer/validator matrix, poster size (A13)

## E10 · Course deliverables
Touches: `docs/`, `Project Documents/`
Depends on: most of E2–E8 near the end.

- [x] #20 production proposal: model, cost, 3 scenarios, licences (A14). ✔ Draft `docs/PRODUCTION_PROPOSAL.md`;
  re-check prices on the decision day; quality numbers re-checked 2026-11-10 (no marks left)
- [ ] Final paper (submitted via GitHub, after E7). Draft: `docs/paper/PAPER_DRAFT.md`, numbers refreshed
  2026-11-10. Open: authors, course details, template, figures
- [ ] Poster. Content draft: `docs/paper/POSTER.md`. Open: size, names, logos, QR
- [x] #23 documentation sweep. ✔ For the overnight run: PLAN, TODO, root README/CLAUDE, paper/poster numbers, Summary
  (`.overnight/reports/docs-sweep.md`); block docs were updated by their workers
- [ ] Optional: Indonesian version of `docs/PLAN.md` (A12)
