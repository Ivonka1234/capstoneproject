import json
import os
import sys

# allow imports from parent folder (core/)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.skill_extractor import extract_skills
from core.skill_gap_detector import detect_skill_gap

# ── CONFIG ────────────────────────────────────────────────────────────────────
SKILLS_FILE = r"output\extracted_skills.json"
OUTPUT_FILE = r"output\skill_gap_report.json"
# ─────────────────────────────────────────────────────────────────────────────


def main():
    if not os.path.exists(SKILLS_FILE):
        print(f"[!] File not found: {SKILLS_FILE}")
        print("[!] Run extract_skills.py first.")
        return

    with open(SKILLS_FILE, "r", encoding="utf-8") as f:
        resumes = json.load(f)

    print("=" * 60)
    print("SKILL GAP DETECTOR")
    print("=" * 60)
    print("\nPaste the job description below.")
    print("When done, type END on a new line and press Enter:\n")

    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)

    job_description = "\n".join(lines)

    if not job_description.strip():
        print("[!] No job description provided.")
        return

    # extract skills from job description using Qwen
    print("\n[+] Extracting skills from job description with Qwen...")
    jd_skills = extract_skills(job_description)
    print(f"[✓] JD skills extracted.\n")

    print(f"[+] Calculating skill gaps for {len(resumes)} resumes...\n")

    results = {}

    for filename, data in resumes.items():
        gap = detect_skill_gap(data["skills"], jd_skills)

        results[filename] = {
            "filename":    filename,
            "match_score": gap["match_percentage"],
            "matched":     gap["matched_skills"],
            "missing":     gap["missing_skills"],
            "extra":       gap["extra_skills"],
            "stats":       gap["stats"]
        }

        print(f"  {filename}")
        print(f"    Match Score : {gap['match_percentage']}")
        print(f"    Matched     : {gap['stats']['total_matched']} skills")
        print(f"    Missing     : {gap['stats']['total_missing']} skills")
        if gap["missing_skills"]:
            preview = ", ".join(gap["missing_skills"][:5])
            more = "..." if len(gap["missing_skills"]) > 5 else ""
            print(f"    Missing     : {preview}{more}")
        print()

    # sort by match score descending
    results = dict(sorted(
        results.items(),
        key=lambda x: float(x[1]["match_score"].replace("%", "")),
        reverse=True
    ))

    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"[✓] Done! Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()