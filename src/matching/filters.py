import re
SOFT_WORDS = ("wünschenswert", "erwünscht", "von vorteil", "a plus", "nice to have", "preferred", "advantage")
WORD_LEVELS = (
    (6, r"flie(ß|ss)end|verhandlungssicher|ausgezeichnet|hervorragend|muttersprach|fluent|excellent"),
    (5, r"sehr gut|very good|\bsicher(e|es|er|en)?\b|proficient|business proficiency"),
    (4, r"\bgut"),
)
FULL_TIME_HOURS = 35


def drop_english_parts(text):
    parts = [part for part in re.split(r"[,;]", text)
             if not (("englisch" in part or "english" in part) and "deutsch" not in part and "german" not in part)]
    return ", ".join(parts)


def german_to_rank(text):
    if not text:
        return None
    text = text.lower()

    if ("oder englisch" in text or "oder deutsch" in text
            or "or english" in text or "or german" in text):
        return None
    text = drop_english_parts(text)
    if any(word in text for word in SOFT_WORDS):
        return None

    cefr_ranks = {"a1": 1, "a2": 2, "b1": 3, "b2": 4, "c1": 5, "c2": 6}
    cefr_levels = re.findall(r"\b(a1|a2|b1|b2|c1|c2)\b", text)
    if cefr_levels:
        return min(cefr_ranks[level] for level in cefr_levels)
    for rank, pattern in WORD_LEVELS:
        if re.search(pattern, text):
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
        has_full_time = any(term in employment_type for term in ("voll", "full"))
        has_part_time = any(term in employment_type for term in ("teil", "part"))
        if has_full_time and not has_part_time and not profile.accepts_full_time:
            removed.append((job.get("id"), "employment_type"))
            continue
        min_hours = job.get("min_hours_per_week")
        if min_hours is not None and min_hours > profile.max_hours_per_week:
            full_time_number = has_full_time and has_part_time and min_hours >= FULL_TIME_HOURS
            if not full_time_number:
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