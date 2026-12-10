![CI](https://github.com/AkArtem/ai_job_match_assistant/actions/workflows/ci.yml/badge.svg)

**Live demo:** https://ai-job-match-assistant.streamlit.app/ (the first load can take a minute)

# AI Job Match Assistant

This app compares real job postings with a candidate profile and helps find relevant opportunities. For each result, it can also generate an explanation of matching skills and possible gaps using Gemini.

The data: 165 postings from Austria and 229 from Germany (231 collected, 2 student postings left out for the graduate profile).

![App](docs/screenshot.png)

## How it works

1. **Extraction:** Gemini extracts structured information from the vacancy text, such as skills, language requirements and working hours.
2. **Embeddings:** `paraphrase-multilingual-MiniLM-L12-v2` converts vacancies and the candidate profile into 384-dimensional vectors.
3. **Hard filter:** Python rules check German level, employment type and weekly working hours. Vacancies with unknown values are kept.
4. **Ranking:** the remaining vacancies are sorted by cosine similarity to the profile.
5. **Explanation:** Gemini writes a short summary of matching skills and possible gaps.

Filter and ranking are separate because semantic similarity alone cannot tell whether a candidate meets practical requirements. For example, a search for a Werkstudent role returned a Senior Data Analyst position at the top.

## Run locally
Python 3.12 was used.

```
pip install -r requirements.txt
```

Create a `.env` file with `GEMINI_API_KEY=...`, then:

```
streamlit run app.py
python -m pytest -m "not slow"
```
The vector index is built at the first start.

## Reproduce the evaluation

The ChromaDB index is needed only for the `embeddings` row. Build it once with `python -m src.retrieval.store`. The `exact cosine` row needs no index.

```
python compare_methods.py tune
python topic_eval.py tune
python eval_germany.py
```

The hold-out set (`holdout` instead of `tune`) was evaluated once with the final code. Do not tune on it. The numbers in `docs/evaluation.md` come from the filter before the bug fixes of 9 Dec 2026, so a new run can differ a little (see the section "Changes after the evaluation").

## Results
For the Austrian evaluation I manually labelled 135 postings for one candidate profile and split them into 90 tuning and 45 hold-out examples.

- **Ranking.** On the hold-out set, embeddings put the postings that match my topic at a mean rank of 11.2, compared with 23.0 for a random order (about 51% lower). Skill overlap and BM25 are in the same range, so I don't claim that embeddings are the best method.
- **Hard filter.** The filter matters more than the ranking. On the hold-out set it removed 32 of 45 postings without losing any labelled fit. Be careful with this number: many of my constraint labels follow the same rules as the filter.
- After the filter, only 13 postings are left, and no ranking method is clearly better than a random order.

The full methodology and tables are in [`docs/evaluation.md`](docs/evaluation.md).


## Limitations

- **Small evaluation data.** Two candidate profiles, one person labelling, a limited number of relevant postings.
- **Explanations are not validated.** The AI score is not compared with labels.
- **Limited explanations.** The app allows up to 5 AI explanations per session.
- **Extraction errors.** A hand check of postings showed that weekly hours and language levels are the weakest fields (hours are stored as whole numbers, so 38.5 becomes 38). The filter keeps unknown values, so some unsuitable postings remain.
- **Filter rules were edited after the first evaluation,** so the filter results are optimistic (details in `docs/evaluation.md`).
- **Public data.** `data/public` contains only extracted fields, not the original posting texts.

## License

MIT
