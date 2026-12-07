import re

def rank_by_embeddings(jobs, profile):
    from src.retrieval.store import search, collection
    from pipeline import profile_to_text

    ids = {job["id"] for job in jobs}
    results = search(profile_to_text(profile), n=collection.count())
    ranked_ids = [r["id"] for r in results if r["id"] in ids]
    if len(ranked_ids) < len(jobs):
        missing_count = len(jobs) - len(ranked_ids)
        print(f"WARNING: embeddings index is missing {missing_count} jobs.")
    return ranked_ids

def rank_by_skill_overlap(jobs, profile):
    my_skills = {s.lower() for s in profile.skills}
    scores = {}
    for job in jobs:
        skills = (job["required_skills"] or []) + (job["preferred_skills"] or [])
        job_skills = {s.lower() for s in skills}
        scores[job["id"]] = len(my_skills & job_skills)
    job_ids = [job["id"] for job in jobs]
    return sorted(job_ids, key=lambda job_id: scores[job_id], reverse=True)

def rank_by_bm25(jobs, profile):
    from src.retrieval.embedder import job_to_text
    from pipeline import profile_to_text
    from rank_bm25 import BM25Okapi
    bm25 = BM25Okapi([re.findall(r"\w+", text.lower()) for text in [job_to_text(job) for job in jobs]])
    query = re.findall(r"\w+", profile_to_text(profile).lower())
    scores = bm25.get_scores(query)
    pairs = [(scores[i], jobs[i]["id"]) for i in range(len(jobs))]
    pairs.sort(key=lambda pair: pair[0], reverse=True)
    return [job_id for score, job_id in pairs]

def rank_by_exact_cosine(jobs, profile):
    import numpy as np
    from src.retrieval.embedder import embed, job_to_text
    from pipeline import profile_to_text

    job_texts = [job_to_text(job) for job in jobs]
    job_vectors = np.array(embed(job_texts))
    profile_vectors = np.array(embed([profile_to_text(profile)])[0])
    job_vectors = job_vectors / np.linalg.norm(job_vectors, axis=1, keepdims=True)
    profile_vectors = profile_vectors / np.linalg.norm(profile_vectors)
    scores = job_vectors @ profile_vectors
    order = np.argsort(scores)[::-1]
    return [jobs[i]["id"] for i in order]