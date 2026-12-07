import sys
from src.evaluation.evaluate import evaluate
from src.evaluation.metrics import fmt
from src.evaluation.rankers import (
    rank_by_embeddings,
    rank_by_exact_cosine,
    rank_by_skill_overlap,
    rank_by_bm25,
)
from src.matching.profile import MY_PROFILE

split = sys.argv[1] if len(sys.argv) > 1 else "tune"
labels_path = f"data/eval/{split}_labels.json"
methods = {
    "embeddings": rank_by_embeddings,
    "exact cosine": rank_by_exact_cosine,
    "skill overlap": rank_by_skill_overlap,
    "BM25": rank_by_bm25,
}

print(f"split: {split}")
print("| method | filter | n_jobs | precision@5 | first_fit_rank | mean_fit_rank | fits_lost |")
print("|---|---|---|---|---|---|---|")
for name, ranker in methods.items():
    for use_filter in (False, True):
        r = evaluate(ranker, MY_PROFILE, labels_path=labels_path, use_filter=use_filter)
        print(f"| {name} | {'yes' if use_filter else 'no'} | {r['n_jobs']} | "
              f"{r['precision@5']:.2f} | {r['first_fit_rank']} | "
              f"{fmt(r['mean_fit_rank'])} | {r['fits_lost_by_filter']} |")

r = evaluate(rank_by_embeddings, MY_PROFILE, labels_path=labels_path, use_filter=False)
print(f"| random | no | {r['n_jobs']} | {r['n_fit'] / r['n_jobs']:.2f} | - | "
      f"{fmt((r['n_jobs'] + 1) / 2)} | 0 |")
