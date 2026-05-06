import json
import os
import sys

# allow imports from parent folder (core/)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.similarity_calculator import calculate_similarity

# ── CONFIG ────────────────────────────────────────────────────────────────────
RESUMES_FILE = r"output\raw_text.json"
OUTPUT_FILE  = r"output\similarity_scores.json"
# ─────────────────────────────────────────────────────────────────────────────


def main():
    if not os.path.exists(RESUMES_FILE):
        print(f"[!] File not found: {RESUMES_FILE}")
        print("[!] Run extract_text.py first.")
        return

    with open(RESUMES_FILE, "r", encoding="utf-8") as f:
        resumes = json.load(f)

    print("=" * 60)
    print("SIMILARITY CALCULATOR")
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

    print(f"\n[+] Calculating similarity for {len(resumes)} resumes...\n")

    results = {}

    for filename, data in resumes.items():
        result = calculate_similarity(data["text"], job_description)
        results[filename] = {
            "filename":         filename,
            "similarity_score": result["score"],
            "match_percentage": result["percentage"]
        }
        print(f"  {filename}: {result['percentage']} match")

    # sort by score descending
    results = dict(sorted(results.items(), key=lambda x: x[1]["similarity_score"], reverse=True))

    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"\n[✓] Done! Saved to: {OUTPUT_FILE}")
    print("\n--- Top 5 Matches ---")
    for i, (fname, data) in enumerate(list(results.items())[:5]):
        print(f"  {i+1}. {fname}: {data['match_percentage']}")


if __name__ == "__main__":
    main()