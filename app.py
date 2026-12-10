import streamlit as st
from src.loader import load_jobs
from src.retrieval.store import search
from src.matching.filters import hard_filter
from src.matching.profile import MY_PROFILE, PROFILE_B
from src.text import profile_to_text
from src.generation.explain import explain_match
from build_index_de import build_index_if_empty, EXCLUDED_GERMANY_IDS
import os
try:
    for name in ("GEMINI_API_KEY", "GEMINI_MODEL"):
        if name in st.secrets:
            os.environ[name] = st.secrets[name]
except Exception:
    pass

st.set_page_config(page_title="AI Job Match Assistant", layout="wide")

@st.cache_resource
def get_jobs(path):
    jobs, _ = load_jobs(path)
    jobs = [job for job in jobs if str(job.get("id")) not in EXCLUDED_GERMANY_IDS]
    jobs_by_id = {job["id"]: job for job in jobs if job.get("id")}
    return jobs, jobs_by_id

@st.cache_resource
def get_collection(name, path, exclude_ids):
    return build_index_if_empty(name, path, exclude_ids)

st.title("AI Job Match Assistant")
st.caption("Project: matches real job postings to a candidate profile (Gemini extraction, multilingual embeddings, rule-based filter). The ranking is experimental, see the Evaluation page.")
PROFILES = {
    "A: Student (20 h/week)": MY_PROFILE,
    "B: Graduate (40 h/week)": PROFILE_B,
}
DATASETS = {
    "Austria": ("data/public/jobs_austria.json", "jobs"),
    "Germany": ("data/public/jobs_germany.json", "jobs_de"),
}
DATASET_LABELS = {
    "Austria (165 jobs)": "Austria",
    "Germany (229 jobs)": "Germany",
}
LIMIT = 5
choice = st.selectbox("Profile", list(PROFILES))
dataset_label = st.selectbox("Dataset", list(DATASET_LABELS))
dataset_name = DATASET_LABELS[dataset_label]
dataset_path, collection_name = DATASETS[dataset_name]
jobs, jobs_by_id = get_jobs(dataset_path)
col = get_collection(collection_name, dataset_path, exclude_ids=EXCLUDED_GERMANY_IDS)
profile = PROFILES[choice]
n = st.slider("Number of results", 3, 10, 5)
clicked = st.button("Find matches", type="primary")

if "explain_count" not in st.session_state:
    st.session_state["explain_count"] = 0
if "explanations" not in st.session_state:
    st.session_state["explanations"] = {}

if clicked:
    if col.count() == 0:
        st.error("The ChromaDB index is empty. Run: python -m src.retrieval.store")
    else:
        with st.spinner("Searching and filtering jobs..."):
            results = search(profile_to_text(profile), n=col.count(), collection=col)
            ordered = [
                jobs_by_id[result["id"]]
                for result in results
                if result.get("id") in jobs_by_id
            ]
            similarity = {
                result["id"]: result["similarity"]
                for result in results
                if result.get("id") in jobs_by_id
            }
            kept, removed = hard_filter(ordered, profile)
            st.session_state["kept"] = kept
            st.session_state["removed"] = removed
            st.session_state["similarity"] = similarity
            st.session_state["result_profile"] = choice
            st.session_state["result_dataset"] = dataset_name
            st.session_state["jobs_by_id"] = jobs_by_id

REASONS = {
    "german_level": "Required German level is higher than your level",
    "employment_type": "This vacancy requires full-time employment, which this profile does not accept",
    "max_hours_per_week": "The required minimum working hours exceed your weekly limit",
}

if "kept" in st.session_state:
    st.divider()
    st.header(
        f"Matching vacancies: {st.session_state.get('result_profile', '')} "
        f"({st.session_state.get('result_dataset', '')})"
    )

    kept = st.session_state["kept"]
    removed = st.session_state["removed"]
    similarity = st.session_state["similarity"]
    result_jobs_by_id = st.session_state["jobs_by_id"]
    displayed = kept[:n]

    if not displayed:
        st.info("No matching vacancies found for this profile")
    else:
        for job in displayed:
            job_id = job["id"]
            score = similarity.get(job_id, 0.0)
            st.subheader(job.get("title") or "Untitled vacancy")
            c1, c2, c3 = st.columns(3)
            c1.write(f"**Company:** {job.get('company') or 'Unknown'}")
            c2.write(f"**Location:** {job.get('location') or 'Unknown'}")
            c3.metric("Similarity", f"{score:.2f}")
            url = job.get("url")
            if url:
                st.link_button("Open vacancy", url)
            key = f"{st.session_state['result_dataset']}_{st.session_state['result_profile']}_{job_id}"
            explanations = st.session_state["explanations"]
            if key in explanations:
                result = explanations[key]
                st.progress(result.match_score / 100, text=f"AI estimate: {result.match_score}/100 (not validated)")
                st.write(result.summary)
                st.write("**Matching skills:** " + (", ".join(result.matching_skills) or "none"))
                st.write("**Skill gaps:** " + (", ".join(result.skill_gaps) or "none"))
            elif st.button("Explain match", key=f"explain_{key}", disabled=st.session_state["explain_count"] >= LIMIT):
                result_profile = PROFILES[st.session_state["result_profile"]]
                try:
                    explanations[key] = explain_match(result_profile, job)
                    st.session_state["explain_count"] += 1
                    st.rerun()
                except Exception as e:
                    st.warning("Explanation unavailable, try later")
                    st.code(f"{type(e).__name__}: {str(e)[:300]}")
            st.divider()
    st.write(f"Showing {len(displayed)} of {len(kept)} jobs")
    st.caption(f"Explanations used: {st.session_state['explain_count']}/{LIMIT}")

    with st.expander(f"Filtered out: {len(removed)}"):
        if not removed:
            st.write("No vacancies were filtered out")
        else:
            for job_id, reason in removed:
                job = result_jobs_by_id.get(job_id, {})
                title = job.get("title") or "Unknown vacancy"
                company = job.get("company") or "Unknown company"
                st.write(f"**{title}** — {company}")
                st.caption(REASONS.get(reason, reason))
                st.divider()
    st.caption("Ranking is experimental: after filtering, no method beats random order reliably")