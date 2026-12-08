import json
import random

from src.loader import load_jobs
from src.matching.filters import hard_filter
from src.matching.profile import PROFILE_B
from src.evaluation.metrics import precision_at_k, mean_fit_rank, fmt
from src.evaluation.rankers import (
    rank_by_exact_cosine,
    rank_by_skill_overlap,
    rank_by_bm25,
)

jobs, _ = load_jobs("data/public/jobs_germany.json")
jobs = [job for job in jobs if str(job["id"]) not in {"248", "340"}]
with open("data/eval/topic_labels_de.json", encoding="utf-8") as f:
    topic = json.load(f)
labelled = [job for job in jobs if str(job["id"]) in topic]
kept, removed = hard_filter(labelled, PROFILE_B)
removed_relevant = sum(1 for job_id, _ in removed if topic.get(str(job_id), 0) >= 2)
print(f"labelled: {len(labelled)}, kept: {len(kept)}, removed: {len(removed)}, removed relevant (>=2): {removed_relevant}")

random.Random(0).shuffle(kept)
methods = {
    "exact cosine": rank_by_exact_cosine,
    "skill overlap": rank_by_skill_overlap,
    "BM25": rank_by_bm25,
}
n = len(kept)
for threshold in (2, 1):
    relevant = {str(job["id"]) for job in kept if topic[str(job["id"])] >= threshold}
    print(f"\nRelevant threshold: {threshold}")
    for name, ranker in methods.items():
        ranked = ranker(kept, PROFILE_B)
        print(f"{name}: precision@5={precision_at_k(ranked, relevant):.2f}, "
              f"mean_fit_rank={fmt(mean_fit_rank(ranked, relevant))}")
    print(f"random: precision@5={len(relevant) / n:.2f}, "
          f"mean_fit_rank={fmt((n + 1) / 2)}")
