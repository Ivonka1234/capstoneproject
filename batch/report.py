import json
import os
import sys

# allow imports from parent folder (core/)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ── CONFIG ────────────────────────────────────────────────────────────────────
SIMILARITY_FILE = r"output\similarity_scores.json"
SKILL_GAP_FILE  = r"output\skill_gap_report.json"
OUTPUT_FILE     = r"output\final_report.json"
# ─────────────────────────────────────────────────────────────────────────────


def load_json(path):
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    similarity_data = load_json(SIMILARITY_FILE)
    skill_gap_data  = load_json(SKILL_GAP_FILE)

    if not similarity_data and not skill_gap_data:
        print("[!] No output files found. Run all scripts first.")
        return

    print("\n" + "=" * 60)
    print("       SMART RESUME ANALYZER - FINAL REPORT")
    print("=" * 60)

    all_files = set(list(similarity_data.keys()) + list(skill_gap_data.keys()))
    final = {}

    for filename in all_files:
        sim = similarity_data.get(filename, {})
        gap = skill_gap_data.get(filename, {})

        final[filename] = {
            "filename":          filename,
            "similarity_score":  sim.get("match_percentage", "N/A"),
            "skill_match_score": gap.get("match_score", "N/A"),
            "matched_skills":    gap.get("matched", []),
            "missing_skills":    gap.get("missing", []),
            "stats":             gap.get("stats", {})
        }

    # sort by similarity score
    def sort_key(item):
        score = item[1]["similarity_score"]
        try:
            return float(score.replace("%", ""))
        except:
            return 0

    final = dict(sorted(final.items(), key=sort_key, reverse=True))

    for i, (filename, data) in enumerate(final.items(), 1):
        print(f"\n#{i} {filename}")
        print(f"  Text Similarity  : {data['similarity_score']}")
        print(f"  Skill Match      : {data['skill_match_score']}")
        if data["matched_skills"]:
            print(f"  Matched Skills   : {', '.join(data['matched_skills'][:8])}")
        if data["missing_skills"]:
            print(f"  Missing Skills   : {', '.join(data['missing_skills'][:8])}")
        stats = data.get("stats", {})
        if stats:
            print(f"  Stats            : {stats.get('total_matched', 0)} matched / {stats.get('total_missing', 0)} missing / {stats.get('total_required', 0)} required")

    os.makedirs("output", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(final, f, indent=2, ensure_ascii=False)

    print(f"\n{'=' * 60}")
    print(f"[✓] Full report saved to: {OUTPUT_FILE}")
    print(f"[✓] Total resumes analyzed: {len(final)}")


if __name__ == "__main__":
    main()