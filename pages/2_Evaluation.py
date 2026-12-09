import pandas as pd
import streamlit as st

st.title("Evaluation")
st.write(
    "Does the ranking put suitable jobs near the top? I labelled the postings by hand "
    "and compared three simple ranking methods with a random order. All three do better "
    "than random, but the results do not show a clear winner."
)

st.subheader("How it was measured")
st.markdown(
    """
- **Data:** 165 postings from Austria and 229 from Germany.
  The Austrian evaluation uses 135 postings: 90 for tuning and 45 for the hold-out set.
  The Germany evaluation uses a separate set of 77 postings for profile B before filtering.
- **Labels:** every posting got a topic score based on its content: 2 = exactly the target role,
  1 = a nearby role, 0 = something else. Language level and working hours are ignored here,
  so the labels are independent of the filter rules.
- **Methods:** embeddings (exact cosine similarity), skill overlap and BM25 (word matching).
- **Main metric: mean rank.** This is the average position of the relevant postings in the
  ranking. Lower is better. With a random ranking, the expected mean rank is (N + 1) / 2,
  which is roughly half the list size.
- **Precision@5** (the share of relevant postings among the top 5) is also shown.
  However, it is less informative here: when many postings are relevant, even a random
  ranking can have a high Precision@5.
- **Score 1+** includes both exact matches (score 2) and nearby roles (score 1).
- **Austria:** 90 postings for tuning and 45 for the hold-out set.
  **Germany:** a separate set for profile B (graduate, German B1, up to 40 h).
  The hold-out and Germany sets were each evaluated once, after the methods were fixed.
"""
)

COLUMNS = [
    "Method",
    "Score 2 precision@5",
    "Score 2 mean rank",
    "Score 1+ precision@5",
    "Score 1+ mean rank",
]

austria_tune = pd.DataFrame(
    [
        ["Embeddings", 1.00, 18.61, 1.00, 31.09],
        ["Skill overlap", 0.40, 39.89, 0.80, 37.77],
        ["BM25", 0.80, 22.00, 1.00, 31.91],
        ["Random", 0.20, 45.50, 0.48, 45.50],
    ],
    columns=COLUMNS,
).set_index("Method")

austria_holdout = pd.DataFrame(
    [
        ["Embeddings", 0.60, 11.20, 1.00, 16.73],
        ["Skill overlap", 1.00, 11.07, 1.00, 17.88],
        ["BM25", 0.40, 13.40, 1.00, 16.19],
        ["Random", 0.33, 23.00, 0.58, 23.00],
    ],
    columns=COLUMNS,
).set_index("Method")

germany = pd.DataFrame(
    [
        ["Embeddings", 1.00, 22.74, 1.00, 32.95],
        ["Skill overlap", 1.00, 24.00, 1.00, 33.69],
        ["BM25", 0.80, 26.31, 1.00, 34.37],
        ["Random", 0.54, 36.50, 0.86, 36.50],
    ],
    columns=COLUMNS,
).set_index("Method")

st.subheader("Results")
tab_at, tab_de = st.tabs(["Austria", "Germany"])

with tab_at:
    st.markdown("**Hold-out set** (45 postings, 15 with score 2, 26 with score 1 or higher)")
    st.dataframe(austria_holdout)
    st.caption("Mean rank for score-2 postings. Lower is better.")
    st.bar_chart(austria_holdout[["Score 2 mean rank"]])

    st.markdown("**Tuning set** (90 postings, 18 with score 2, 43 with score 1 or higher)")
    st.dataframe(austria_tune)

with tab_de:
    st.markdown(
        "**Germany, profile B** (72 postings after filtering, 39 with score 2, "
        "62 with score 1 or higher)"
    )
    st.dataframe(germany)
    st.caption("Mean rank for score-2 postings. Lower is better.")
    st.bar_chart(germany[["Score 2 mean rank"]])

st.subheader("All three sets side by side")
st.write(
    "The sets have different sizes, so I divide each mean rank by the expected mean rank "
    "of a random order (score 2 only). Lower is better; 1.00 means the method performs "
    "like random."
)

ratio = pd.DataFrame(
    [
        ["Embeddings", 0.41, 0.49, 0.62],
        ["Skill overlap", 0.88, 0.48, 0.66],
        ["BM25", 0.48, 0.58, 0.72],
    ],
    columns=["Method", "Austria tuning", "Austria hold-out", "Germany"],
).set_index("Method")

st.dataframe(ratio)

st.subheader("What I take from this")
st.markdown(
    """
- All three methods achieve a lower mean rank than random on all three sets.
- Embeddings have the lowest mean rank on the tuning set and in Germany.
  On the Austrian hold-out set, skill overlap is slightly ahead (11.07 vs. 11.20).
  These differences are small, there are only 15 to 39 relevant postings per set,
  and I did not run a significance test. So I cannot say that one method is clearly best.
- Skill overlap is a good example of why the results need to be interpreted carefully:
  it is close to random on the tuning set (39.89 vs. 45.50), but performs almost identically
  to embeddings on the hold-out set.
- For score 1+ (exact and nearby roles), the differences between methods are less clear.
  Many postings already belong to this broader group.
- The hard filter has a bigger practical effect than ranking. In Austria it removed about
  70% of the postings without losing any labelled fit. In Germany it removed 5 of 77 postings,
  one of which was relevant.
"""
)