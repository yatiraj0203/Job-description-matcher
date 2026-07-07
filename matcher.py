"""
matcher.py
----------
Core logic for the AI Resume <-> Job Description Matcher.

Pipeline:
  1. Clean & normalize text
  2. Extract skills from both resume and job description (keyword + fuzzy match)
  3. Compute semantic similarity using Sentence-BERT embeddings
  4. Combine skill-overlap score + semantic score into a final match %
  5. Generate a human-readable explanation (matched skills, missing skills,
     and improvement suggestions) - fully rule-based, no external LLM needed.
"""

import re
from functools import lru_cache

from sentence_transformers import SentenceTransformer, util
from skills_data import ALL_SKILLS

MODEL_NAME = "all-MiniLM-L6-v2"

# Weights for the final blended score
SEMANTIC_WEIGHT = 0.55
SKILL_WEIGHT = 0.45


@lru_cache(maxsize=1)
def get_model():
    """Load the sentence embedding model once and cache it."""
    return SentenceTransformer(MODEL_NAME)


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\+\#\.\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_skills(text: str) -> set:
    """
    Extract known skills from text using word-boundary matching.
    Handles multi-word skills (e.g. 'machine learning') and skills
    containing special characters (e.g. 'c++', 'c#').
    """
    cleaned = clean_text(text)
    found = set()
    for skill in ALL_SKILLS:
        skill_clean = clean_text(skill)
        # Build a regex that tolerates the special characters we kept (+ # .)
        pattern = r"(?<!\w)" + re.escape(skill_clean).replace(r"\ ", r"\s+") + r"(?!\w)"
        if re.search(pattern, cleaned):
            found.add(skill)
    return found


def semantic_similarity(resume_text: str, jd_text: str) -> float:
    """Return cosine similarity between resume and JD embeddings, scaled 0-100."""
    model = get_model()
    embeddings = model.encode([resume_text, jd_text], convert_to_tensor=True)
    score = util.cos_sim(embeddings[0], embeddings[1]).item()
    # cos_sim is roughly in [-1, 1]; clip and rescale to 0-100
    score = max(0.0, min(1.0, (score + 1) / 2 * 2 - 1 + 1))  # keep in 0..1 safely
    score = max(0.0, min(1.0, score))
    return round(score * 100, 2)


def compute_match(resume_text: str, jd_text: str) -> dict:
    """
    Main entry point. Returns a dict with:
      - final_score
      - semantic_score
      - skill_score
      - matched_skills
      - missing_skills
      - extra_skills (resume has, JD doesn't ask for)
      - explanation (str)
    """
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    matched_skills = sorted(resume_skills & jd_skills)
    missing_skills = sorted(jd_skills - resume_skills)
    extra_skills = sorted(resume_skills - jd_skills)

    skill_score = 0.0
    if jd_skills:
        skill_score = (len(matched_skills) / len(jd_skills)) * 100

    sem_score = semantic_similarity(resume_text, jd_text)

    final_score = round(
        SEMANTIC_WEIGHT * sem_score + SKILL_WEIGHT * skill_score, 2
    )

    explanation = generate_explanation(
        final_score, sem_score, skill_score, matched_skills, missing_skills
    )

    return {
        "final_score": final_score,
        "semantic_score": sem_score,
        "skill_score": round(skill_score, 2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "extra_skills": extra_skills,
        "explanation": explanation,
    }


def generate_explanation(final_score, sem_score, skill_score, matched, missing) -> str:
    """Rule-based natural language explanation - no external LLM call required."""
    lines = []

    if final_score >= 80:
        verdict = "Excellent match! This resume aligns very strongly with the job description."
    elif final_score >= 60:
        verdict = "Good match. There's solid alignment, with a few gaps worth addressing."
    elif final_score >= 40:
        verdict = "Moderate match. Meaningful gaps exist between the resume and the role."
    else:
        verdict = "Weak match. The resume and job description differ substantially."

    lines.append(verdict)
    lines.append(
        f"Overall Score: {final_score}% "
        f"(Semantic similarity: {sem_score}%, Skill overlap: {skill_score}%)"
    )

    if matched:
        lines.append(
            "Matched skills (" + str(len(matched)) + "): " + ", ".join(matched)
        )
    else:
        lines.append("No direct skill keyword overlaps were found.")

    if missing:
        lines.append(
            "Missing skills the job asks for (" + str(len(missing)) + "): "
            + ", ".join(missing)
        )
        lines.append(
            "Suggestion: consider highlighting or gaining experience in "
            + ", ".join(missing[:5])
            + (" and more." if len(missing) > 5 else ".")
        )
    else:
        lines.append("No missing required skills detected. Great coverage!")

    return "\n".join(lines)


if __name__ == "__main__":
    # Quick manual test
    sample_resume = """
    Experienced software engineer skilled in Python, Django, REST API design,
    and machine learning. Worked with TensorFlow and pandas for data analysis.
    Strong communication and teamwork skills.
    """
    sample_jd = """
    Looking for a Python developer with experience in Django, machine learning,
    NLP, and cloud deployment on AWS. Docker knowledge is a plus.
    """
    result = compute_match(sample_resume, sample_jd)
    for k, v in result.items():
        print(f"\n{k}:\n{v}")
