"""
app.py
------
Streamlit UI for the AI Resume <-> Job Description Matcher.

Run with:
    streamlit run app.py
"""

import streamlit as st
from matcher import compute_match
from file_utils import extract_text_from_file

st.set_page_config(
    page_title="AI Resume Matcher",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 AI-Powered Resume ↔ Job Matcher")
st.caption(
    "Paste or upload a resume and a job description to get a match score, "
    "matched/missing skills, and improvement suggestions — powered by "
    "Sentence-BERT embeddings + rule-based explainability."
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("📄 Resume")
    resume_file = st.file_uploader(
        "Upload resume (.txt, .pdf, .docx)", type=["txt", "pdf", "docx"], key="resume"
    )
    resume_text_input = st.text_area(
        "...or paste resume text here", height=280, key="resume_text"
    )

with col2:
    st.subheader("📋 Job Description")
    jd_file = st.file_uploader(
        "Upload job description (.txt, .pdf, .docx)", type=["txt", "pdf", "docx"], key="jd"
    )
    jd_text_input = st.text_area(
        "...or paste job description text here", height=280, key="jd_text"
    )

if st.button("🔍 Analyze Match", type="primary", use_container_width=True):
    resume_text = extract_text_from_file(resume_file) if resume_file else resume_text_input
    jd_text = extract_text_from_file(jd_file) if jd_file else jd_text_input

    if not resume_text or not jd_text:
        st.error("Please provide both a resume and a job description (upload or paste).")
    else:
        with st.spinner("Analyzing... (first run downloads the embedding model)"):
            result = compute_match(resume_text, jd_text)

        st.divider()
        score = result["final_score"]

        st.subheader("Match Result")
        m1, m2, m3 = st.columns(3)
        m1.metric("Overall Match", f"{score}%")
        m2.metric("Semantic Similarity", f"{result['semantic_score']}%")
        m3.metric("Skill Overlap", f"{result['skill_score']}%")

        st.progress(min(int(score), 100))

        st.markdown("### 📝 Explanation")
        st.info(result["explanation"])

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**✅ Matched Skills**")
            st.write(", ".join(result["matched_skills"]) or "None found")
        with c2:
            st.markdown("**❌ Missing Skills**")
            st.write(", ".join(result["missing_skills"]) or "None — full coverage!")
        with c3:
            st.markdown("**➕ Extra Skills (not required, but you have them)**")
            st.write(", ".join(result["extra_skills"]) or "None")

st.divider()
with st.expander("ℹ️ How it works"):
    st.markdown(
        """
        1. **Semantic Similarity** — Both texts are converted into embeddings using
           the `all-MiniLM-L6-v2` Sentence-BERT model, then compared with cosine similarity.
           This captures *meaning*, not just exact keyword matches.
        2. **Skill Overlap** — A curated skills taxonomy (`skills_data.py`) is used to
           extract technical & soft skills from both texts, then compared directly.
        3. **Final Score** — A weighted blend: 55% semantic similarity + 45% skill overlap.
        4. **Explanation** — Generated with simple rules (no external LLM/API key needed),
           so it works fully offline once the embedding model is downloaded.
        """
    )
