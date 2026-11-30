def rank_by_embeddings(jobs, profile):
    from src.retrieval.store import search, collection
    from pipeline import profile_to_text

    ids = {job["id"] for job in jobs}
    results = search(profile_to_text(profile), n=collection.count())
    return [r["id"] for r in results if r["id"] in ids]