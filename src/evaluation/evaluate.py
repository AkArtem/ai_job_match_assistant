import json
import random
from src.loader import load_jobs
from src.matching.filters import hard_filter
from src.evaluation.metrics import precision_at_k, hit_at_k, first_fit_rank, mean_fit_rank

def evaluate(ranker, profile, labels_path="data/eval/tune_labels.json", use_filter=False, k=5):
    with open(labels_path, "r") as f:
        labels = json.load(f)

    jobs, _ = load_jobs()
    jobs_by_id = {job["id"]: job for job in jobs}
    fit_ids = {label["id"] for label in labels if label["fit"]}
    candidates = [jobs_by_id[label["id"]] for label in labels]
    random.Random(0).shuffle(candidates)

    if use_filter:
        candidates, removed = hard_filter(candidates, profile)
        fits_lost_by_filter = sum(1 for job_id, reason in removed if job_id in fit_ids)
    else:
        fits_lost_by_filter = 0

    ranked_ids = ranker(candidates, profile)

    return {
        "precision@5": precision_at_k(ranked_ids, fit_ids, k=k),
        "hit@5": hit_at_k(ranked_ids, fit_ids, k=k),
        "first_fit_rank": first_fit_rank(ranked_ids, fit_ids),
        "mean_fit_rank": mean_fit_rank(ranked_ids, fit_ids),
        "n_jobs": len(candidates),
        "n_fit": len(fit_ids),
        "fits_lost_by_filter": fits_lost_by_filter,
    }
if __name__ == "__main__":
    from src.evaluation.rankers import rank_by_embeddings
    from src.matching.profile import MY_PROFILE

    results = evaluate(rank_by_embeddings, MY_PROFILE, use_filter=True)
    results_no_filter = evaluate(rank_by_embeddings, MY_PROFILE, use_filter=False)
    print(results, results_no_filter)