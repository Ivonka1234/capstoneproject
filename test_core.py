import sys
import os
import json

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.skill_extractor import extract_skills
from core.similarity_calculator import calculate_similarity
from core.skill_gap_detector import detect_skill_gap

# ── SAMPLE DATA ───────────────────────────────────────────────────────────────
SAMPLE_RESUME_TEXT = """
John Doe - Software Developer
Skills: Python, Django, Flask, PostgreSQL, Git, Docker, REST API, Linux
Experience: 2 years backend development, unit testing, agile methodology
Education: Bachelor in Computer Science
Certifications: AWS Cloud Practitioner
Soft Skills: teamwork, communication, problem solving
"""

SAMPLE_JOB_DESCRIPTION = """
We are looking for a Python Developer.
Requirements: Python, Django, REST API, SQL, PostgreSQL, Docker, Git,
AWS, machine learning, communication, teamwork, agile, unit testing.
Bachelor degree in Computer Science or related field.
"""
# ─────────────────────────────────────────────────────────────────────────────


def test_skill_extractor():
    print("\n" + "=" * 50)
    print("TEST 1 — Skill Extractor (Qwen)")
    print("=" * 50)

    print("\n[+] Extracting skills from sample resume...")
    resume_skills = extract_skills(SAMPLE_RESUME_TEXT)
    print("[✓] Resume Skills:")
    print(json.dumps(resume_skills, indent=2))

    print("\n[+] Extracting skills from sample job description...")
    jd_skills = extract_skills(SAMPLE_JOB_DESCRIPTION)
    print("[✓] JD Skills:")
    print(json.dumps(jd_skills, indent=2))

    return resume_skills, jd_skills


def test_similarity():
    print("\n" + "=" * 50)
    print("TEST 2 — Similarity Calculator (TF-IDF)")
    print("=" * 50)

    result = calculate_similarity(SAMPLE_RESUME_TEXT, SAMPLE_JOB_DESCRIPTION)
    print(f"\n[✓] Similarity Score     : {result['score']}")
    print(f"[✓] Similarity Percentage: {result['percentage']}")

    return result


def test_skill_gap(resume_skills, jd_skills):
    print("\n" + "=" * 50)
    print("TEST 3 — Skill Gap Detector")
    print("=" * 50)

    gap = detect_skill_gap(resume_skills, jd_skills)

    print(f"\n[✓] Match Score   : {gap['match_percentage']}")
    print(f"[✓] Matched Skills: {gap['matched_skills']}")
    print(f"[✓] Missing Skills: {gap['missing_skills']}")
    print(f"[✓] Extra Skills  : {gap['extra_skills']}")
    print(f"[✓] Stats         : {gap['stats']}")

    return gap


def test_pdf_extractor():
    print("\n" + "=" * 50)
    print("TEST 4 — PDF Extractor")
    print("=" * 50)

    # find any PDF in the resumes folder to test with
    folder = r"data\resumes1"
    if not os.path.exists(folder):
        print(f"[!] Folder not found: {folder}")
        print("[!] Skipping PDF test — folder doesn't exist")
        return

    pdfs = [f for f in os.listdir(folder) if f.endswith(".pdf")]
    if not pdfs:
        print("[!] No PDFs found to test with")
        return

    from core.pdf_extractor import extract_text_from_path
    test_pdf = os.path.join(folder, pdfs[0])
    print(f"\n[+] Testing with: {pdfs[0]}")
    text = extract_text_from_path(test_pdf)

    if text:
        print(f"[✓] Extracted {len(text)} characters")
        print(f"\n--- First 300 chars ---")
        print(text[:300])
    else:
        print("[!] No text extracted")


if __name__ == "__main__":
    print("SMART RESUME ANALYZER — CORE TESTS")
    print("Testing all core modules...\n")

    # test 1 — skill extractor
    resume_skills, jd_skills = test_skill_extractor()

    # test 2 — similarity
    test_similarity()

    # test 3 — skill gap
    test_skill_gap(resume_skills, jd_skills)

    # test 4 — pdf extractor
    test_pdf_extractor()

    print("\n" + "=" * 50)
    print("ALL TESTS COMPLETE")
    print("=" * 50)