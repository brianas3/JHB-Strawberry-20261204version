# Poster content: Strawberry Pest Advisor

Draft, 2026-11-10. Text for the poster at the booth session; layout is left to the designer. Every number has its
source in an HTML comment. `[PLACEHOLDER: …]` marks facts not found in the repository.

**Logistics (from the owner's notes; confirm with the lecturer):** booth poster session Monday 14 December 2026,
10:00–13:30, Si Wei Hall: poster plus a live demo on the table, no slides. Poster draft to the lecturer in week 14
(±7–11 December). <!-- Project Documents/Summary/01_proyek_jadwal_tim.md, "Jadwal semester" -->

| Open fact | Placeholder |
|---|---|
| Poster size and orientation | `[PLACEHOLDER: poster size, e.g. A0 portrait? confirm with lecturer]` (TODO E9, Summary/07 A13) |
| Team names and roles | `[PLACEHOLDER: team names]`; the 30 Oct deck lists Group 1 as Andrew (112zu1026), Bernard (114266019), Farhan (115703156) |
| Course and lecturer | `[PLACEHOLDER: course name/code]`; the 30 Oct deck says "Practice of Generative AI & Data Science"; `[PLACEHOLDER: lecturer]` |
| University / logos | `[PLACEHOLDER: NCCU and JH Biotech logos, permission to use the JH logo]` |
| Demo URL for the QR code | `[PLACEHOLDER: stable demo URL]`: today's app URL is a quick tunnel that changes on restart (`app/run/public_url`); use the stable domain (PLAN #22) or the offline booth laptop (TODO E8) |
<!-- team and course: Project Documents/JH_Biotech_AI_Proposal_Progress_2026-10-30.pdf p.1 -->

---

## Title block

**Snap a strawberry pest, get advice you can check**
Photo identification, cited UC IPM advice and weather risk for California strawberry growers

`[PLACEHOLDER: team names]` · `[PLACEHOLDER: course name]`, National Chengchi University · in partnership with
JH Biotech, Inc. · Fall 2026

---

## 1. The problem

- A grower finds an insect or mite on a strawberry plant. What is it, and what should they do?
- A wrong answer is costly: the wrong spray wastes money, harms beneficial insects and can break label law.
- JH Biotech asked for three things: **identify** the pest from a photo, **predict** the regional risk from the weather,
  **recommend** treatment grounded in trusted guides and JH product labels.
- Scope: the **21 insect and mite pests** on UC IPM's strawberry page. Diseases, weeds, other crops → "ask an expert".
<!-- Project Documents/JH_Biotech_AI_Proposal_Progress_2026-10-30.pdf p.2; docs/GOALS.md -->

---

## 2. How it works (pipeline figure)

**Figure description for the designer.** A left-to-right strip of six boxes with one photo flowing through it, and a
"Plan B" exit under each box (orange) where the system stops safely:

| # | Box | What it does | Plan B exit |
|---|---|---|---|
| 1 | Phone app | Grower takes a photo, picks a county | — |
| 2 | Photo check | Readable? Sharp enough? | "Retake the photo" |
| 3 | Vision model (BioCLIP 2) | Possible pest + confidence; is the photo like the ones it learned from? | Unsure or unfamiliar → "ask an expert" |
| 4 | Scope check | A pest we advise on? | Disease, whitefly, beneficial insect → "ask an expert", no advice |
| 5 | UC IPM knowledge + LLM | 481 UC IPM passages; the LLM writes steps, each citing a passage; code and a second LLM check every claim | Step not backed by its source → removed |
| 6 | Code adds | Weather risk for the county today; JH products verified for the pest | Service down → "risk unavailable"; no verified product → "pending JH review" |

Output card at the right: *"Possible spider mites: an AI photo prediction, not a confirmed diagnosis"* → check in the
field → talk to a PCA before spraying → IPM steps with UC IPM source chips → today's risk.

**Side note on the figure:** "The LLM never sees the photo and never chooses a product."
<!-- Project Documents/JH_Biotech_AI_Proposal_Progress_2026-10-30.pdf p.4 (Plan A / Plan B figure); message text: strawberry-rag/reports/e2e_2026-11-10.md E1; Project Documents/Summary/02_sistem_dan_status_live.md -->

---

## 3. Key results

**① 85% of real strawberry photos get correct advice; only 2% get wrong advice.**
206 public photos of pests on real strawberry plants, run through the whole system: 85% correct, 10% sent to an
expert, 3% "no pest seen", 2% wrong advice. The first model (ConvNeXt) got 69% correct.
<!-- strawberry-rag/reports/photo_eval_final_k2_2026-10-25.md; strawberry-rag/reports/photo_eval_old_convnext_2026-10-25.md -->
<!-- Rerun 2026-11-10 after the overnight fixes: identical counts (strawberry-rag/reports/photo_eval_overnight_2026-11-10_2026-11-10.md). JH sent no field pest photos (strawberry-vision/docs/JH_PHOTOS.md). -->

**② 97% accurate on 3,226 held-out photos, in 0.5 s on a normal CPU.**
BioCLIP 2 fine-tuned on 18,813 public photos, split by photographer so the test is fair. Pretraining on organism photos
beat every ImageNet model we tried.
<!-- strawberry-vision/runs/production/report.md (test accuracy 0.9712); strawberry-vision/runs/benchmark.md (499.4 ms CPU); strawberry-vision/README.md lines 81, 89, 116 -->

**③ Advice you can check.** The right pest is in the top 5 passages for 95.5% of held-out questions; about 3 in 4
advice steps are fully backed by the cited UC IPM passage, and unsupported steps are removed. All 14 acceptance
scenarios pass.
<!-- strawberry-rag/README.md lines 134-136 (held-out #1 top 5 0.955); strawberry-rag/reports/answer_eval_variance_t2_heldout.md (0.765); strawberry-rag/reports/e2e_2026-11-10.md (14 pass) -->
<!-- Checked 2026-11-10: 14/14 again after that night's fixes (strawberry-rag/reports/e2e_2026-11-10_032928.md); 7B rerun mean 76.8%, still "about 3 in 4" (strawberry-rag/reports/faithfulness_experiment_2026-11-10.md); RAG tests 163 pass (integration/reports/integration_2026-11-10_0325_final.md) -->

**④ Weather risk for all 21 pests in all 58 California counties,** from Open-Meteo and UC IPM's own degree-day models;
back-checked on 2023–2025: 8 of 8 seasonal checks pass.
<!-- strawberry-weather/README.md; strawberry-weather/reports/backcheck_2026-11-01.md -->

Optional small chart: the three photo sets as stacked bars (correct / expert / no pest / wrong): real strawberry 85 /
10 / 3 / 2; close-up sample 94 / 5 / 0 / 1; unsupported pests 4 / 79 / 0 / 17 (percent).
<!-- strawberry-rag/reports/photo_eval_final_k2_2026-10-25.md -->

---

## 4. Try it

`[PLACEHOLDER: QR code → stable demo URL]`
<!-- The QR of the day's app URL: app/scripts/booth_qr.py (see app/BOOTH.md); quick-tunnel URLs change on every tunnel restart, so make it on the day -->

"Scan the code, pick a sample photo or take one of our printed pest cards, and see the answer." `[PLACEHOLDER:
printed sample cards, if the team makes them]`

Booth backup: offline demo laptop and a recorded video (TODO E8). `[PLACEHOLDER: confirm the booth setup]`
<!-- Since 2026-11-10: an offline replay build of the app (11 sample photos with recorded answers, no network) and a 57 s backup video exist; runbook app/BOOTH.md -->

---

## 5. Honest limits

- **Field photos:** 97% on close-ups but 87% on pests on real strawberry plants; spider mites 80% (15 photos). JH field
  photos are the fix. <!-- strawberry-vision/runs/production/report.md -->
- **Look-alikes we don't cover:** 17% of 250 photos still get advice for the wrong pest (mostly look-alike
  caterpillars and cyclamen mites). <!-- strawberry-rag/reports/photo_eval_final_k2_2026-10-25.md -->
- **Not a diagnosis:** the model recognises the organism, not damage; every answer says "talk to a PCA before spraying".
- **Reviews pending:** advice, weather cut-offs and JH products all await a JH agronomist.
- **Educational use only today:** 69% of training photos are non-commercial (CC BY-NC); UC IPM text is licensed for
  education. <!-- strawberry-vision/README.md line 207; https://ipm.ucanr.edu/GENERAL/copyright.html -->

---

## 6. Acknowledgements

JH Biotech, Inc. for the problem, product documents and reference photos; UC Statewide IPM Program for the pest guidance
(© Regents of the University of California, used for education); iNaturalist observers (photo credits in the project's
licence list); Open-Meteo weather data (CC BY 4.0). `[PLACEHOLDER: lecturer and other thanks]`
<!-- strawberry-rag/docs/JH_CATALOG.md line 3; strawberry-weather/README.md "Data and licences" -->
