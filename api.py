from flask import Flask, request, jsonify

from core.pdf_extractor import extract_text_from_bytes
from core.skill_extractor import extract_skills
from core.similarity_calculator import calculate_similarity
from core.similarity_calculator import calculate_skill_similarity
from core.skill_gap_detector import detect_skill_gap, flatten_skills
from core.job_suggestor import suggest_jobs

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "message": "Smart Resume Analyzer API is running"
    })




@app.route("/analyze", methods=["POST"])
def analyze():

    # =========================
    # VALIDATION
    # =========================
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400

    if "job_description" not in request.form:
        return jsonify({"error": "No job description provided"}), 400

    resume_file = request.files["resume"]
    job_description = request.form["job_description"]

    if not job_description.strip():
        return jsonify({"error": "Job description is empty"}), 400

    # =========================
    # EXTRACT TEXT
    # =========================
    pdf_bytes = resume_file.read()
    resume_text = extract_text_from_bytes(pdf_bytes)

    if not resume_text:
        return jsonify({
            "error": "Could not extract text from PDF",
            "resume_text": ""
        }), 400

    # =========================
    # SKILL EXTRACTION
    # =========================
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_description)

    # =========================
    # FULL DOCUMENT SIMILARITY
    # =========================
    document_similarity = calculate_similarity(
        resume_text,
        job_description
    )

    # =========================
    # SKILL GAP ANALYSIS
    # =========================
    gap = detect_skill_gap(resume_skills, jd_skills)


    # =========================
    # FLATTEN SKILLS
    # =========================
    resume_skills_flat = sorted(list(flatten_skills(resume_skills)))
    jd_skills_flat = sorted(list(flatten_skills(jd_skills)))

    # =========================
    # SKILL-ONLY SIMILARITY
    # =========================
    skill_similarity = calculate_skill_similarity(
        resume_skills_flat,
        jd_skills_flat
    )

    # =========================
    # JOB SUGGESTIONS
    # =========================
    suggestions = suggest_jobs(
        resume_skills=resume_skills_flat,
        matched_skills=gap["matched_skills"],
        missing_skills=gap["missing_skills"],
        match_score=gap["match_score"]
    )

    # =========================
    # FINAL SCORE (WEIGHTED)
    # =========================
    final_score = round(
    (
        gap["match_score"] * 0.5 +
        float(skill_similarity.get("percentage", 0)) * 0.3 +
        float(document_similarity.get("percentage", 0)) * 0.2
    ),
    1
)
    
 

    # =========================
    # RESPONSE
    # =========================
    return jsonify({
        "resume_text": resume_text,

        "document_similarity": {
            "score": document_similarity["score"],
            "percentage": document_similarity["percentage"]
        },

        "skill_similarity": {
            "score": skill_similarity["score"],
            "percentage": skill_similarity["percentage"]
        },

        "skill_match": {
            "score": round(gap["match_score"] / 100, 4),
            "percentage": gap["match_score"]
        },

        "final_score": {
            "score": final_score,
            "percentage": final_score
        },

        "matched_skills": gap["matched_skills"],
        "missing_skills": gap["missing_skills"],
        "extra_skills": gap["extra_skills"],

        "resume_skills": resume_skills_flat,
        "jd_skills": jd_skills_flat,

        "resume_skills_raw": resume_skills,
        "jd_skills_raw": jd_skills,

        "stats": gap["stats"],
        "suggestions": suggestions
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000, threaded=True)