import json
import os
import sys
from tqdm import tqdm

# allow imports from parent folder (core/)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.skill_extractor import extract_skills

# ── CONFIG ────────────────────────────────────────────────────────────────────
INPUT_FILE  = r"output\raw_text.json"
OUTPUT_FILE = r"output\extracted_skills.json"
# ─────────────────────────────────────────────────────────────────────────────


def main():
    if not os.path.exists(INPUT_FILE):
        print(f"[!] Input file not found: {INPUT_FILE}")
        print("[!] Run extract_text.py first.")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        resumes = json.load(f)

    print(f"[+] Loaded {len(resumes)} resumes. Sending to Qwen...\n")

    # load existing results — resume from where we left off
    results = {}
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            results = json.load(f)
        print(f"[+] Resuming — {len(results)} already processed, skipping those.\n")

    for filename, data in tqdm(resumes.items(), desc="Extracting Skills"):
        if filename in results:
            continue

        print(f"\n  Processing: {filename}")
        skills = extract_skills(data["text"])

        results[filename] = {
            "filename": filename,
            "skills":   skills
        }

        # save after every resume so progress is never lost
        os.makedirs("output", exist_ok=True)
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\n[✓] Done! Skills extracted from {len(results)} resumes.")
    print(f"[✓] Saved to: {OUTPUT_FILE}")

    first = next(iter(results.values()))
    print(f"\n--- Preview: {first['filename']} ---")
    print(json.dumps(first["skills"], indent=2))


if __name__ == "__main__":
    main()