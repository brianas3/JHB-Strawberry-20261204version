# Near duplicates between training and held-out photos (2026-11-10, PLAN #13)

Question (from the jh-photos worker's finding): are there copies of training photos in val/test that the manifest's
dHash check (≤ 4 bits) misses? One known case: `afzaal-test-leaf_spot532` (test) and `afzaal-test-leaf_spot642`
(train) are two crops of one UC IPM photo.

Method (throwaway analysis, GPU 0, current manifest): the production model's 768-d features (L2-normalised, same
decoding as the service) of every train, val, test and test_context photo; for each held-out photo, the cosine
similarity to its nearest training photo. `near_duplicates_20261110.csv` lists every held-out photo with cosine ≥ 0.985.

| cosine ≥ | val | test | test_context |
|---|---|---|---|
| 0.99 | 161 | 118 | 0 |
| 0.98 | 650 | 716 | 9 |
| 0.95 | 1,873 | 2,400 | 88 |

The fine-tuned features cluster each class tightly, so a high cosine alone does not mean "the same photo". Visual
check by the assistant (to be confirmed by JH or the owner):
- **Kaggle disease set (Afzaal): real leak.** The 8 highest test/val pairs (`near_duplicates_kaggle_pairs_20261110.jpg`,
  left = held-out, right = nearest training photo) are all the *same leaf* shot twice (burst shots with consecutive
  file numbers, e.g. `val/leaf_spot170` in test vs `train/leaf_spot169` in train). The Kaggle set has no group
  information, so each photo became its own group and burst twins were split across train/val/test. The known pair
  leaf_spot532/642 has cosine 0.988.
- **iNaturalist: no leak found.** The 8 highest test pairs (`near_duplicates_inat_pairs_20261110.jpg`) are different
  photos of wild *Fragaria* by different observers; observer grouping keeps one person's photos in one split.
- **test_context:** highest cosine 0.989; none of the top pairs is the same photo.

Effect on the published test numbers (as-deployed predictions, 3,225 test photos), removing Kaggle test photos whose
nearest training photo is a Kaggle `not_invertebrate` photo:

| removed | test images | accuracy | macro recall | Kaggle test accuracy |
|---|---|---|---|---|
| none (published) | 3,225 | 0.9712 | 0.9720 | 0.9971 (349) |
| cosine ≥ 0.995 (34) | 3,191 | 0.9709 | 0.9720 | 0.9968 (315) |
| cosine ≥ 0.99 (85) | 3,140 | 0.9704 | 0.9720 | 0.9962 (264) |
| cosine ≥ 0.985 (147) | 3,078 | 0.9698 | 0.9719 | 0.9950 (202) |
| all Kaggle test photos | 2,876 | 0.9680 | 0.9706 | – |

The leak inflates the "not an invertebrate" class a little; the headline numbers move by at most 0.003 (accuracy)
and 0.0014 (macro recall). Splits were not moved (stable-split rule). Recommendation for the next retrain (#18): group
the Kaggle photos by burst (consecutive numbers of one class whose features are ≥ 0.99 similar) before splitting, and
re-check with this method.
