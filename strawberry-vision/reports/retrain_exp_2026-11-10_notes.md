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
