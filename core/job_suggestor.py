import ollama
import json

SUGGESTION_MODEL = "qwen2.5:7b"

PROMPT_TEMPLATE = """You are a career counselor and job market expert.

Based on the skills profile below, suggest the most relevant job roles for this person.

Resume Skills:
{resume_skills}

Matched Skills (skills they have that the job requires):
{matched_skills}

Missing Skills (skills they lack):
{missing_skills}

Match Score: {match_score}%

Your task:
1. Suggest 4-6 job roles that best fit this person's skill profile
2. For each role, give a short reason why they are a good fit
3. Suggest the top 3 skills they should learn to improve their chances

Be specific to the actual skills shown — do NOT assume this is an IT resume.
If skills suggest marketing, finance, healthcare, legal, etc. suggest roles in those fields.

Return ONLY valid JSON:
{{
  "suggested_roles": [
    {{
      "title": "Job Title",
      "match_reason": "Short reason why they fit (1 sentence)",
      "fit_score": 85
    }}
  ],
  "skills_to_learn": ["skill1", "skill2", "skill3"],
  "career_summary": "One sentence summary of this person's profile"
}}"""


def suggest_jobs(
    resume_skills: list,
    matched_skills: list,
    missing_skills: list,
    match_score: float
) -> dict:
    """
    Use qwen2.5:7b to suggest job roles based on actual extracted skills.
    Works for any field — not hardcoded to IT.
    """

    # flatten skills for the prompt
    resume_str  = ", ".join(resume_skills[:30]) if resume_skills else "none provided"
    matched_str = ", ".join(matched_skills[:20]) if matched_skills else "none"
    missing_str = ", ".join(missing_skills[:15]) if missing_skills else "none"

    prompt = PROMPT_TEMPLATE.format(
        resume_skills=resume_str,
        matched_skills=matched_str,
        missing_skills=missing_str,
        match_score=match_score
    )

    try:
        response = ollama.chat(
    model=SUGGESTION_MODEL,
    messages=[{"role": "user", "content": prompt}],
    options={
        "temperature": 0.2,
        "num_predict": 300,
        "num_ctx": 2048
    }
)

        raw = response["message"]["content"].strip()

        # strip markdown
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()

        result = json.loads(raw)

        # validate structure
        if "suggested_roles" not in result:
            result["suggested_roles"] = []
        if "skills_to_learn" not in result:
            result["skills_to_learn"] = []
        if "career_summary" not in result:
            result["career_summary"] = ""

        return result

    except json.JSONDecodeError:
        print("[WARN] Job suggester returned invalid JSON")
        return _fallback_suggestions(resume_skills, match_score)
    except Exception as e:
        print(f"[ERROR] Job suggestion failed: {e}")
        return _fallback_suggestions(resume_skills, match_score)


def _fallback_suggestions(resume_skills: list, match_score: float) -> dict:
    """Simple fallback if AI call fails."""
    return {
        "suggested_roles": [
            {
                "title": "Review your skills profile",
                "match_reason": "Unable to generate suggestions at this time",
                "fit_score": 0
            }
        ],
        "skills_to_learn": resume_skills[:3] if resume_skills else [],
        "career_summary": f"Profile with {len(resume_skills)} identified skills and {match_score}% job match."
    }