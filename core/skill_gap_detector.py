def flatten_skills(skills_dict: dict) -> set:
    """Flatten all skill categories into one lowercase set."""
    all_skills = set()
    for category, skill_list in skills_dict.items():
        if isinstance(skill_list, list):
            for skill in skill_list:
                all_skills.add(str(skill).lower().strip())
    return all_skills


def detect_skill_gap(resume_skills: dict, jd_skills: dict) -> dict:
    """
    Compare resume skills vs job description skills.
    Returns matched, missing, extra skills and a match score.
    """
    resume_set = flatten_skills(resume_skills)
    jd_set     = flatten_skills(jd_skills)

    matched = resume_set.intersection(jd_set)
    missing = jd_set.difference(resume_set)
    extra   = resume_set.difference(jd_set)

    match_score = (len(matched) / len(jd_set) * 100) if jd_set else 0

    return {
        "matched_skills":  sorted(list(matched)),
        "missing_skills":  sorted(list(missing)),
        "extra_skills":    sorted(list(extra)),
        "match_score":     round(match_score, 1),
        "match_percentage": f"{match_score:.1f}%",
        "stats": {
            "total_required": len(jd_set),
            "total_matched":  len(matched),
            "total_missing":  len(missing),
            "total_in_resume": len(resume_set)
        }
    }