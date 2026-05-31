from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re


def preprocess_text(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def calculate_similarity(resume_text: str, job_description: str) -> dict:

    resume_clean = preprocess_text(resume_text)
    jd_clean = preprocess_text(job_description)
    

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    vectors = vectorizer.fit_transform([
        resume_clean,
        jd_clean
    ])
  
    score = cosine_similarity(
        vectors[0],
        vectors[1]
    )[0][0]

    return {
        "score": round(float(score), 4),
        "percentage": round(score * 100, 1)
    }


def calculate_skill_similarity(resume_skills, jd_skills):

    # normalize text better (keep multi-word skills intact)
    resume_text = " ".join(resume_skills)
    jd_text = " ".join(jd_skills)

    if not resume_text or not jd_text:
        return {
            "score": 0.0,
            "percentage": 0.0
        }

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 3),   # IMPORTANT FIX
        min_df=1,
        lowercase=True
    )

    vectors = vectorizer.fit_transform([resume_text, jd_text])

    score = cosine_similarity(vectors[0], vectors[1])[0][0]

    return {
        "score": round(float(score), 4),
        "percentage": round(score * 100, 1)
    }