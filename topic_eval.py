import json
import random
import sys
from src.loader import load_jobs
from src.matching.profile import MY_PROFILE
from src.evaluation.metrics import precision_at_k, mean_fit_rank, fmt
from src.evaluation.rankers import (
    rank_by_embeddings,
    rank_by_exact_cosine,
    rank_by_skill_overlap,
    rank_by_bm25,
)

split = sys.argv[1] if len(sys.argv) > 1 else "tune"
with open("data/eval/topic_labels.json", "r", encoding="utf-8") as f:
    topic = json.load(f)
with open(f"data/eval/{split}_labels.json", "r", encoding="utf-8") as f:
    split_ids = {label["id"] for label in json.load(f)}

topic = {job_id: score for job_id, score in topic.items() if job_id in split_ids}
jobs, _ = load_jobs()
jobs_by_id = {job["id"]: job for job in jobs}
candidates = [jobs_by_id[job_id] for job_id in topic]
random.Random(0).shuffle(candidates)
methods = {
    "embeddings": rank_by_embeddings,
    "exact cosine": rank_by_exact_cosine,
    "skill overlap": rank_by_skill_overlap,
    "BM25": rank_by_bm25,
}

print(f"split: {split}, jobs: {len(candidates)}")
print("| method | relevant if | n_relevant | precision@5 | mean_rank |")
print("|---|---|---|---|---|")
for threshold in (2, 1):
    relevant = {job_id for job_id, score in topic.items() if score >= threshold}
    for name, ranker in methods.items():
        ranked = ranker(candidates, MY_PROFILE)
        print(f"| {name} | score>={threshold} | {len(relevant)} | "
              f"{precision_at_k(ranked, relevant, k=5):.2f} | {fmt(mean_fit_rank(ranked, relevant))} |")
    n = len(candidates)
    print(f"| random | score>={threshold} | {len(relevant)} | "f"{len(relevant) / n:.2f} | {fmt((n + 1) / 2)} |")