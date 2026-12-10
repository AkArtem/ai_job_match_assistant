import json
from src.retrieval.store import client, add_jobs

EXCLUDED_GERMANY_IDS = {"248", "340"}

def build_index_if_empty(collection_name, path, exclude_ids=()):
    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )
    if collection.count() == 0:
        with open(path, "r", encoding="utf-8") as f:
            jobs = json.load(f)
        excluded = {str(job_id) for job_id in exclude_ids}
        jobs = [job for job in jobs if str(job.get("id")) not in excluded]
        add_jobs(jobs, collection=collection)

    print(collection.count())
    return collection


def build_index_de_if_empty(collection_de=None):
    if collection_de is not None:
        if collection_de.count() == 0:
            with open("data/public/jobs_germany.json", "r", encoding="utf-8") as f:
                jobs = json.load(f)
            jobs = [job for job in jobs if str(job.get("id")) not in EXCLUDED_GERMANY_IDS]
            add_jobs(jobs, collection=collection_de)
        print(collection_de.count())
        return collection_de

    return build_index_if_empty(
        "jobs_de",
        "data/public/jobs_germany.json",
        exclude_ids=EXCLUDED_GERMANY_IDS,
    )


if __name__ == "__main__":
    build_index_de_if_empty()