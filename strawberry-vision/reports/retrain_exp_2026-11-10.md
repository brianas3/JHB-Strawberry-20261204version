# Retrain experiment 2026-11-10: `20261110-030622_bioclip2_exp_overnight` vs the champion

Numbers only (the interpretation is in the overnight report and README). Both columns come from the same evaluation code on the same current splits: the challenger's `sv evaluate`, and the gate's re-evaluation of production kept in `runs/20261110-030622_bioclip2_exp_overnight/champion_reeval`. Validation decides; everything else is reported only. Production link: `runs/production → 20261025-004148_bioclip2_k2_bioclip_ft_large` (not promoted).

Gate (`sv retrain --no-promote`): checks {'val_recall': True, 'unsupported': False}, would promote: **False**, promoted: False. Reason: failed: unsupported; production kept unchanged.

Training: 10 epochs, 22.8 min, best epoch 10 (recipe bioclip2, 224 px, large photos, seed 20261024).
Training set: 12624 images; CC-BY-NC 71.3%, commercial-ok 15.0%; licences {'cc-by-nc': 8999, 'afzaal-kaggle-permission': 1727, 'cc-by': 1290, 'cc0': 608}. New since the champion: 1334 ({'cc-by-nc': 1177, 'cc-by': 113, 'cc0': 44}; CC-BY-NC 0.882).

| | challenger | champion (re-evaluated) |
|---|---|---|
| run | `20261110-030622_bioclip2_exp_overnight` | `20261025-004148_bioclip2_k2_bioclip_ft_large` |
| τ / T / familiarity (chosen on val) | 0.2982 / 0.7736 / 0.7166 | 0.2004 / 0.7846 / 0.6992 |
| **val macro recall (decides)** | **0.951** | **0.952** |
| val: images | 2707 | 2707 |
| val: top-1 accuracy / macro recall | 0.951 / 0.951 | 0.952 / 0.952 |
| val: answered / accuracy of answered | 0.949 / 0.971 | 0.949 / 0.969 |
| val: gated macro recall | 0.920 | 0.918 |
| val: wrong advice (rate) | 67 (0.025) | 66 (0.024) |
| val: spider_mite gated recall (top-1), n=147 | 0.952 (0.993) | 0.946 (0.986) |
| val: lygus_damage gated recall (top-1), n=125 | 0.992 (0.992) | 0.984 (0.992) |
| val: aphids gated recall (top-1), n=176 | 0.869 (0.938) | 0.830 (0.915) |
| test: images | 3533 | 3533 |
| test: top-1 accuracy / macro recall | 0.975 / 0.976 | 0.968 / 0.970 |
| test: answered / accuracy of answered | 0.953 / 0.991 | 0.950 / 0.987 |
| test: gated macro recall | 0.948 | 0.943 |
| test: wrong advice (rate) | 28 (0.008) | 33 (0.009) |
| test: spider_mite gated recall (top-1), n=148 | 0.953 (0.973) | 0.939 (0.980) |
| test: lygus_damage gated recall (top-1), n=161 | 0.963 (0.969) | 0.963 (0.963) |
| test: aphids gated recall (top-1), n=253 | 0.854 (0.917) | 0.790 (0.866) |
| test_context: images | 206 | 206 |
| test_context: top-1 accuracy / macro recall | 0.859 / 0.857 | 0.874 / 0.895 |
| test_context: answered / accuracy of answered | 0.913 / 0.894 | 0.932 / 0.901 |
| test_context: gated macro recall | 0.796 | 0.845 |
| test_context: wrong advice (rate) | 2 (0.010) | 4 (0.019) |
| test_context: spider_mite gated recall (top-1), n=15 | 0.733 (0.800) | 0.733 (0.800) |
| test_context: lygus_damage gated recall (top-1), n=15 | 0.933 (0.933) | 0.867 (0.867) |
| test_context: aphids gated recall (top-1), n=74 | 0.838 (0.865) | 0.851 (0.878) |
| test_context, pest visible: accuracy | 0.958 | 0.964 |
| unsupported A_unsupported_pest_cyclamen_broad_mite: confident / photos | 27 / 40 ({'strawberry_spider_mite': 14, 'strawberry_whiteflies': 12, 'strawberry_not_invertebrate': 1}) | 26 / 40 ({'strawberry_spider_mite': 10, 'strawberry_whiteflies': 10, 'strawberry_aphids': 5, 'strawberry_healthy': 1}) |
| unsupported B_off_topic_reed_gall_mite: confident / photos | 14 / 179 ({'strawberry_loopers': 6, 'strawberry_corn_earworm': 3, 'strawberry_slug_snail_damage': 3, 'strawberry_thrips': 1, 'strawberry_cutworms': 1}) | 9 / 179 ({'strawberry_slug_snail_damage': 4, 'strawberry_loopers': 4, 'strawberry_cutworms': 1}) |
| unsupported C_lookalike_non_target_caterpillars: confident / photos | 22 / 31 ({'strawberry_loopers': 11, 'strawberry_armyworms': 11}) | 18 / 31 ({'strawberry_loopers': 10, 'strawberry_armyworms': 8}) |
| unsupported sets: confident share | 0.252 | 0.212 |
| JH clean set: pest-organism recall (n=40) | 0.725 | 0.725 |
| JH: spider_mite recall, n=5 (n<10) | 0.800 | 0.800 |
| JH: lygus_damage recall, n=3 (n<10) | 1.000 | 1.000 |
| JH: aphids recall, n=7 (n<10) | 1.000 | 1.000 |
| JH: wrong advice (of 159) | 2 | 2 |
| JH: diseases → not_invertebrate/expert (healthy) | 0.800 (18) | 0.822 (16) |
| JH: stress → pest advice (healthy) | 0 (9) | 0 (7) |

Validation macro recall per epoch: 1: 0.9326, 2: 0.9465, 3: 0.9408, 4: 0.9412, 5: 0.9466, 6: 0.9504, 7: 0.9489, 8: 0.9494, 9: 0.9514, 10: 0.9524.

## Recommendation for the owner (2026-11-10)

**Do not promote.** The gate says no, and nothing reported outside validation argues for an exception.
- **Validation:** a tie (0.951 vs 0.952; the rule needs ≥ champion − 0.005, so it passes, but it is not better).
- **Unsupported photos:** more get a confident label (25.2% vs 21.2%), which is the gate's veto.
  - Off-topic reed-gall mites: 14 vs 9.
  - Look-alike caterpillars: 22 vs 18.
  - Cyclamen mites called spider mite: 14 vs 10, which would mean wrong spider-mite advice.
- **Real strawberry photos (test_context, 206, reported only):** worse (accuracy 0.859 vs 0.874, gated macro recall
  0.796 vs 0.845).
  - Spider mite is unchanged at 0.73 gated recall (n = 15).
  - Lygus is slightly up (0.93 vs 0.87, n = 15, one photo).
  - Aphids are slightly down (0.84 vs 0.85).
- **JH clean set:** identical (pest recall 0.725, wrong advice 2 of 159).
- **Where it does better:** iNaturalist test (macro 0.976 vs 0.970, wrong advice 28 vs 33) and aphids on val/test
  (gated 0.87/0.85 vs 0.83/0.79). This is the same kind of photo it was given more of.

**Reading:** 1,334 more iNaturalist photos of the same kind help on iNaturalist-like test photos, but not on photos
taken on strawberry plants. They also loosen the model on things it should refuse. The spider-mite target (0.85 on
real photos) is not reached by either model.

**What data is still missing, before a retrain worth promoting:**
1. **JH or grower field photos** of spider mites (colonies on leaf undersides, eggs, webbing, stippling) and lygus
   (adults, nymphs, catfaced fruit), with farm / plot / date so the splits stay group-aware. None exist yet; JH's
   Dropbox pest photos are UC IPM library images (`docs/JH_PHOTOS.md`).
2. **Cyclamen-mite photos** (confirmed by JH): today they are the main source of wrong spider-mite labels.
3. **Whole-plant field photos of diseases and stress** for `strawberry_not_invertebrate`: both models call 16–18
   JH disease photos and 7–9 stress photos "healthy".
4. **1024 px copies of the 1,904 photos added on 2026-10-31.** This needs a download approval. The recipe trains on
   1024 px photos, but the new ones were used at 500 px tonight.
5. **Data hygiene before the next promotion run:** group the Kaggle burst shots and the 46 mirrored Kaggle pairs
   (`data/jh_dropbox/afzaal_mirror_pairs.csv`) so they cannot straddle splits.
6. **Licences:** 71% of the training set is CC-BY-NC (88% of the new photos). A commercial model needs
   `--commercial-only` or JH's own photos.

Disk: the challenger checkpoint (1.2 GB, `runs/20261110-030622_bioclip2_exp_overnight/model.pt`) is kept so the
owner can inspect it. Delete the run folder if it is not wanted; nothing links to it.
