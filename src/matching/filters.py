import re
def german_to_rank(text):
    if not text:
        return None
    text = text.lower()

    if ("oder englisch" in text or "oder deutsch" in text
            or "or english" in text or "or german" in text):
        return None
    if "wünschenswert" in text or "von vorteil" in text:
        return None

    cefr_ranks = {"a1": 1, "a2": 2, "b1": 3, "b2": 4, "c1": 5, "c2": 6}
    cefr_levels = re.findall(r"\b(a1|a2|b1|b2|c1|c2)\b", text)
    if cefr_levels:
        return min(cefr_ranks[level] for level in cefr_levels)
    for terms, rank in ((("fließend", "fliessend", "verhandlungssicher", "ausgezeichnet", "hervorragend", "muttersprach", "fluent", "excellent"), 6), (("sehr gut", "very good", "sicher", "proficient", "business proficiency"), 5), (("gut",), 4)):
        if any(term in text for term in terms):
            return rank
    return None

def hard_filter(jobs, profile): 
    LEVEL_TO_RANK = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5, "C2": 6}
    rank_profile = LEVEL_TO_RANK.get(profile.german_level, 0)
    kept = []
    removed = []
    for job in jobs:
        job_german_rank = german_to_rank(job.get("min_german", ""))
        if job_german_rank is not None and job_german_rank > rank_profile:
            removed.append((job.get("id"), "german_level"))
            continue
        employment_type = (job.get("employment_type") or "").lower()
        has_full_time = any(term in employment_type for term in ("voll", "full", "permanent"))
        has_part_time = any(term in employment_type for term in ("teil", "part"))
        if has_full_time and not has_part_time and not profile.accepts_full_time:
            removed.append((job.get("id"), "employment_type"))
            continue
        if job.get("min_hours_per_week") is not None and job.get("min_hours_per_week") > profile.max_hours_per_week:
            removed.append((job.get("id"), "max_hours_per_week"))
            continue
        kept.append(job)
    return kept, removed

if __name__ == "__main__":
    from src.matching.profile import MY_PROFILE
    from src.loader import load_jobs

    jobs, _ = load_jobs()
    kept, removed = hard_filter(jobs, MY_PROFILE)
    print('--- Kept jobs ---')
    print(f"Kept {len(kept)} jobs: {[j['id'] for j in kept]}")
    print('--- Removed jobs ---')
    print(f"Removed {len(removed)} jobs: {removed}")