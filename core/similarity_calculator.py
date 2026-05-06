from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import nltk

nltk.download("stopwords", quiet=True)
nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)


def preprocess_text(text: str) -> str:
    """Lowercase, tokenize, remove stopwords and punctuation."""
    text = text.lower()
    tokens = word_tokenize(text)
    stop_words = set(stopwords.words("english"))
    tokens = [t for t in tokens if t.isalpha() and t not in stop_words]
    return " ".join(tokens)


def calculate_similarity(resume_text: str, job_description: str) -> dict:
    """
    Calculate TF-IDF cosine similarity between resume and job description.
    Returns score as float and formatted percentage string.
    """
    processed_resume = preprocess_text(resume_text)
    processed_jd     = preprocess_text(job_description)

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([processed_resume, processed_jd])
    score = cosine_similarity(vectors[0], vectors[1])[0][0]

    return {
        "score": round(float(score), 4),
        "percentage": f"{score * 100:.1f}%"
    }