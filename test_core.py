import sys, os, json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.skill_extractor import extract_skills
from core.similarity_calculator import calculate_similarity
from core.skill_gap_detector import detect_skill_gap
from core.job_suggestor import suggest_jobs

SAMPLE_RESUME = """
John Doe - Software Developer
Skills: Python, Django, Flask, PostgreSQL, Git, Docker, REST API, Linux
Experience: 2 years backend development, unit testing, agile methodology
Education: Bachelor in Computer Science
Certifications: AWS Cloud Practitioner
Soft Skills: teamwork, communication, problem solving
"""

SAMPLE_JD = """
We are looking for a Python Developer.
Requirements: Python, Django, REST API, SQL, PostgreSQL, Docker, Git,
AWS, machine learning, communication, teamwork, agile, unit testing.
Bachelor degree in Computer Science or related field.
"""

def test_all():
    print("=" * 55)
    print("TEST 1 — Skill Extractor (llama3.1:8b)")
    print("=" * 55)
    resume_skills = extract_skills(SAMPLE_RESUME)
    jd_skills     = extract_skills(SAMPLE_JD)
    print("[✓] Resume Skills:", json.dumps(resume_skills, indent=2))
    print("[✓] JD Skills:",     json.dumps(jd_skills, indent=2))

    print("\n" + "=" * 55)
    print("TEST 2 — Similarity (TF-IDF)")
    print("=" * 55)
    sim = calculate_similarity(SAMPLE_RESUME, SAMPLE_JD)
    print(f"[✓] Score: {sim['score']} | {sim['percentage']}")

    print("\n" + "=" * 55)
    print("TEST 3 — Skill Gap + Semantic Matching")
    print("=" * 55)
    gap = detect_skill_gap(resume_skills, jd_skills)
    print(f"[✓] Match Score  : {gap['match_percentage']}")
    print(f"[✓] Matched      : {gap['matched_skills']}")
    print(f"[✓] Missing      : {gap['missing_skills']}")
    print(f"[✓] Stats        : {gap['stats']}")

    print("\n" + "=" * 55)
    print("TEST 4 — Job Suggestions (llama3.1:8b)")
    print("=" * 55)
    from core.skill_gap_detector import flatten_skills
    resume_flat = sorted(list(flatten_skills(resume_skills)))
    suggestions = suggest_jobs(
        resume_skills=resume_flat,
        matched_skills=gap["matched_skills"],
        missing_skills=gap["missing_skills"],
        match_score=gap["match_score"]
    )
    print(f"[✓] Career Summary : {suggestions.get('career_summary')}")
    print(f"[✓] Suggested Roles:")
    for role in suggestions.get("suggested_roles", []):
        print(f"    - {role['title']} ({role['fit_score']}%) — {role['match_reason']}")
    print(f"[✓] Skills to Learn: {suggestions.get('skills_to_learn')}")

    print("\n" + "=" * 55)
    print("ALL TESTS COMPLETE")
    print("=" * 55)

if __name__ == "__main__":
    test_all()