from src.evaluation.evaluate import evaluate
from src.evaluation.rankers import rank_by_embeddings, rank_by_skill_overlap, rank_by_bm25
from src.matching.profile import MY_PROFILE

methods = {
    "embeddings": rank_by_embeddings,
    "skill overlap": rank_by_skill_overlap,
    "BM25": rank_by_bm25,
}

print("| method | filter | n_jobs | precision@5 | first_fit_rank | mean_fit_rank | fits_lost |")
print("|---|---|---|---|---|---|---|")
for name, ranker in methods.items():
    for use_filter in (False, True):
        r = evaluate(ranker, MY_PROFILE, use_filter=use_filter)
        print(f"| {name} | {'yes' if use_filter else 'no'} | {r['n_jobs']} | "
              f"{r['precision@5']:.2f} | {r['first_fit_rank']} | "
              f"{r['mean_fit_rank']:.2f} | {r['fits_lost_by_filter']} |")

r = evaluate(rank_by_embeddings, MY_PROFILE, use_filter=False)
print(f"| random | no | {r['n_jobs']} | {r['n_fit'] / r['n_jobs']:.2f} | - | "
      f"{(r['n_jobs'] + 1) / 2:.2f} | 0 |")
