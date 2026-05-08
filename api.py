from flask import Flask, request, jsonify
from core.pdf_extractor import extract_text_from_bytes
from core.skill_extractor import extract_skills
from core.similarity_calculator import calculate_similarity
from core.skill_gap_detector import detect_skill_gap, flatten_skills

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "Smart Resume Analyzer API is running"})


@app.route("/analyze", methods=["POST"])
def analyze():
    # validate inputs
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded"}), 400
    if "job_description" not in request.form:
        return jsonify({"error": "No job description provided"}), 400

    resume_file     = request.files["resume"]
    job_description = request.form["job_description"]

    if not job_description.strip():
        return jsonify({"error": "Job description is empty"}), 400

    # step 1 — extract text from PDF
    pdf_bytes   = resume_file.read()
    resume_text = extract_text_from_bytes(pdf_bytes)

    if not resume_text:
        return jsonify({"error": "Could not extract text from PDF"}), 400

    # step 2 — extract skills from resume
    resume_skills = extract_skills(resume_text)

    # step 3 — extract skills from job description
    jd_skills = extract_skills(job_description)

    # step 4 — calculate similarity
    similarity = calculate_similarity(resume_text, job_description)

    # step 5 — detect skill gaps
    gap = detect_skill_gap(resume_skills, jd_skills)

    # flatten skills into simple lists for the response
    resume_skills_flat = sorted(list(flatten_skills(resume_skills)))
    jd_skills_flat     = sorted(list(flatten_skills(jd_skills)))

    # combined final score (60% skill match + 40% similarity)
    final_score = round((gap["match_score"] * 0.6) + (similarity["score"] * 100 * 0.4), 1)

    return jsonify({
        "similarity": {
            "score":      similarity["score"],
            "percentage": similarity["percentage"]
        },
        "skill_match": {
            "score":      gap["match_score"],
            "percentage": gap["match_percentage"]
        },
        "final_score": {
            "score":      final_score,
            "percentage": f"{final_score}%"
        },
        "matched_skills":      gap["matched_skills"],
        "missing_skills":      gap["missing_skills"],
        "extra_skills":        gap["extra_skills"],
        "resume_skills":       resume_skills_flat,   # flat list now
        "jd_skills":           jd_skills_flat,       # flat list now
        "resume_skills_raw":   resume_skills,        # categorized version
        "jd_skills_raw":       jd_skills,            # categorized version
        "stats":               gap["stats"]
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)