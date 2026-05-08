import ollama
import json

MODEL = "qwen2.5:7b"

JD_PROMPT = """
You are an expert ATS job description analyzer.

Your task:
Extract ONLY atomic, standardized skills from the job description.

STRICT RULES:
- Each skill must be 1–3 words maximum
- NEVER return full sentences
- NEVER include responsibilities or actions
- Convert long phrases into core skills only
- Normalize everything to lowercase
- Remove duplicates
- Keep only real skills (no fluff)

EXAMPLES:
BAD: "manage full lifecycle IT projects including planning and execution"
GOOD: "project management"

BAD: "coordinate with cross functional teams and stakeholders"
GOOD: "stakeholder management"

Return ONLY valid JSON:

{
  "technical_skills": [],
  "soft_skills": [],
  "tools": [],
  "languages": [],
  "frameworks": [],
  "certifications": []
}

JOB DESCRIPTION:
{text}
"""


def clean_skill(skill: str):
    """
    Removes sentence-like or garbage outputs from LLM.
    """
    if not isinstance(skill, str):
        return None

    skill = skill.lower().strip()

    # remove long phrases
    if len(skill.split()) > 4:
        return None

    # remove action-heavy words
    bad_words = [
        "manage", "managing", "develop", "developing",
        "coordinate", "coordinating", "provide", "providing",
        "support", "supporting", "ensure", "ensuring"
    ]

    if any(bad in skill for bad in bad_words):
        return None

    return skill


def clean_skills(skills: dict) -> dict:
    """
    Normalize and clean JD skills.
    """
    cleaned = {
        "technical_skills": [],
        "soft_skills": [],
        "tools": [],
        "languages": [],
        "frameworks": [],
        "certifications": []
    }

    for category, items in skills.items():
        if category not in cleaned or not isinstance(items, list):
            continue

        for item in items:
            c = clean_skill(item)
            if c and c not in cleaned[category]:
                cleaned[category].append(c)

    return cleaned


def extract_jd_skills(text: str) -> dict:
    """
    Extract structured skills from job description using LLM.
    """

    if not text:
        return {
            "technical_skills": [],
            "soft_skills": [],
            "tools": [],
            "languages": [],
            "frameworks": [],
            "certifications": []
        }

    try:
        prompt = JD_PROMPT.format(text=text[:3000])

        response = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}]
        )

        raw = response["message"]["content"].strip()

        # remove markdown artifacts
        raw = raw.replace("```json", "").replace("```", "").strip()

        skills = json.loads(raw)

        # safety cleanup layer
        return clean_skills(skills)

    except json.JSONDecodeError:
        print("[WARN] JD model returned invalid JSON")
        print(raw)

        return {
            "technical_skills": [],
            "soft_skills": [],
            "tools": [],
            "languages": [],
            "frameworks": [],
            "certifications": [],
            "raw_response": raw
        }

    except Exception as e:
        print(f"[ERROR] JD extraction failed: {e}")

        return {
            "technical_skills": [],
            "soft_skills": [],
            "tools": [],
            "languages": [],
            "frameworks": [],
            "certifications": []
        }