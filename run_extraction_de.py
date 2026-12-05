import json
import os
from src.extraction.extractor import extract_job
import time

with open("data/raw/new_jobs_de.json", "r", encoding="utf-8") as f:
    jobs = json.load(f)

result_path = "data/processed/jobs_extracted_de.json"
if os.path.exists(result_path):
    with open(result_path, "r", encoding="utf-8") as f:
        result = json.load(f)
else:
    result = []

existing_ids = {item["id"] for item in result}
failed = []
failed_in_a_row = 0

def save_results():
    with open(result_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

def save_report():
    with open("data/processed/extraction_report_de.json", "w", encoding="utf-8") as f:
        json.dump({"total": len(jobs), "ok": len(result), "failed": failed}, f, ensure_ascii=False, indent=2)

for job in jobs:
    if job["id"] in existing_ids:
        print("skip", job["id"])
        continue

    print("Processing job:", job["id"])
    extracted = None
    for attempt in range(4):
        try:
            extracted = extract_job(job["raw_text"])
            if extracted is None or not extracted.title:
                raise ValueError("empty extraction (no title)")
            break
        except Exception as e:
            extracted = None
            print("error", job["id"], "attempt", attempt + 1, e)
            time.sleep(10 * 3 ** attempt)
    if not extracted:
        print("Failed to extract job data for:", job["id"])
        failed.append(job["id"])
        failed_in_a_row += 1
        if failed_in_a_row >= 3:
            print("3 jobs failed in a row, the API is overloaded. Stop, run again later.")
            break
        continue
    failed_in_a_row = 0
    extracted.id = job["id"]
    extracted.source = job["source"]
    extracted.url = job["url"]

    result.append(extracted.model_dump())
    existing_ids.add(job["id"])
    save_results()
    print(job["id"], extracted.title, "|", extracted.company)
save_results()
save_report()
