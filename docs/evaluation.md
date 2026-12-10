## Data and labels
- 165 real job postings from Austria (karriere.at, LinkedIn). 135 of them are labelled for one candidate profile (German A2, English C1, max 20 h/week, data/ML Werkstudent).
- **Constraint labels ("would I apply now, and is it realistic")**
- **Topic labels (0/1/2)**: (2 = exactly, 1 = nearby, 0 = other). Only the content of the posting counts, constraints (German level, hours) are ignored. These labels are independent of the filter rules.
- Split with a fixed seed, by class: **tune 90 postings (22 fit), hold-out 45 postings (12 fit)**. The split is by posting, not by company: 11 companies appear in both parts.
- One profile, a small number of positives, one person labelling. Numbers are indicative, not proof.

## How the hold-out set was used
- No ranking method or setting was chosen based on either split.
- **The filter rules were edited after the first evaluation.** The first results were written on 3 Dec 2026 (commit 326da04). After that the filter was changed on 4 Dec (f58a77d, employment type and German wording) and on 7 Dec (83322d5, `german_to_rank`). I looked at how real postings are worded when I made these changes, so the filter results on the constraint labels are optimistic. The "0 fits lost" result is not an independent test of the filter.
- The hold-out set was first evaluated in an earlier version. After two bugs were fixed (BM25 tokenization, see below) it was evaluated **once more, on 7 Dec 2026, with the final code**. The numbers below are from that run. It will not be run again.

## Methods
- **embeddings**: `paraphrase-multilingual-MiniLM-L12-v2`, query = profile summary + skills. For evaluation the cosine similarity is computed exactly with numpy. The app uses ChromaDB (approximate search), which gave slightly different numbers between runs (differences of about 0.1 in mean rank), so it is not used for evaluation.
- **skill overlap**: number of profile skills found in required + preferred skills of the posting.
- **BM25**: word match between profile text and posting text. A tokenization bug (punctuation stuck to words in the query and in the postings) was fixed. The effect was small (topic labels, mean rank 24.2 before, 22.0 after, which is within noise).
- **random**: expected value for a random order.
- Candidates are shuffled with a fixed seed before ranking, so ties cannot favour fit postings.

## Results: constraint labels (all methods rank the same postings)
Tune (90 postings, 22 fit; with filter 27 postings remain, 0 fits lost)

| method | filter | precision@5 | mean fit rank |
|---|---|---|---|
| embeddings (exact) | no | 0.60 | 42.27 |
| skill overlap | no | 0.60 | 41.32 |
| BM25 | no | 0.60 | 33.73 |
| random | no | 0.24 | 45.50 |
| embeddings (exact) | yes | 0.80 | 13.55 |
| skill overlap | yes | 1.00 | 13.05 |
| BM25 | yes | 0.80 | 13.68 |
| random | yes | about 0.81 | 14.00 |

Exact cosine and the ChromaDB search gave the same numbers on tune in this run.

Hold-out (45 postings, 12 fit; with filter 13 postings remain, 0 fits lost)

| method | filter | precision@5 | mean fit rank |
|---|---|---|---|
| embeddings (exact) | no | 0.40 | 23.33 |
| skill overlap | no | 0.20 | 23.08 |
| BM25 | no | 0.80 | 15.33 |
| random | no | 0.27 | 23.00 |
| embeddings (exact) | yes | 0.80 | 7.33 |
| skill overlap | yes | 1.00 | 6.92 |
| BM25 | yes | 1.00 | 6.67 |
| random | yes | about 0.92 | 7.00 |

## Results: topic labels (all labelled postings, no filter)
Tune (90 postings: 18 with score 2, 43 with score >= 1)

| method | score >= 2: p@5 / mean rank | score >= 1: p@5 / mean rank |
|---|---|---|
| embeddings (exact) | 1.00 / 18.61 | 1.00 / 31.09 |
| skill overlap | 0.40 / 39.89 | 0.80 / 37.77 |
| BM25 | 0.80 / 22.00 | 1.00 / 31.91 |
| random | 0.20 / 45.50 | 0.48 / 45.50 |

Hold-out (45 postings: 15 with score 2, 26 with score >= 1)

| method | score >= 2: p@5 / mean rank | score >= 1: p@5 / mean rank |
|---|---|---|
| embeddings (exact) | 0.60 / 11.20 | 1.00 / 16.73 |
| skill overlap | 1.00 / 11.07 | 1.00 / 17.88 |
| BM25 | 0.40 / 13.40 | 1.00 / 16.19 |
| random | 0.33 / 23.00 | 0.58 / 23.00 |

## Results: Germany (profile B, evaluated once)
A second, fresh set: 231 postings from StepStone (collected with junior and entry-level queries), 2 student positions excluded, 77 postings with topic labels (single labeller, same rules as for Austria). Profile B: graduate, German B1, English C1, up to 40 h/week, full-time accepted. The hard filter removed 5 of 77 postings, one of them with topic score 2. Ranking was done on the 72 postings that passed the filter (39 with score 2 and 62 with score >= 1, derived from the random baseline).

| method | score >= 2: p@5 / mean rank | score >= 1: p@5 / mean rank |
|---|---|---|
| embeddings (exact) | 1.00 / 22.74 | 1.00 / 32.95 |
| skill overlap | 1.00 / 24.00 | 1.00 / 33.69 |
| BM25 | 0.80 / 26.31 | 1.00 / 34.37 |
| random | 0.54 / 36.50 | 0.86 / 36.50 |

Precision@5 is not informative here, because 54% (score >= 2) and 86% (score >= 1) of the postings are relevant, so even a random order scores high. The mean rank is the useful number.

## What this shows
1. **The hard filter is the robust part.** It removes about 70% of the postings (63 of 90 on tune, 32 of 45 on hold-out) and loses no labelled fit. This is partly by construction, because the constraint labels follow the same rules.
2. **After the filter, no ranking method is distinguishable from random order on the Austria sets (profile A).** Only 13 (hold-out) or 27 (tune) postings remain, and mean ranks are close to the random value (hold-out 6.7-7.3 against 7.0).
3. **On topic labels, embeddings and BM25 are clearly better than random on both splits** (hold-out mean rank 11.2 and 13.4 against 23.0; tune 18.6 and 22.0 against 45.5). But the order of the methods is not stable: skill overlap was close to random on tune (39.9) and as good as embeddings on hold-out (11.1 against 11.2). With 15-18 relevant postings and p@5 in steps of 0.2, I do not claim that any method is best.
4. **Without the filter, on constraint labels, BM25 was better than embeddings on both splits** (tune 33.7 against 42.3, hold-out 15.3 against 23.3), and embeddings were not better than random. A likely reason: fit postings are mostly student positions, and BM25 matches words such as "Werkstudent" and "Internship" exactly. These labels are partly rule-based, so this is weak evidence.
5. **On the Germany set, all three methods rank better than random for score >= 2** (mean rank 22.7 to 26.3 against 36.5), and the order is the same as in Austria: embeddings first, then skill overlap, then BM25. Relative to random (mean rank divided by the random value, lower is better), embeddings are 0.41 (Austria tune), 0.49 (Austria hold-out) and 0.62 (Germany), so they are best or tied best on all three sets. The gaps between methods are small, the number of relevant postings is small, and I did not run a significance test, so I do not claim that embeddings are better than the other methods. For score >= 1 the effect is weak (32.95 against 36.5).
6. **The filter is not free.** On the Germany set it removed 1 of 40 relevant postings (2.5%); the reason has not been checked yet.

## Changes after the evaluation (9 Dec 2026)
- `sicher` was matched inside other words ("Informationssicherheit" gave C1). It now matches only whole words.
- "Permanent" (a contract type) is no longer treated as full-time.
- English parts of the field are ignored: "fluent in English, German is a plus" no longer gives C2.
- "erwünscht", "a plus", "nice to have", "preferred" and "advantage" count as soft wording.
- If a posting offers both full-time and part-time, hours of 35 or more are treated as full-time hours and do not remove the posting. Smaller values (for example "Teilzeit ab 30 Stunden") are still checked. This is a heuristic.
- Effect on the data (no labels used): Austria, profile A: 43 postings kept instead of 40 (038 and 093 by the hours rule, 147 by "Permanent"). Germany, profile B: no change (72).

## Known problems that are not fixed
- Weekly hours are stored as whole numbers, so "38,5 hours" became 38 in the data (found in 4 postings). One real extraction error was found: posting 052 has 25 to 39 hours, the text says 38,5. The field type was not changed because the data was not extracted again.
- The model sometimes turns words like "sehr gute Kenntnisse" into a CEFR level (B2, C2). This is a guess and it is not consistent between postings.
- `german_to_rank` turns "gut" into B2 and "sehr gut" into C1. This is my own assumption, not an official table. The English "good" is not handled.

## Limitations
- One profile, one labeller, very few positives.
- 96 of 135 constraint labels are rule-based. Filter results on them are optimistic.
- The split is by posting, so 11 companies appear in both tune and hold-out. This can make hold-out results slightly optimistic.
- Posting texts come from Austria (mostly karriere.at) and Germany (StepStone). The Germany set was collected with entry-level data/ML queries, so many postings are already relevant (base rate 54% for score 2), which makes the ranking task easier than a random sample of the market. Extraction: postings 001-039 by `gemini-3.1-flash-lite`, the rest by `gemini-3.5-flash-lite`.
- The filter is conservative (unknown values are kept), so false positives remain. A few extraction errors are known (for example "advantage" copied into `min_german`).
- Generated match explanations (`match_score`) have not been evaluated against labels. They can also contain invented details: for posting 005 the model listed "fluent German" as a gap, although the text has no language requirement.
