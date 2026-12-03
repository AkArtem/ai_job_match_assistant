# Evaluation
in progress.Numbers below are from the **tune** set only; the hold-out set has not been evaluated yet.

## Setup
- 39 real job postings (Austria, karriere.at / LinkedIn), labelled by hand as fit / not fit for one candidate profile (German A2, English C1, max 20 h/week, data/ML Werkstudent).
- Stratified split with fixed seed: 26 tune (9 fit) / 13 hold-out (5 fit). The hold-out set is evaluated once, at the end.
- Metrics: precision@5, first fit rank, mean rank of fit jobs. Candidates are shuffled with a fixed seed before ranking, so ties in a ranker cannot favour fit jobs.
- One profile and 26 jobs: differences of one job change precision@5 by 0.2. Treat the numbers as indicative, not as proof.

## Results on tune

| method | filter | n_jobs | precision@5 | first_fit_rank | mean_fit_rank | fits_lost |
|---|---|---|---|---|---|---|
| embeddings | no | 26 | 0.60 | 1 | 11.44 | 0 |
| embeddings | yes | 12 | 0.80 | 1 | 5.78 | 0 |
| skill overlap | no | 26 | 0.60 | 2 | 11.89 | 0 |
| skill overlap | yes | 12 | 1.00 | 1 | 5.67 | 0 |
| BM25 | no | 26 | 0.60 | 1 | 12.11 | 0 |
| BM25 | yes | 12 | 0.80 | 1 | 6.00 | 0 |
| random | no | 26 | 0.35 | - | 13.50 | 0 |

## What this shows
- The hard filter does most of the work: it removes 14 of 26 jobs and loses no fit job. After filtering, 9 of 12 jobs are fit, so random order already gives precision@5 of about 0.75.
- All three rankers beat random order without the filter (0.60 vs 0.35), but they are not distinguishable from each other on 26 jobs.
- Embeddings are not shown to be better than BM25 or skill overlap on this data.

## Limitations
- One candidate profile, 26 tune jobs, labels made by one person.
- The filter is conservative (unknown values are kept), so some false positives remain.
- A first version of this evaluation had a leak: the labels file lists fit jobs first, and ties in the baselines favoured them. Fixed by shuffling candidates.
