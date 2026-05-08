import ollama
import json

MODEL = "qwen2.5:7b"

PROMPT_TEMPLATE = """
You are an expert ATS skill extractor.

Extract ONLY real skills from the text below.

STRICT RULES:
- Each skill must be 1-3 words maximum
- Never return sentences or phrases
- Never include verbs like managing, developing, providing
- Normalize to lowercase
- No duplicates

GOOD examples: "python", "docker", "tcp/ip", "problem solving", "aws"
BAD examples: "managing servers", "providing support", "worked with teams"

Return ONLY this JSON, nothing else:
{{
  "technical_skills": [],
  "soft_skills": [],
  "tools": [],
  "languages": [],
  "frameworks": [],
  "certifications": []
}}

TEXT:
{text}
"""

EMPTY = {
    "technical_skills": [],
    "soft_skills": [],
    "tools": [],
    "languages": [],
    "frameworks": [],
    "certifications": []
}


def clean_skill(skill: str):
    if not isinstance(skill, str):
        return None
    skill = skill.lower().strip()
    if len(skill.split()) > 4:
        return None
    bad_starts = ["manag", "develop", "coordinat", "provid", "support", "ensur", "build", "work"]
    if any(skill.startswith(b) for b in bad_starts):
        return None
    if len(skill) < 2:
        return None
    return skill


def clean_skills_dict(skills: dict) -> dict:
    cleaned = {k: [] for k in EMPTY}
    for category, values in skills.items():
        if category not in cleaned or not isinstance(values, list):
            continue
        for v in values:
            c = clean_skill(v)
            if c and c not in cleaned[category]:
                cleaned[category].append(c)
    return cleaned


def extract_skills(text: str) -> dict:
    if not text or not text.strip():
        return EMPTY.copy()
    try:
        prompt = PROMPT_TEMPLATE.format(text=text[:3000])
        response = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        raw = response["message"]["content"].strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        skills = json.loads(raw)
        return clean_skills_dict(skills)
    except json.JSONDecodeError:
        print("[WARN] Model returned invalid JSON")
        return EMPTY.copy()
    except Exception as e:
        print(f"[ERROR] Skill extraction failed: {e}")
        return EMPTY.copy()