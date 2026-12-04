# JH field-photo evaluation, 2026-11-10

Run `20261025-004148_bioclip2_k2_bioclip_ft_large` (live card: T 0.7958, τ 0.1981, familiarity threshold 0.6999, blur soft/hard 54.61/9.99), device cpu, live-equivalent path. Reproduce: `.venv/bin/python -m sv jh-eval --check-live http://127.0.0.1:8030/vision`.

Scored 159 of 207 JH images (`held_out_clean = yes` in `data/jh_dropbox/manifest.csv`). Left out: excluded:diagram_or_text 1, excluded:duplicate 8, excluded:product_label 38, excluded:unrelated 1.
Outcomes: abstained 42, accepted 117. Familiar (≥ familiarity threshold): 0.74 overall; by subset disease 0.69, nematode 0.88, pest_damage_only 0.80, pest_organism 0.75, stress 0.86, unsupported_pest 1.00.

Live service check: 159 photos POSTed to `http://127.0.0.1:8030/vision`, 0 answers differ.

n < 10: the rate is shown but means little (one photo moves it by ≥ 0.1).

## Pests, per JH label

| Subset / label | n | labelled | expert | retake | coverage | accuracy of labelled | recall | wrong advice | referral |
|---|---|---|---|---|---|---|---|---|---|
| pest_organism/strawberry_aphids | 7 (n<10) | 7 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism/strawberry_armyworms | 3 (n<10) | 1 | 2 | 0 | 0.33 | 1.00 | 0.33 | 0 (0.00) | 0.67 |
| pest_organism/strawberry_corn_earworm | 4 (n<10) | 2 | 2 | 0 | 0.50 | 1.00 | 0.50 | 0 (0.00) | 0.50 |
| pest_organism/strawberry_cutworms | 2 (n<10) | 2 | 0 | 0 | 1.00 | 0.50 | 0.50 | 1 (0.50) | 0.00 |
| pest_organism/strawberry_earwig_damage | 1 (n<10) | 1 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism/strawberry_leafrollers | 3 (n<10) | 2 | 1 | 0 | 0.67 | 1.00 | 0.67 | 0 (0.00) | 0.33 |
| pest_organism/strawberry_loopers | 4 (n<10) | 2 | 2 | 0 | 0.50 | 1.00 | 0.50 | 0 (0.00) | 0.50 |
| pest_organism/strawberry_lygus_damage | 3 (n<10) | 3 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism/strawberry_root_weevils | 8 (n<10) | 6 | 2 | 0 | 0.75 | 1.00 | 0.75 | 0 (0.00) | 0.25 |
| pest_organism/strawberry_spider_mite | 5 (n<10) | 4 | 1 | 0 | 0.80 | 1.00 | 0.80 | 0 (0.00) | 0.20 |
| pest_damage_only/strawberry_aphids | 1 (n<10) | 1 | 0 | 0 | 1.00 | 0.00 | 0.00 | 0 (0.00) | 0.00 |
| pest_damage_only/strawberry_lygus_damage | 1 (n<10) | 1 | 0 | 0 | 1.00 | 0.00 | 0.00 | 0 (0.00) | 0.00 |
| pest_damage_only/strawberry_root_weevils | 3 (n<10) | 2 | 1 | 0 | 0.67 | 0.00 | 0.00 | 0 (0.00) | 0.33 |
| pest_organism_core_stage/strawberry_aphids | 7 (n<10) | 7 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_armyworms | 1 (n<10) | 1 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_corn_earworm | 2 (n<10) | 2 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_cutworms | 2 (n<10) | 2 | 0 | 0 | 1.00 | 0.50 | 0.50 | 1 (0.50) | 0.00 |
| pest_organism_core_stage/strawberry_earwig_damage | 1 (n<10) | 1 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_leafrollers | 2 (n<10) | 2 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_loopers | 2 (n<10) | 2 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_lygus_damage | 3 (n<10) | 3 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| pest_organism_core_stage/strawberry_root_weevils | 8 (n<10) | 6 | 2 | 0 | 0.75 | 1.00 | 0.75 | 0 (0.00) | 0.25 |
| pest_organism_core_stage/strawberry_spider_mite | 4 (n<10) | 4 | 0 | 0 | 1.00 | 1.00 | 1.00 | 0 (0.00) | 0.00 |
| **pest_organism all** | 40 | | | | 0.75 | | 0.72 | 1 | |
| **pest_damage_only all** | 5 | | | | 0.80 | | 0.00 | 0 | |

Target: recall ≥ 0.85 for spider mite, lygus, aphids.

## No pest advice expected

| Subset | n | rejection rate (not_invertebrate / expert / retake) | pest advice | labels given |
|---|---|---|---|---|
| unsupported_pest | 2 (n<10) | 0.00 | 0 (0.00) | strawberry_whiteflies 1, strawberry_healthy 1; expert 0, retake 0 |
| disease | 90 | 0.82 | 0 (0.00) | strawberry_not_invertebrate 46, strawberry_healthy 16; expert 28, retake 0 |
| nematode | 8 (n<10) | 0.50 | 1 (0.12) | strawberry_healthy 3, strawberry_not_invertebrate 3, strawberry_slug_snail_damage 1; expert 1, retake 0 |
| stress | 14 | 0.50 | 0 (0.00) | strawberry_healthy 7, strawberry_not_invertebrate 5; expert 2, retake 0 |

## Confusion (JH truth → system answer)

| JH truth | aphids | armyworms | corn_earworm | cutworms | earwig_damage | healthy | leafrollers | loopers | lygus_damage | not_invertebrate | root_weevils | slug_snail_damage | spider_mite | whiteflies | expert |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| disease |  |  |  |  |  | 16 |  |  |  | 46 |  |  |  |  | 28 |
| nematode |  |  |  |  |  | 3 |  |  |  | 3 |  | 1 |  |  | 1 |
| aphids [organism] | 7 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| aphids [damage only] |  |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |
| armyworms [organism] |  | 1 |  |  |  |  |  |  |  |  |  |  |  |  | 2 |
| cutworms [organism] |  | 1 |  | 1 |  |  |  |  |  |  |  |  |  |  |  |
| loopers [organism] |  |  |  |  |  |  |  | 2 |  |  |  |  |  |  | 2 |
| unsupported_pest |  |  |  |  |  | 1 |  |  |  |  |  |  |  | 1 |  |
| earwig_damage [organism] |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |
| spider_mite [organism] |  |  |  |  |  |  |  |  |  |  |  |  | 4 |  | 1 |
| lygus_damage [organism] |  |  |  |  |  |  |  |  | 3 |  |  |  |  |  |  |
| lygus_damage [damage only] |  |  |  |  |  |  |  |  |  | 1 |  |  |  |  |  |
| root_weevils [damage only] |  |  |  |  |  | 2 |  |  |  |  |  |  |  |  | 1 |
| root_weevils [organism] |  |  |  |  |  |  |  |  |  |  | 6 |  |  |  | 2 |
| corn_earworm [organism] |  |  | 2 |  |  |  |  |  |  |  |  |  |  |  | 2 |
| leafrollers [organism] |  |  |  |  |  |  | 2 |  |  |  |  |  |  |  | 1 |
| stress |  |  |  |  |  | 7 |  |  |  | 5 |  |  |  |  | 2 |

## Wrong advice (a wrong in-scope pest label shown)

- `data/jh_dropbox/extracted/Diseases/15. Northern Root-Knot Nematode [Pathogen Meloidogyne hapla]/m6230327-1.webp` (nematode, JH strawberry_not_invertebrate) → strawberry_slug_snail_damage 0.9583, familiarity 0.8682
- `data/jh_dropbox/extracted/Insect Pests/Black cutworm/I-LP-AIPS-LV.004.jpg` (pest_organism, JH strawberry_cutworms) → strawberry_armyworms 0.9255, familiarity 0.7032

## Failure examples (priority classes)

| JH label | kind | image | subset | predicted (top-1) | confidence | familiarity | photo gate | answer |
|---|---|---|---|---|---|---|---|---|
| spider_mite | failure | `data/jh_dropbox/extracted/Insect Pests/Spider Mites/I-AC-TSPP-EG.005.jpg` | pest_organism | whiteflies | 0.9245 | 0.6178 | ok | expert |
| spider_mite | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Lewis spider mite/I-AC-ELEW-AD.001.jpg` | pest_organism | spider_mite | 0.9672 | 0.8714 | ok | strawberry_spider_mite |
| spider_mite | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Spider Mites/I-AC-TSPP-AD.022.jpg` | pest_organism | spider_mite | 0.9782 | 0.9285 | ok | strawberry_spider_mite |
| spider_mite: 1 failure(s) in total | | | | | | | | |
| lygus_damage | failure | `data/jh_dropbox/extracted/Insect Pests/Lygus Bug/I-HM-LHES-CD.090.jpg` | pest_damage_only | not_invertebrate | 0.9742 | 0.9529 | ok | strawberry_not_invertebrate |
| lygus_damage | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Lygus Bug/I-HM-CASP-AD.002.jpg` | pest_organism | lygus_damage | 0.966 | 0.9138 | ok | strawberry_lygus_damage |
| lygus_damage | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Lygus Bug/I-HM-LHES-NM.013.jpg` | pest_organism | lygus_damage | 0.9754 | 0.9503 | ok | strawberry_lygus_damage |
| lygus_damage: 1 failure(s) in total | | | | | | | | |
| aphids | failure | `data/jh_dropbox/extracted/Insect Pests/Aphid/I-HO-CFRA-CD.001.jpg` | pest_damage_only | healthy | 0.974 | 0.9674 | ok | strawberry_healthy |
| aphids | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Aphid/I-HO-MPER-AD.005.jpg` | pest_organism | aphids | 0.9826 | 0.9287 | ok | strawberry_aphids |
| aphids | near miss (correct) | `data/jh_dropbox/extracted/Insect Pests/Aphid/I-HO-MEUP-NM.007.jpg` | pest_organism | aphids | 0.9778 | 0.9521 | ok | strawberry_aphids |
| aphids: 1 failure(s) in total | | | | | | | | |

## Threshold analysis (not applied)

Recall = labelled and correct / n. Wrong advice = labelled with a wrong in-scope pest label. JH: the 159 scored photos; validation: 2456 photos (`runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/predictions_val.csv`, photo gate recomputed from the files; the live setting reproduces 2456 of its outcomes).

| τ | familiarity gate | JH spider mite (n=5) | JH lygus | JH aphids | JH all pests | JH wrong advice | val spider mite | val lygus | val aphids | val macro | val coverage | val wrong advice |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0 | off | 0.80 | 1.00 | 1.00 | 0.78 | 21 | 0.98 | 0.99 | 0.92 | 0.95 | 1.00 | 94 (0.04) |
| 0.05 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0.05 | off | 0.80 | 1.00 | 1.00 | 0.78 | 21 | 0.98 | 0.99 | 0.92 | 0.95 | 1.00 | 94 (0.04) |
| 0.1 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0.1 | off | 0.80 | 1.00 | 1.00 | 0.78 | 21 | 0.98 | 0.99 | 0.92 | 0.95 | 1.00 | 94 (0.04) |
| 0.15 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0.15 | off | 0.80 | 1.00 | 1.00 | 0.78 | 20 | 0.98 | 0.99 | 0.92 | 0.95 | 1.00 | 94 (0.04) |
| 0.1981 **(live)** | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0.1981 | off for spider-mite top-1 | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.98 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0.1981 | 0.68 | 0.80 | 1.00 | 1.00 | 0.72 | 3 | 0.95 | 0.98 | 0.85 | 0.92 | 0.95 | 65 (0.03) |
| 0.1981 | 0.66 | 0.80 | 1.00 | 1.00 | 0.72 | 3 | 0.97 | 0.98 | 0.86 | 0.93 | 0.96 | 68 (0.03) |
| 0.1981 | 0.64 | 0.80 | 1.00 | 1.00 | 0.72 | 3 | 0.97 | 0.98 | 0.88 | 0.93 | 0.97 | 70 (0.03) |
| 0.1981 | 0.62 | 0.80 | 1.00 | 1.00 | 0.72 | 5 | 0.97 | 0.98 | 0.90 | 0.94 | 0.97 | 73 (0.03) |
| 0.1981 | 0.6 | 0.80 | 1.00 | 1.00 | 0.75 | 5 | 0.97 | 0.98 | 0.90 | 0.94 | 0.97 | 75 (0.03) |
| 0.1981 | 0.55 | 0.80 | 1.00 | 1.00 | 0.78 | 5 | 0.97 | 0.98 | 0.90 | 0.94 | 0.98 | 80 (0.03) |
| 0.1981 | off | 0.80 | 1.00 | 1.00 | 0.78 | 20 | 0.98 | 0.99 | 0.92 | 0.95 | 1.00 | 94 (0.04) |
| 0.25 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0.25 | off | 0.80 | 1.00 | 1.00 | 0.78 | 18 | 0.98 | 0.99 | 0.92 | 0.95 | 1.00 | 93 (0.04) |
| 0.3 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0.3 | off | 0.80 | 1.00 | 1.00 | 0.78 | 17 | 0.98 | 0.99 | 0.92 | 0.95 | 1.00 | 93 (0.04) |
| 0.4 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 62 (0.03) |
| 0.4 | off | 0.80 | 1.00 | 1.00 | 0.78 | 12 | 0.98 | 0.99 | 0.92 | 0.95 | 1.00 | 93 (0.04) |
| 0.5 | card | 0.80 | 1.00 | 1.00 | 0.72 | 2 | 0.95 | 0.98 | 0.83 | 0.92 | 0.95 | 61 (0.02) |
| 0.5 | off | 0.80 | 1.00 | 1.00 | 0.78 | 10 | 0.98 | 0.99 | 0.92 | 0.95 | 0.99 | 88 (0.04) |

## The validation candidate on test_context (measured once, not used to choose)

`runs/20261025-004148_bioclip2_k2_bioclip_ft_large/reeval_as_deployed_20261110/predictions_test_context.csv`, 206 photos; spider mite n=15, lygus n=15, aphids n=74.

| setting | spider mite recall | lygus recall | aphids recall | coverage | wrong advice |
|---|---|---|---|---|---|
| live | 0.73 | 0.87 | 0.85 | 0.93 | 4 |
| off for spider-mite top-1 | 0.80 | 0.87 | 0.85 | 0.94 | 4 |

The live setting reproduces 206 of 206 published test_context outcomes.

## The candidate on the unsupported-photo sets (`sv ood`, the gate's veto criterion)

Photos that the live service abstains on as *unfamiliar* although their top-1 is spider mite at ≥ τ: the exemption would show them a spider-mite label.

| set | photos | live: confident labels | extra spider-mite labels with the exemption |
|---|---|---|---|
| A_unsupported_pest_cyclamen_broad_mite | 40 | 26 | 2 |
| B_off_topic_reed_gall_mite | 179 | 9 | 0 |
| C_lookalike_non_target_caterpillars | 31 | 18 | 0 |
