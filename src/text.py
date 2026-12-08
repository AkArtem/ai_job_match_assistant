def job_to_text(job):
    result =[]
    if job.get("title"):
        result.append(job.get("title"))
    if job.get("required_skills"):
        result.append(", ".join(job.get("required_skills") or []))
    if job.get("education"):
        result.append(job.get("education"))
    if job.get("required_experience"):
        result.append(job.get("required_experience"))
    if job.get("location"):
        result.append(job.get("location"))
    all_job = ", ".join(result)
    return all_job

def profile_to_text(profile):
    text = ", ".join(profile.skills)
    summary = profile.summary + " Skills: " + text
    return summary

def value_or_not_stated(x):
    if x is None or x == "" or x == []:
        return "not stated"
    return x

def job_to_explain_text(job):
    lines = [
        f"Title: {value_or_not_stated(job.get('title'))}",
        f"Company: {value_or_not_stated(job.get('company'))}",
        f"Location: {value_or_not_stated(job.get('location'))}",
        f"Work model: {value_or_not_stated(job.get('work_model'))}",
        f"Employment type: {value_or_not_stated(job.get('employment_type'))}",
        f"Required skills: {value_or_not_stated(', '.join(job.get('required_skills') or []))}",
        f"Preferred skills: {value_or_not_stated(', '.join(job.get('preferred_skills') or []))}",
        f"Min hours per week: {value_or_not_stated(job.get('min_hours_per_week'))}",
        f"Max hours per week: {value_or_not_stated(job.get('max_hours_per_week'))}",
        f"Required German: {value_or_not_stated(job.get('min_german'))}",
        f"Required English: {value_or_not_stated(job.get('min_english'))}",
        f"Education: {value_or_not_stated(job.get('education'))}",
        f"Experience: {value_or_not_stated(job.get('required_experience'))}",
    ]
    return "\n".join(lines)