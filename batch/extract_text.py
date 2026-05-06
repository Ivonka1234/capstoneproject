import json
import os
import sys
from tqdm import tqdm

# allow imports from parent folder (core/)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.pdf_extractor import extract_text_from_path

# ── CONFIG ────────────────────────────────────────────────────────────────────
RESUMES_FOLDER = r"data\resumes1"
OUTPUT_FILE    = r"output\raw_text.json"
# ─────────────────────────────────────────────────────────────────────────────


def main():
    os.makedirs("output", exist_ok=True)

    pdf_files = [f for f in os.listdir(RESUMES_FOLDER) if f.lower().endswith(".pdf")]

    if not pdf_files:
        print(f"[!] No PDF files found in: {RESUMES_FOLDER}")
        return

    print(f"[+] Found {len(pdf_files)} PDF files. Extracting text...\n")

    results = {}

    for filename in tqdm(pdf_files, desc="Extracting Text"):
        full_path = os.path.join(RESUMES_FOLDER, filename)
        text = extract_text_from_path(full_path)

        if text:
            results[filename] = {
                "filename":   filename,
                "text":       text,
                "char_count": len(text)
            }
        else:
            print(f"  [WARN] Empty text for: {filename}")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\n[✓] Done! Extracted text from {len(results)} resumes.")
    print(f"[✓] Saved to: {OUTPUT_FILE}")

    # preview first resume
    first = next(iter(results.values()))
    print(f"\n--- Preview: {first['filename']} ---")
    print(first["text"][:500])


if __name__ == "__main__":
    main()