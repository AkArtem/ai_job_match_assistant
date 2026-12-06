import json
from src.retrieval.store import client, add_jobs
collection_de = client.get_or_create_collection(name="jobs_de", metadata={"hnsw:space": "cosine"})
with open("data/processed/jobs_extracted_de.json", "r", encoding="utf-8") as f:
    jobs = json.load(f)
jobs = [job for job in jobs if str(job.get("id")) not in {"248", "340"}]
add_jobs(jobs, collection=collection_de)
print(collection_de.count())

