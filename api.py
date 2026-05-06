from flask import Flask, request, jsonify
from core.pdf_extractor import extract_text_from_bytes
from core.skill_extractor import extract_skills
from core.similarity_calculator import calculate_similarity
from core.skill_gap_detector import detect_skill_gap

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    """Health check — lets .NET verify the Python API is running."""
    return jsonify({"status": "ok", "message": "Smart Resume Analyzer API is running"})


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Main endpoint — called by ASP.NET with:
      - resume: PDF file upload
      - job_description: plain text string

    Returns: similarity score, matched skills, missing skills, stats
    """
    # validate inputs
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    if "job_description" not in request.form:
        return jsonify({"error": "No job description provided"}), 400

    resume_file    = request.files["resume"]
    job_description = request.form["job_description"]

    if not job_description.strip():
        return jsonify({"error": "Job description is empty"}), 400

    # step 1 — extract text from uploaded PDF
    pdf_bytes = resume_file.read()
    resume_text = extract_text_from_bytes(pdf_bytes)

    if not resume_text:
        return jsonify({"error": "Could not extract text from PDF"}), 400

    # step 2 — extract skills from resume using Qwen
    resume_skills = extract_skills(resume_text)

    # step 3 — extract skills from job description using Qwen
    jd_skills = extract_skills(job_description)

    # step 4 — calculate TF-IDF cosine similarity
    similarity = calculate_similarity(resume_text, job_description)

    # step 5 — detect skill gaps
    gap = detect_skill_gap(resume_skills, jd_skills)

    # return everything to .NET
    return jsonify({
        "similarity": {
            "score":      similarity["score"],
            "percentage": similarity["percentage"]
        },
        "skill_match": {
            "percentage": gap["match_percentage"],
            "score":      gap["match_score"]
        },
        "matched_skills": gap["matched_skills"],
        "missing_skills": gap["missing_skills"],
        "extra_skills":   gap["extra_skills"],
        "resume_skills":  resume_skills,
        "jd_skills":      jd_skills,
        "stats":          gap["stats"]
    })


if __name__ == "__main__":
    # runs on port 5000 by default
    # .NET calls http://localhost:5000/analyze
    app.run(debug=True, port=5000)