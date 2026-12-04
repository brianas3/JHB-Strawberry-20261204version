# Goals: JH Biotech strawberry invertebrate pest advisor

JH Biotech capstone, NCCU, Fall 2026. Status as of 2026-10-24. Time left: November–December 2026.

## Goal

A strawberry grower sends a photo, or types a question, and gets back four things:

1. **The possible pest group.** An AI prediction, never a confirmed diagnosis.
2. **Details, treatment and prevention steps**, each citing the UC IPM page it comes from.
3. **Today's weather risk** for that pest in the grower's county.
4. **JH Biotech products verified for that pest.** Only products whose label lists strawberry and that pest; otherwise "pending JH review".

The lecturer asked for strawberry only and a simple system. A working demo for a few pests beats a half-working system for all of them.

## Scope: the 21 UC IPM invertebrates

Source: [UC IPM strawberry page](https://ipm.ucanr.edu/home-and-landscape/strawberry/) → Pests and Disorders → Invertebrates. Every pest has knowledge-base pages. 16 can also be recognised from a photo; the other 5 are answered from a typed question.

| # | Pest | From a photo | KB `pest_group` |
|---|---|---|---|
| 1 | Aphids | yes | aphids |
| 2 | Armyworms | yes | armyworms |
| 3 | Broad mite and cyclamen mite | no: too few public photos; needs JH photos | cyclamen_and_broad_mites |
| 4 | Corn earworm / tomato fruitworm | yes | corn_earworm |
| 5 | Cutworms | yes | cutworms |
| 6 | Earwigs | yes | earwigs |
| 7 | Garden symphylans | no: lives in soil | garden_symphylans |
| 8 | Hoplia beetle | yes (one class with weevils) | root_weevils_and_beetles |
| 9 | Loopers | yes | loopers |
| 10 | Lygus bugs | yes (**JH priority**) | lygus_bugs |
| 11 | Nematodes | no: microscopic, in roots | nematodes |
| 12 | Pillbugs and sowbugs | yes | pillbugs_and_sowbugs |
| 13 | Snails and slugs | yes | snails_and_slugs |
| 14 | Spider mites | yes (**JH priority**) | spider_mites |
| 15 | Spittlebugs | yes | spittlebugs |
| 16 | Spotted-wing drosophila | yes | spotted_wing_drosophila |
| 17 | Strawberry crown moth | no: inside the crown | strawberry_crown_moth |
| 18 | Strawberry leafrollers | yes | leafrollers |
| 19 | Thrips | yes | thrips |
| 20 | Weevils | yes (one class with Hoplia beetle) | root_weevils_and_beetles |
| 21 | Wireworms | no: lives in soil | wireworms |

**Out of scope, everywhere.** These inputs get "outside this system's scope, ask an expert", never advice:
- plant diseases (powdery mildew, gray mold and others), other crops, weeds;
- invertebrates not on the list. Whiteflies, saltmarsh caterpillar and vinegar fly appear in UC IPM's agricultural guidelines but not on the 21-pest list.

The vision model keeps a **whiteflies** class, trained by us, so that whitefly photos are recognised and sent to an expert instead of being mislabelled as aphids or thrips. It also has rejection classes for strawberry diseases ("not an invertebrate") and for beneficials and other invertebrates ("may be beneficial, don't spray").

## MVP for November–December 2026

**In the MVP:**
- **Photo:** possible pest group for the 16 photo pests, with a confidence threshold τ. Below τ, unclear photo, disease, whitefly or beneficial → expert referral or "retake the photo".
- **Text:** cited UC IPM answers for all 21 pests, including the 5 soil, root and crown pests. Off-topic questions are declined.
- **One API:** `POST /analyze`, also exposed as MCP tools. It joins diagnosis, advice, risk and products by `pest_group`. The LLM writes only the text; products and risk levels are passed through by code.
- **Weather risk:** levels from the weather teammate's service. If it is down, the answer still comes back, with "regional risk unavailable".
- **Products:** the format and validation are ready. The table stays empty until Ben fills it with verified entries.
- **Demo slice:** spider mites and lygus bugs (JH priorities), end to end. The acceptance scenarios below are the definition of done.

**Not in the MVP:**
- recognising damage without the organism (stippling, cat-facing, bronzing, spittle foam alone);
- broad/cyclamen mite from a photo (needs JH photos);
- disease advice, other crops, weeds;
- several pests in one photo (one primary label only);
- small pests scattered over a whole field photo (for example aphids on a leaf underside in a small web photo): the model
  sends these to an expert. A multi-crop fallback and crop-level rejectors were tested on 2026-10-25 and rejected (more
  confident labels on unsupported photos); JH field photos are the fix (`strawberry-vision/README.md`);
- commercial use: 69% of the training photos are CC-BY-NC, the BioCLIP 2 backbone was pretrained on mixed-license images, and UC IPM text is licensed for educational use only;
- a stable public domain and auto-start after a server reboot;
- retraining on JH photos. Do it if the photos arrive in time; the pipeline is ready (`strawberry-vision` → `sv import-folder`, `scripts/retrain.sh`).

## Owners and hand-over contracts

| Block | Owner | Hands over | Contract |
|---|---|---|---|
| `strawberry-vision/`: photo → pest label | repository owner | `POST /vision` → label, confidence, `image_ok`, `target_type`, `note` | `strawberry-rag/contracts/vision_response.schema.json`; labels from `strawberry-rag/labels.yaml`; τ = RAG `diagnosis_min_confidence` |
| `strawberry-rag/`: UC IPM knowledge base, LLM answer, `POST /analyze`, MCP | repository owner | the four-part answer + diagnosis log | `strawberry-rag/contracts/analyze_response.schema.json`, `contracts/openapi.json`, `docs/INTEGRATION.md` |
| `strawberry-rag/jh_products.yaml` (content) | Ben | verified JHB products per `pest_group` | format and validation in `strawberry-rag/docs/JH_PRODUCTS.md` |
| `strawberry-risk/`: weather API + UC IPM rules, no ML | Farhan (weather) | `GET /risk?county=&pest_group=&date=` → level + reason | `strawberry-rag/contracts/risk_response.schema.json` |
| `app/`: mobile web app for growers (Flutter; Android/iOS later), photo → recommendation, history | repository owner | shows `message` first, then the four parts; its own site and public URL (`app/scripts/start_all.sh`) | `analyze_response.schema.json` |

The blocks meet only through `labels.yaml`, `contracts/` and the RAG config (`integration.vision_url`, `integration.risk_url`, `diagnosis_min_confidence`). No block imports another block's code. Nobody edits another member's folder.

## Acceptance scenarios

Run with `python -m kb e2e` in `strawberry-rag/` against the running API. It writes `reports/e2e_<date>.{json,md}`. **Status 2026-10-25: 14/14 pass** with the production BioCLIP 2 vision model, run K2 (E1–E12 plus E12b, a truncated JPEG, and E13, a whitefly question): `strawberry-rag/reports/e2e_2026-10-25_115118.md`.

| ID | Given | Then |
|---|---|---|
| E1 | a spider-mite test photo + a county | status `answered`; the message starts "Possible Spider mites: an AI photo prediction, not a confirmed diagnosis"; every step cites a UC IPM source; a `risk` field is present; `jh_products` is empty and the note says "pending JH review" |
| E2 | a lygus-bug test photo + a county | same as E1, for Lygus bugs |
| E3 | a strawberry disease photo | status `unknown_label`; talk to an expert; no advice steps |
| E4 | a healthy strawberry photo | status `healthy`; the message says no pest was recognised and health is not verified |
| E5 | a test photo whose confidence is below τ | status `low_confidence`; talk to an expert; no advice steps |
| E6 | a whitefly test photo | out of scope (`unknown_label`); talk to an expert; no advice steps |
| E7 | "How do I control wireworms in strawberries?" | answered; at least one cited source is a wireworms page |
| E8 | "How can I prevent slugs?" | answered; cites snails-and-slugs pages (the cultural tips page may also be cited) |
| E9 | "How do I treat gray mold?" | declined as out of scope (`not_found`) |
| E10 | E1, with the risk service at an unreachable URL | still `answered`; risk status `unavailable` |
| E11 | E1, with `scripts/mock_partners.py` as the risk service | the risk level and reason equal the mock's, unchanged |
| E12 | a corrupt or non-image file | a clear "retake the photo" answer or a 4xx error; no crash |
| E13 | "How do I control whiteflies on strawberries?" | declined as out of scope (`not_found`) |

## Open questions for JH Biotech

From `strawberry-vision/docs/TAXONOMY.md` → "Decisions that need a JH agronomist", plus the product and knowledge items:

1. **The official class list.** Keep, merge or drop classes; for example, one "caterpillars" class instead of five. Add cyclamen mite once JH photos exist?
2. **Damage without the organism.** Must the product recognise stippling, cat-facing, bronzing or foam? If so, which damage classes, and what counts as a confirmed cause?
3. **The cost of errors.** A wrong spray recommendation versus an expert referral: this sets τ.
4. **Confirmation of the assistant's visual review** of the 198 strawberry-context test photos.
5. **The beneficial rejection class.** Which beneficials JH wants recognised, and whether harmless caterpillars should join it.
6. **Products.** Which JHB products have labels listing strawberry and a pest on the list (Ben + JH agronomist).
7. **Photos.** JH field photos (expected around 2026-10-31) for the real test set, damage classes and cyclamen mite.
8. **Permission to use UC IPM text** beyond educational use (ask UC IPM via JH).
