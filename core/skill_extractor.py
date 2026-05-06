import ollama
import json

MODEL = "qwen2.5:7b"

PROMPT_TEMPLATE = """
You are a resume analysis expert. Extract all skills from the text below.

Return ONLY a JSON object in this exact format, nothing else:
{{
  "technical_skills": ["skill1", "skill2"],
  "soft_skills": ["skill1", "skill2"],
  "tools": ["tool1", "tool2"],
  "languages": ["language1", "language2"],
  "frameworks": ["framework1", "framework2"],
  "certifications": ["cert1", "cert2"]
}}

Text:
{text}
"""


def extract_skills(text: str) -> dict:
    """
    Send any text (resume or job description) to Qwen and get structured skills back.
    Used by both batch scripts and the Flask API.
    """
    truncated = text[:3000]
    prompt = PROMPT_TEMPLATE.format(text=truncated)

    try:
        response = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}]
        )

        raw = response["message"]["content"].strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        skills = json.loads(raw)
        return skills

    except json.JSONDecodeError:
        print(f"  [WARN] Qwen returned non-JSON response")
        return {"raw_response": raw}
    except Exception as e:
        print(f"  [ERROR] Qwen call failed: {e}")
        return {}