# JH field-photo evaluation, 2026-11-10

Run `20261110-030622_bioclip2_exp_overnight` (live card: T 0.7736, τ 0.2982, familiarity threshold 0.7166, blur soft/hard 32.29/9.25), device cpu, live-equivalent path. Reproduce: `.venv/bin/python -m sv jh-eval --check-live http://127.0.0.1:8030/vision`.

Scored 159 of 207 JH images (`held_out_clean = yes` in `data/jh_dropbox/manifest.csv`). Left out: excluded:diagram_or_text 1, excluded:duplicate 8, excluded:product_label 38, excluded:unrelated 1.
Outcomes: abstained 41, accepted 118. Familiar (≥ familiarity threshold): 0.74 overall; by subset disease 0.71, nematode 0.62, pest_damage_only 0.60, pest_organism 0.80, stress 0.86, unsupported_pest 1.00.

n < 10: the rate is shown but means little (one photo moves it by ≥ 0.1).

## Pests, per JH label

| Subset / label | n | labelled | expert | retake | coverage | accuracy of labelled | recall | wrong advice | referral |
|---|---|---|---|---|---|---|---|---|---|
| pest_organism/strawberry_aphids | 7 (n<10) | 7 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism/strawberry_armyworms | 3 (n<10) | 1 | 2 | 0 | 0.33 | 1.00 | 0.33 | 0 (0.00) | 0.67 |
| pest_organism/strawberry_corn_earworm | 4 (n<10) | 3 | 1 | 0 | 0.75 | 0.67 | 0.50 | 0 (0.00) | 0.25 |
| pest_organism/strawberry_cutworms | 2 (n<10) | 2 | 0 | 0 | 1.00 | 0.50 | 0.50 | 1 (0.50) | 0.00 |
| pest_organism/strawberry_earwig_damage | 1 (n<10) | 1 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism/strawberry_leafrollers | 3 (n<10) | 2 | 1 | 0 | 0.67 | 1.00 | 0.67 | 0 (0.00) | 0.33 |
| pest_organism/strawberry_loopers | 4 (n<10) | 2 | 2 | 0 | 0.50 | 1.00 | 0.50 | 0 (0.00) | 0.50 |
| pest_organism/strawberry_lygus_damage | 3 (n<10) | 3 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism/strawberry_root_weevils | 8 (n<10) | 7 | 1 | 0 | 0.88 | 0.86 | 0.75 | 1 (0.12) | 0.12 |
| pest_organism/strawberry_spider_mite | 5 (n<10) | 4 | 1 | 0 | 0.80 | 1.00 | 0.80 | 0 (0.00) | 0.20 |
| pest_damage_only/strawberry_aphids | 1 (n<10) | 1 | 0 | 0 | 1.00 | 0.00 | 0.00 | 0 (0.00) | 0.00 |
| pest_damage_only/strawberry_lygus_damage | 1 (n<10) | 1 | 0 | 0 | 1.00 | 0.00 | 0.00 | 0 (0.00) | 0.00 |
| pest_damage_only/strawberry_root_weevils | 3 (n<10) | 1 | 2 | 0 | 0.33 | 0.00 | 0.00 | 0 (0.00) | 0.67 |
| pest_organism_core_stage/strawberry_aphids | 7 (n<10) | 7 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_armyworms | 1 (n<10) | 1 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_corn_earworm | 2 (n<10) | 2 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_cutworms | 2 (n<10) | 2 | 0 | 0 | 1.00 | 0.50 | 0.50 | 1 (0.50) | 0.00 |
| pest_organism_core_stage/strawberry_earwig_damage | 1 (n<10) | 1 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_leafrollers | 2 (n<10) | 2 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_loopers | 2 (n<10) | 2 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_lygus_damage | 3 (n<10) | 3 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_root_weevils | 8 (n<10) | 7 | 1 | 0 | 0.88 | 0.86 | 0.75 | 1 (0.12) | 0.12 |
| pest_organism_core_stage/strawberry_spider_mite | 4 (n<10) | 4 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| **pest_organism all** | 40 | | | | 0.80 | | 0.72 | 2 | |
| **pest_damage_only all** | 5 | | | | 0.60 | | 0.00 | 0 | |

Target: recall ≥ 0.85 for spider mite, lygus, aphids.

## No pest advice expected

| Subset | n | rejection rate (not_invertebrate / expert / retake) | pest advice | labels given |
|---|---|---|---|---|
| unsupported_pest | 2 (n<10) | 0.00 | 0 (0.00) | strawberry_whiteflies 1, strawberry_healthy 1; expert 0, retake 0 |
| disease | 90 | 0.80 | 0 (0.00) | strawberry_not_invertebrate 46, strawberry_healthy 18; expert 26, retake 0 |
| nematode | 8 (n<10) | 0.75 | 0 (0.00) | strawberry_not_invertebrate 3, strawberry_healthy 2; expert 3, retake 0 |
| stress | 14 | 0.36 | 0 (0.00) | strawberry_healthy 9, strawberry_not_invertebrate 3; expert 2, retake 0 |

## Confusion (JH truth → system answer)

| JH truth | aphids | armyworms | corn_earworm | cutworms | earwig_damage | healthy | leafrollers | loopers | lygus_damage | not_invertebrate | root_weevils | spider_mite | whiteflies | expert |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| disease |  |  |  |  |  | 18 |  |  |  | 46 |  |  |  | 26 |
| nematode |  |  |  |  |  | 2 |  |  |  | 3 |  |  |  | 3 |
| aphids [organism] | 7 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| aphids [damage only] |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |
| armyworms [organism] |  | 1 |  |  |  |  |  |  |  |  |  |  |  | 2 |
| cutworms [organism] |  | 1 |  | 1 |  |  |  |  |  |  |  |  |  |  |
| loopers [organism] |  |  |  |  |  |  |  | 2 |  |  |  |  |  | 2 |
| unsupported_pest |  |  |  |  |  | 1 |  |  |  |  |  |  | 1 |  |
| earwig_damage [organism] |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |
| spider_mite [organism] |  |  |  |  |  |  |  |  |  |  |  | 4 |  | 1 |
| lygus_damage [organism] |  |  |  |  |  |  |  |  | 3 |  |  |  |  |  |
| lygus_damage [damage only] |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |
| root_weevils [damage only] |  |  |  |  |  | 1 |  |  |  |  |  |  |  | 2 |
| root_weevils [organism] |  |  |  |  |  |  | 1 |  |  |  | 6 |  |  | 1 |
| corn_earworm [organism] |  |  | 2 |  |  |  |  |  |  |  |  |  | 1 | 1 |
| leafrollers [organism] |  |  |  |  |  |  | 2 |  |  |  |  |  |  | 1 |
| stress |  |  |  |  |  | 9 |  |  |  | 3 |  |  |  | 2 |

## Wrong advice (a wrong in-scope pest label shown)

- `data/jh_dropbox/extracted/Insect Pests/Black cutworm/I-LP-AIPS-LV.004.jpg` (pest_organism, JH strawberry_cutworms) → strawberry_armyworms 0.9489, familiarity 0.7812
- `data/jh_dropbox/extracted/Insect Pests/Root Beetles/I-CO-PCER-LV.002.jpg` (pest_organism, JH strawberry_root_weevils) → strawberry_leafrollers 0.9179, familiarity 0.7382

## Failure examples (priority classes)

| JH label | kind | image | subset | predicted (top-1) | confidence | familiarity | photo gate | answer |
|---|---|---|---|---|---|---|---|---|
| spider_mite | failure | `data/jh_dropbox/extracted/Insect Pests/Spider Mites/I-AC-TSPP-EG.005.jpg` | pest_organism | whiteflies | 0.5691 | 0.6314 | ok | expert |
| spider_mite | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Lewis spider mite/I-AC-ELEW-AD.001.jpg` | pest_organism | spider_mite | 0.9824 | 0.9022 | ok | strawberry_spider_mite |
| spider_mite | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Spider Mites/I-AC-TSPP-AD.001.jpg` | pest_organism | spider_mite | 0.9776 | 0.9495 | ok | strawberry_spider_mite |
| spider_mite: 1 failure(s) in total | | | | | | | | |
| lygus_damage | failure | `data/jh_dropbox/extracted/Insect Pests/Lygus Bug/I-HM-LHES-CD.090.jpg` | pest_damage_only | not_invertebrate | 0.9386 | 0.9137 | ok | strawberry_not_invertebrate |
| lygus_damage | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Lygus Bug/I-HM-CASP-AD.002.jpg` | pest_organism | lygus_damage | 0.9679 | 0.9266 | ok | strawberry_lygus_damage |
| lygus_damage | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Lygus Bug/I-HM-LHES-NM.013.jpg` | pest_organism | lygus_damage | 0.9794 | 0.9592 | ok | strawberry_lygus_damage |
| lygus_damage: 1 failure(s) in total | | | | | | | | |
| aphids | failure | `data/jh_dropbox/extracted/Insect Pests/Aphid/I-HO-CFRA-CD.001.jpg` | pest_damage_only | healthy | 0.9765 | 0.9511 | ok | strawberry_healthy |
| aphids | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Aphid/I-HO-MPER-AD.005.jpg` | pest_organism | aphids | 0.9723 | 0.9376 | ok | strawberry_aphids |
| aphids | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Aphid/I-HO-MEUP-NM.007.jpg` | pest_organism | aphids | 0.9728 | 0.9617 | ok | strawberry_aphids |
| aphids: 1 failure(s) in total | | | | | | | | |

## Threshold analysis (not applied)

Recall = labelled and correct / n. Wrong advice = labelled with a wrong in-scope pest label. JH: the 159 scored photos; validation: 2707 photos (`runs/20261110-030622_bioclip2_exp_overnight/predictions_val.csv`, photo gate recomputed from the files; the live setting reproduces 2707 of its outcomes).

| τ | familiarity gate | JH spider mite (n=5) | JH lygus | JH aphids | JH all pests | JH wrong advice | val spider mite | val lygus | val aphids | val macro | val coverage | val wrong advice |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 67 (0.02) |
| 0 | off | 0.80 | 1.00 | 1.00 | 0.78 | 24 | 0.99 | 0.99 | 0.94 | 0.95 | 1.00 | 107 (0.04) |
| 0.05 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 67 (0.02) |
| 0.05 | off | 0.80 | 1.00 | 1.00 | 0.78 | 24 | 0.99 | 0.99 | 0.94 | 0.95 | 1.00 | 107 (0.04) |
| 0.1 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 67 (0.02) |
| 0.1 | off | 0.80 | 1.00 | 1.00 | 0.78 | 24 | 0.99 | 0.99 | 0.94 | 0.95 | 1.00 | 107 (0.04) |
| 0.15 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 67 (0.02) |
| 0.15 | off | 0.80 | 1.00 | 1.00 | 0.78 | 24 | 0.99 | 0.99 | 0.94 | 0.95 | 1.00 | 107 (0.04) |
| 0.2982 **(live)** | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 67 (0.02) |
| 0.2982 | off for spider-mite top-1 | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.99 | 0.99 | 0.87 | 0.92 | 0.95 | 69 (0.03) |
| 0.2982 | 0.68 | 0.80 | 1.00 | 1.00 | 0.72 | 4 | 0.96 | 0.99 | 0.88 | 0.93 | 0.96 | 77 (0.03) |
| 0.2982 | 0.66 | 0.80 | 1.00 | 1.00 | 0.72 | 5 | 0.97 | 0.99 | 0.89 | 0.93 | 0.97 | 81 (0.03) |
| 0.2982 | 0.64 | 0.80 | 1.00 | 1.00 | 0.72 | 5 | 0.97 | 0.99 | 0.89 | 0.93 | 0.97 | 84 (0.03) |
| 0.2982 | 0.62 | 0.80 | 1.00 | 1.00 | 0.75 | 5 | 0.97 | 0.99 | 0.89 | 0.93 | 0.97 | 86 (0.03) |
| 0.2982 | 0.6 | 0.80 | 1.00 | 1.00 | 0.75 | 5 | 0.97 | 0.99 | 0.89 | 0.94 | 0.98 | 88 (0.03) |
| 0.2982 | 0.55 | 0.80 | 1.00 | 1.00 | 0.75 | 5 | 0.98 | 0.99 | 0.91 | 0.94 | 0.98 | 94 (0.03) |
| 0.2982 | off | 0.80 | 1.00 | 1.00 | 0.78 | 15 | 0.99 | 0.99 | 0.94 | 0.95 | 1.00 | 107 (0.04) |
| 0.25 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 67 (0.02) |
| 0.25 | off | 0.80 | 1.00 | 1.00 | 0.78 | 17 | 0.99 | 0.99 | 0.94 | 0.95 | 1.00 | 107 (0.04) |
| 0.3 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 67 (0.02) |
| 0.3 | off | 0.80 | 1.00 | 1.00 | 0.78 | 14 | 0.99 | 0.99 | 0.94 | 0.95 | 1.00 | 106 (0.04) |
| 0.4 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 67 (0.02) |
| 0.4 | off | 0.80 | 1.00 | 1.00 | 0.78 | 14 | 0.99 | 0.99 | 0.94 | 0.95 | 1.00 | 104 (0.04) |
| 0.5 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.99 | 0.87 | 0.92 | 0.95 | 65 (0.02) |
| 0.5 | off | 0.80 | 1.00 | 1.00 | 0.78 | 11 | 0.97 | 0.99 | 0.93 | 0.95 | 0.99 | 98 (0.04) |

## The validation candidate on test_context (measured once, not used to choose)

`runs/20261110-030622_bioclip2_exp_overnight/predictions_test_context.csv`, 206 photos; spider mite n=15, lygus n=15, aphids n=74.

| setting | spider mite recall | lygus recall | aphids recall | coverage | wrong advice |
|---|---|---|---|---|---|
| live | 0.73 | 0.93 | 0.84 | 0.91 | 2 |
| off for spider-mite top-1 | 0.80 | 0.93 | 0.84 | 0.92 | 2 |

The live setting reproduces 206 of 206 published test_context outcomes.

## The candidate on the unsupported-photo sets (`sv ood`, the gate's veto criterion)

Photos that the live service abstains on as *unfamiliar* although their top-1 is spider mite at ≥ τ: the exemption would show them a spider-mite label.

| set | photos | live: confident labels | extra spider-mite labels with the exemption |
|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 27 | 2 |
| B_off_topic_reed_gall_mite | 179 | 14 | 0 |
| C_lookalike_non_target_caterpillars | 31 | 22 | 0 |
