
def precision_at_k(ranked_ids, fit_ids, k=5):
    number = sum(1 for id in ranked_ids[:k] if id in fit_ids)
    return(number / k)

def hit_at_k(ranked_ids, fit_ids, k=5):
    return 1 if any(id in fit_ids for id in ranked_ids[:k]) else 0

def first_fit_rank(ranked_ids, fit_ids):
    for i, job_id in enumerate(ranked_ids):
        if job_id in fit_ids:
            return i+1
    return None

def mean_fit_rank(ranked_ids, fit_ids):
    ids = []
    for i, id in enumerate(ranked_ids):
        if id in fit_ids:
            ids.append(i+1)
    return sum(ids)/len(ids) if ids else None

def fmt(x):
    return "-" if x is None else f"{x:.2f}"