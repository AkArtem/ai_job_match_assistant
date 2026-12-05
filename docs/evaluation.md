## Data and labels
- 165 real job postings from Austria (karriere.at, LinkedIn). 135 of them are labelled for one candidate profile (German A2, English C1, max 20 h/week, data/ML Werkstudent).
- **Constraint labels ("would I apply now, and is it realistic")**
- **Topic labels (0/1/2)**: (2 = exactly, 1 = nearby, 0 = other). These labels test ranking only, because the filter has already removed everything that is not allowed.
- Split with a fixed seed, by class: **tune 90 postings (22 fit), hold-out 45 postings (12 fit)**. The hold-out set was evaluated once.
- One profile, a small number of positives, one person labelling. Numbers are indicative, not proof.

## Methods
- **embeddings**: `paraphrase-multilingual-MiniLM-L12-v2`, query = profile summary + skills, cosine similarity in ChromaDB.
- **skill overlap**: number of profile skills found in required + preferred skills of the posting.
- **BM25**: word match between profile text and posting text.
- **random**: expected value for a random order.
- Candidates are shuffled with a fixed seed before ranking, so ties cannot favour fit postings.

## Results: constraint labels
Tune (90 postings, 22 fit; with filter 27 postings remain, 0 fits lost)

| method | filter | precision@5 | mean fit rank |
|---|---|---|---|
| embeddings | no | 0.60 | 41.68 |
| skill overlap | no | 0.60 | 41.32 |
| BM25 | no | 0.60 | 34.00 |
| random | no | 0.24 | 45.50 |
| embeddings | yes | 0.80 | 13.55 |
| skill overlap | yes | 1.00 | 13.05 |
| BM25 | yes | 1.00 | 13.27 |
| random | yes | about 0.81 | 14.00 |

Hold-out (45 postings, 12 fit; with filter 13 postings remain, 0 fits lost)

| method | filter | precision@5 | mean fit rank |
|---|---|---|---|
| embeddings | no | 0.40 | 23.33 |
| skill overlap | no | 0.20 | 23.08 |
| BM25 | no | 0.80 | 13.92 |
| random | no | 0.27 | 23.00 |
| embeddings | yes | 0.80 | 7.33 |
| skill overlap | yes | 1.00 | 6.92 |
| BM25 | yes | 1.00 | 6.58 |
| random | yes | about 0.92 | 7.00 |

## Results: topic labels (ranking among postings that pass the filter)
Tune (27 postings: 4 with score 2, 14 with score >= 1)

| method | score >= 2: p@5 / mean rank | score >= 1: p@5 / mean rank |
|---|---|---|
| embeddings | 0.60 / 3.00 | 1.00 / 9.50 |
| skill overlap | 0.40 / 12.50 | 1.00 / 12.86 |
| BM25 | 0.20 / 8.00 | 1.00 / 9.36 |
| random | 0.15 / 14.00 | 0.52 / 14.00 |

Hold-out (12 postings: 3 with score 2, 10 with score >= 1)

| method | score >= 2: p@5 / mean rank | score >= 1: p@5 / mean rank |
|---|---|---|
| embeddings | 0.40 / 5.33 | 1.00 / 6.30 |
| skill overlap | 0.40 / 3.33 | 0.80 / 6.10 |
| BM25 | 0.20 / 5.00 | 0.80 / 6.40 |
| random | 0.25 / 6.50 | 0.83 / 6.50 |

## What this shows
1. **The hard filter is the robust part.** It removes about 70% of the postings (63 of 90 on tune, 32 of 45 on hold-out) and loses no labelled fit. This is partly by construction, because the constraint labels follow the same rules.
2. **After the filter, no ranking method is reliably better than random order.** Mean ranks on the hold-out set are within about one position of the random value (6.6-7.3 against 7.0).
3. **Embeddings looked good on tune topic labels (mean rank 3.0 of 27 for exact matches, random 14.0), but this did not replicate on hold-out** (5.3 of 12, random 6.5). With 4 and 3 positive postings, this is within noise.
4. **Without the filter, BM25 was clearly best on the hold-out set** (mean rank 13.9 of 45, random 23.0), while embeddings were not better than random (23.3). A likely reason: fit postings are mostly student positions, and BM25 matches words such as "Werkstudent" and "Internship" exactly.

## Limitations
- One profile, one labeller, very few positives.
- 96 of 135 constraint labels are rule-based (see above). Filter results on them are optimistic.
- Posting texts are from Austria only (mostly karriere.at). Extraction: postings 001-039 by `gemini-3.1-flash-lite`, the rest by `gemini-3.5-flash-lite`.
- The filter is conservative (unknown values are kept), so false positives remain. A few extraction errors are known (for example "advantage" copied into `min_german`).
- Generated match explanations (`match_score`) have not been evaluated against labels.