# Draft messages to JH Biotech

PLAN item #19. Written 2026-11-10 for the owner (or the lecturer) to send. Each message is self-contained: copy it,
fill the `[brackets]`, attach what it names, send. They can go one by one or together (see the cover note at the end).

Numbers inside the messages come from the repository; the source of each one is in an HTML comment next to it (the
comments do not show when the Markdown is rendered, so delete them only if you paste the raw text).

**Before sending, fill in:**

| Placeholder | What to put |
|---|---|
| `[JH contact]` | Name of the person at JH Biotech (for photos and products, probably the person who shared the Dropbox folder) |
| `[Lecturer]` | The course lecturer, if the message goes through them |
| `[your name]` | Sender; the 30 Oct deck lists Group 1 as Andrew (112zu1026), Bernard (114266019), Farhan (115703156) |
| `[Ben]` | The project docs call the product-table owner "Ben"; the deck lists "Bernard". Not confirmed which name to use (TODO E9) |
| `[date]` | A reply date that suits the schedule (weekly meetings 13, 20, 27 Nov and 4 Dec; poster booth 14 Dec) |

<!-- Schedule: Project Documents/Summary/01_proyek_jadwal_tim.md ("Jadwal semester"); team names: Project Documents/JH_Biotech_AI_Proposal_Progress_2026-10-30.pdf p.1 -->

---

## a. Agronomist review: advice sheet and weather cut-offs

**To:** [JH contact] (or via [Lecturer]) · **Attach:** `strawberry-rag/reports/advice_review.csv`,
`strawberry-weather/docs/UC_IPM_NUMBERS.md` (or a PDF of it)

> **Subject:** Could a JH agronomist check our pest advice and weather rules?
>
> Dear [JH contact],
>
> Thank you again for your time at our proposal presentation. Our strawberry pest advisor now gives advice for all 16
> pests it can recognise from a photo, and we would like a JH agronomist to check it before we call it correct.
>
> **1. The advice sheet (attached, `advice_review.csv`).** It has one row per photo label: the advice for 16 pests,
> plus 3 labels (whiteflies, plant disease, beneficial insects) for which the app gives no advice and sends the grower
> to an expert. <!-- 19 rows: 16 status=answered (model qwen2.5:14b) + 3 status=unknown_label; counted from strawberry-rag/reports/advice_review.csv on 2026-11-10 -->
> Each row shows the steps the grower sees and the UC IPM page every step comes from. The last three columns are for
> the reviewer: approved (Y/N), name, and notes. Even a quick "Y" or "N" per row helps, and a note where something is
> wrong, missing or not how growers work in practice. If time is short, spider mites and lygus bugs (your priority
> pests) matter most.
>
> **2. The weather rules.** For each pest the app shows today's weather risk (low, medium or high) for the grower's
> county. Where UC IPM gives a number (for example 252 and 799 degree-days above 54°F for lygus, or the spider mite
> degree-day model) we use it. Where UC IPM only describes the weather in words, we had to choose a number ourselves,
> and the app marks these as "team draft, pending JH agronomist review". For the two priority pests these are:
> <!-- strawberry-weather/docs/UC_IPM_NUMBERS.md lines 13-14 (UC IPM numbers) and 36-37 (team cut-offs); label text from strawberry-rag/reports/e2e_2026-11-10.md E1 risk.rules_review -->
>
> - **Spider mites:** "dusty" = no rain for 14 days; "water stress" = 7-day reference evapotranspiration of 35 mm or
>   more with daily highs of 72°F or more; "following rain" = 5 mm of rain within 3 days.
> - **Lygus bugs:** we treat 200–330 degree-days as the window around the 252 DD first-spray point, and 700–900 DD as
>   the window around 799 DD; a "wetter winter" = 125% of normal winter rain.
>
> Do these look reasonable for California growers? The full table for all pests is in the attached file; anything you
> can correct there is welcome. Also, if JH has dates of first lygus adults or nymphs, or trap catches from past
> seasons, we could run UC IPM's degree-day models from real dates instead of the calendar.
>
> If possible, a first reply by [date] would help us use it before the final demo. If it is easier, we would be happy
> to walk someone through the sheet in a 30-minute call.
>
> Best regards,
> [your name]

---

## b. Products: questions from the label check

**To:** [JH contact] · **From:** [Ben] (or the team on his behalf) · **Attach (optional):** `strawberry-rag/docs/JH_CATALOG.md`

> **Subject:** Questions about the JH products for strawberry pests
>
> Dear [JH contact],
>
> Thank you for the "JH Biotech Product Knowledge" folder. We went through it and compared JH's pest folders with the
> product labels. Our rule for the app is strict: we only show a JH product for a pest when the label lists
> strawberry and that pest, and a JH agronomist has reviewed the entry. So far only NemaOut for nematodes, and
> Biorepel for aphids and thrips (as a repellent), pass both checks. Before we fill in the table we have a few
> questions:
> <!-- strawberry-rag/docs/JH_CATALOG.md lines 7-9 (rule), 67-68 (passes both checks), 77-84 (questions) -->
>
> 1. The Kyto 7 label says "small fruits and berries" and the Pest Out label says "many types of crops such as but
>    not limited to …", but neither names strawberry. Can we count these as strawberry labels?
> 2. Some pairs are only in JH's folders, not on the label (for example Pest Out for lygus bugs, or Biorepel for
>    armyworms). Is there a newer or supplemental label, or trial data, for these? If not, should we show them as
>    "JH suggested, not on the label", or leave them out?
> 3. Which JH agronomist can sign off the entries? We record a name for each reviewed product.
> 4. Are the four products (Kyto 7, Pest Out, Biorepel, NemaOut) registered with CDPR for sale in California? The
>    labels say they are exempt from EPA registration under FIFRA 25(b), but the California status is not on them.
>
> Our notes on each label are attached in case they are useful.
>
> Thank you,
> [Ben] / [your name]

---

## c. The cost of a wrong answer

**To:** [JH contact] or a JH agronomist (or via [Lecturer])

> **Subject:** How cautious should the photo app be?
>
> Dear [JH contact],
>
> We need JH's view on one design choice. When the photo model is not sure, the app does not guess: it tells the
> grower to check with a PCA or a JH agronomist. Where we set that cut-off decides the balance between two kinds of
> mistake:
>
> - **wrong advice:** the app names the wrong pest, and the grower may spray for something that is not there (or miss
>   the real problem);
> - **an unnecessary referral:** the app could have been right, but sends the grower to an expert instead.
>
> Today the cut-off is set so that at least 95% of the photos the model answers on our validation photos are right.
> <!-- strawberry-rag/config.yaml advisor.diagnosis_min_confidence = 0.1981 and its comment; strawberry-vision/README.md line 137 -->
> On 206 public photos of pests on real strawberry plants, the full system gave correct advice for 85%, referred 10%
> to an expert, and gave wrong advice for 2% (4 photos). On 250 photos of pests the app does not cover (look-alike
> caterpillars, cyclamen mites and others), 17% still got advice for the wrong pest.
> <!-- strawberry-rag/reports/photo_eval_final_k2_2026-10-25.md: test_context 175/20/7/4 of 206; unsupported 42/250 wrong advice -->
>
> Our questions:
>
> 1. For a grower, how bad is one wrong spray advice compared with one unnecessary referral? For example, would you
>    accept 5 extra referrals to avoid 1 wrong advice? 10? 20?
> 2. Is the answer different for the priority pests (spider mites, lygus) or for advice that includes a pesticide?
> 3. Who would the grower realistically be referred to: a PCA, a JH agronomist, or UC Cooperative Extension?
>
> A rough answer is fine; we will turn it into the cut-off and show you the effect on the numbers above.
>
> Best regards,
> [your name]

---

## d. Permissions: UC IPM text, commercial use, JH photos

**To:** [JH contact], cc [Lecturer]

> **Subject:** Permissions we need before the app goes beyond the classroom
>
> Dear [JH contact],
>
> Before the project is shown publicly or used by growers, we want to make sure we are allowed to use everything in
> it. Three things are open:
>
> 1. **UC IPM text.** All advice comes from UC IPM pages. UC IPM's legal notice allows reproduction for educational
>    purposes, but storing the text in a retrieval system for other uses needs their written permission, and
>    commercial distribution is not allowed. Does JH have a contact at UC IPM or UC ANR, or would you like us to
>    write to them on JH's behalf? <!-- strawberry-rag/README.md lines 193-202, citing https://ipm.ucanr.edu/GENERAL/copyright.html -->
> 2. **Commercial use.** The photo model was trained on public photos, and 69% of them have a non-commercial licence
>    (CC BY-NC). The base model we fine-tuned (BioCLIP 2) was itself trained on images with mixed licences, and the
>    free weather service we use (Open-Meteo) is free only for non-commercial use. If JH may want to use the app
>    commercially later, we would retrain on commercially usable photos plus JH's own, and switch to a paid weather
>    plan. Is commercial use something JH is considering? <!-- docs/GOALS.md line 68; strawberry-vision/README.md lines 206-209; strawberry-weather/README.md "Data and licences" -->
> 3. **JH's photos.** Most pest and disease photos in the Dropbox folder seem to come from other sources: the
>    insect photos carry UC IPM photo-library file codes and the "© Regents, University of California" watermark,
>    and others look like web images (for example from Bugwood). UC IPM does not allow its photos to be used in
>    software without written consent, so we will use these only to test our model internally, never to train it or
>    to publish them. About 20 phone photos (Fusarium wilt, Neopestalotiopsis, salinity, rain injury) look like JH's
>    own: are they? If so, may we (a) use them to train and test the model, and (b) show some in our paper, poster and
>    demo, and with what credit line?
>    <!-- strawberry-vision/docs/JH_PHOTOS.md, sections "What JH sent" and "Where the photos come from" (207 images: 69 UC IPM, 80 other web images, 20 UUID phone photos, 38 product labels; provenance inferred from file names and watermarks) and "Usage and licensing"; UC IPM photo terms: https://ipm.ucanr.edu/GENERAL/copyright.html (checked 2026-11-10) -->
>
> Thank you for helping us get this right.
>
> Best regards,
> [your name]

---

## e. Real grower questions for a test

**To:** [JH contact] (or via [Lecturer])

> **Subject:** Could you share 30–50 questions growers really ask?
>
> Dear [JH contact],
>
> The app can also answer typed questions about the 21 strawberry insect and mite pests on UC IPM's strawberry page.
> So far we tested it with questions we wrote ourselves, which sound like students, not growers. Could you send us
> 30–50 questions that growers or field staff actually ask JH, written the way they ask them? For example:
> "my leaves look dusty and yellow underneath, what is it?" or "when do I spray for lygus?".
>
> - Any pests are fine, including ones the app does not cover (diseases, weeds, other crops): we want to check that it
>   politely declines those.
> - Spelling mistakes and short questions are welcome; that is what real questions look like.
> - If you can add one line on what a good answer must mention, even better, but it is not needed.
>
> We will keep these questions aside as a test only: we will not tune the system on them, so the score stays honest.
> A spreadsheet or a plain list by email both work.
>
> Thank you,
> [your name]

---

## f. Photos: thank you, and a follow-up

**To:** [JH contact] · **Attach (optional):** `strawberry-vision/docs/TAXONOMY.md`

> **Subject:** Thank you for the photos, and a small follow-up
>
> Dear [JH contact],
>
> Thank you very much for the Dropbox folder you shared on 6 November. It is really useful: the product labels and
> data sheets are already in our product study, and we will use the pest photos as an extra test for the model.
> <!-- strawberry-rag/docs/JH_CATALOG.md line 3 (received 2026-11-06); strawberry-vision/docs/JH_PHOTOS.md, section "The clean held-out field test set" -->
>
> Our biggest gap is photos taken in real strawberry fields. The model is right on 97% of close-up test photos but on
> only 87% of photos of pests on real strawberry plants, and spider mites are the weakest of your two priority pests
> (80% on the 15 such photos we have). The pest photos in the folder are mostly sharp reference close-ups, many from
> UC IPM's photo library, with only 5 spider-mite and 3 lygus photos that show the insect, so they cannot fill that
> gap. Could JH share more?
> <!-- 0.971 / 0.874: strawberry-vision/README.md lines 129-130; spider mites 0.80 n=15: strawberry-vision/runs/production/report.md (test_context per-class table); 5 spider-mite and 3 lygus organism photos: strawberry-vision/docs/JH_PHOTOS.md, table "pest_organism per label"; provenance: same file, "Where the photos come from" -->
>
> 1. **Spider mites and lygus bugs from the field**, at least 30–50 of each and more if possible, from several
>    different fields and dates. Leaf undersides, fruit and whole-plant shots are all useful, including blurry or
>    "normal" phone photos, and damage photos (stippling, webbing, cat-facing) where someone confirmed the cause.
> 2. **Cyclamen (and broad) mite photos.** There are too few public photos to train on, so today the app cannot
>    recognise this pest from a photo at all; we would need around 100 to add it.
>    <!-- strawberry-vision/docs/TAXONOMY.md line 69 (40 usable public photos, 28 for training, under the 40 minimum); strawberry-vision/docs/JH_PHOTOS.md, section "What is still missing (ask JH)" (30-50 per pest for a field test set; cyclamen class needs >= 100) -->
> 3. **Where each photo comes from.** Please group them by field (or plot) and date, for example one folder per
>    visit called `RanchA_Plot3_2026-11-12`, or a spreadsheet with the file name, pest, field/plot, date and who
>    identified the pest. Photos from the same plant or visit must stay together in training or in testing; otherwise
>    our test score looks better than it really is.
>    <!-- strawberry-vision/docs/TAXONOMY.md lines 73-86 (labels.csv: group_id, verified_by); docs/PLAN.md #13 point 3 -->
>
> We also need two decisions from a JH agronomist (details in the attached `TAXONOMY.md`):
>
> - **Caterpillars:** the model has five caterpillar classes (armyworms, cutworms, corn earworm, loopers,
>   leafrollers). Should it keep five, or say just "caterpillar" and let the advice cover all of them? Look-alike
>   caterpillars are where the model makes most of its confident mistakes. <!-- strawberry-vision/docs/TAXONOMY.md lines 58, 90, 94 (look-alike caterpillars labelled confidently 58% of the time) -->
> - **Damage-only photos:** should the app recognise damage when the pest itself is not in the photo (stippling,
>   cat-facing, bronzing, spittle foam)? If yes, which kinds of damage matter most, and who can confirm the cause for
>   each photo?
>
> Thank you again for your help.
>
> Best regards,
> [your name]

---

## Cover note (if everything goes through the lecturer in one email)

> **Subject:** JH Biotech strawberry project: a few requests for JH
>
> Dear [Lecturer],
>
> Our group has a few questions and requests for JH Biotech. Would you prefer to forward them, or may we write to
> [JH contact] directly? In short, we would like:
>
> 1. an agronomist to review our advice sheet and weather cut-offs;
> 2. answers to four questions about JH's product labels;
> 3. JH's view on how cautious the photo app should be (wrong advice vs. referring to an expert);
> 4. permission questions: UC IPM text, commercial use, and using JH's photos;
> 5. 30–50 real grower questions for a fair test;
> 6. more field photos of spider mites, lygus bugs and cyclamen mites, grouped by field and date.
>
> The individual messages are below. Answers by [date] would let us include them in the final demo and paper. Thank
> you!
>
> Best regards,
> [your name], Group 1
